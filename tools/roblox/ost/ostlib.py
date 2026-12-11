# Sample-player + mixer for the OST takes. Every note is a REAL recording from the vault's CC0 packs (VSCO-2-CE, VCSL),
# re-pitched at most a few semitones like any sampler, with measured roots from index_samples.py. Nothing here makes a
# tone: the only maths on sound is gain, fades, re-pitching, EQ, reverb and a limiter.
import json
import os
import re
from fractions import Fraction

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt, lfilter

SR = 44100
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}


def midi(name):
    m = re.fullmatch(r'([A-G][#b]?)(-?\d)', name)
    return 12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]


class Bank:
    def __init__(self, index_path):
        d = json.load(open(index_path))
        self.root = d['root']
        self.samples = d['samples']
        self._cache = {}
        self._shift = {}

    def load(self, rel):
        if rel not in self._cache:
            sr, x = wavfile.read(os.path.join(self.root, rel))
            if x.dtype == np.int16:
                x = x.astype(np.float32) / 32768.0
            elif x.dtype == np.int32:
                x = x.astype(np.float32) / 2147483648.0
            else:
                x = x.astype(np.float32)
            if x.ndim == 1:
                x = np.stack([x, x], axis=1)
            if sr != SR:
                x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
            self._cache[rel] = x
        return self._cache[rel]

    def find(self, folder, pred=None):
        out = [s for s in self.samples if s['path'].startswith(folder + '/') and (pred is None or pred(s))]
        assert out, f'no samples in {folder}'
        return out

    def shifted(self, rel, semis):
        """Static re-pitch (cached): play the recording faster/slower by semis."""
        key = (rel, round(semis * 100))
        if key not in self._shift:
            x = self.load(rel)
            if abs(semis) < 0.005:
                y = x
            else:
                r = Fraction(2 ** (-semis / 12)).limit_denominator(400)
                y = resample_poly(x, r.numerator, r.denominator, axis=0).astype(np.float32)
            self._shift[key] = y
        return self._shift[key]


def glide(x, semis_curve):
    """Time-varying re-pitch for bends and vibrato: semis_curve[i] = semitones at output sample i."""
    rate = 2 ** (semis_curve / 12.0)
    pos = np.concatenate([[0.0], np.cumsum(rate)[:-1]])
    pos = pos[pos < len(x) - 1]
    i = np.arange(len(x))
    return np.stack([np.interp(pos, i, x[:, c]) for c in range(2)], axis=1).astype(np.float32)


class Inst:
    """A pitched instrument: zones = samples with a measured root and a dynamic layer."""

    def __init__(self, bank, folder, layer_of, pred=None, release=0.12, gain=1.0, max_shift=4.0, attack_trim=0.0):
        self.bank, self.release, self.gain, self.max_shift, self.attack_trim = bank, release, gain, max_shift, attack_trim
        self.zones = []
        for s in bank.find(folder, pred):
            if 'root' not in s:
                continue
            lay = layer_of(s['name'])
            if lay is None:
                continue
            self.zones.append((s['root'], lay, s['path']))
        self.layers = sorted({z[1] for z in self.zones})
        self.rr = {}

    def pick(self, m, vel):
        # dynamic layer closest to vel (0..1 mapped over the layers), then the nearest root, round-robin among ties
        li = min(range(len(self.layers)), key=lambda i: abs(i / max(1, len(self.layers) - 1) - vel))
        lay = self.layers[li]
        cand = [z for z in self.zones if z[1] == lay]
        best = min(abs(z[0] - m) for z in cand)
        if best > self.max_shift:  # this layer is thin here: allow any layer
            cand = self.zones
            best = min(abs(z[0] - m) for z in cand)
        near = sorted([z for z in cand if abs(z[0] - m) <= best + 0.75], key=lambda z: z[2])
        k = (round(m), lay)
        self.rr[k] = self.rr.get(k, -1) + 1
        return near[self.rr[k] % len(near)]

    def render(self, m, vel, dur, bend=None, vib=None):
        root, lay, rel = self.pick(m, vel)
        x = self.bank.shifted(rel, m - root)
        if self.attack_trim:
            x = x[int(self.attack_trim * SR):]
        if bend or vib:
            n = min(len(x), int((dur + self.release + 0.05) * SR))
            t = np.arange(n) / SR
            curve = np.zeros(n)
            if bend:  # (from_semis, seconds): scoop into the note, shakuhachi/koto style
                b0, bt = bend
                curve += b0 * np.clip(1 - t / bt, 0, 1) ** 2
            if vib:  # (depth_semis, rate_hz, delay_s): grows in after the delay
                d, rate, dl = vib
                curve += d * np.clip((t - dl) / 0.4, 0, 1) * np.sin(2 * np.pi * rate * t)
            x = glide(x, curve)
        n = min(len(x), int((dur + self.release) * SR))
        y = x[:n].copy()
        if dur * SR < len(x):  # note off: release fade
            r0 = int(dur * SR)
            rl = n - r0
            if rl > 0:
                y[r0:] *= np.linspace(1, 0, rl)[:, None] ** 2
        return y * self.gain * (0.35 + 0.65 * vel)


class Hits:
    """An unpitched drum: layers of round-robin samples, picked by velocity."""

    def __init__(self, bank, files, gain=1.0, tune=0.0, cut=None):
        self.bank, self.gain, self.tune, self.cut = bank, gain, tune, cut
        self.layers = files  # list (soft -> loud) of lists of rel paths
        self.rr = 0

    def render(self, vel, tune=None):
        li = min(len(self.layers) - 1, int(vel * len(self.layers)))
        lay = self.layers[li]
        self.rr += 1
        rel = lay[self.rr % len(lay)]
        x = self.bank.shifted(rel, self.tune if tune is None else tune)
        if self.cut:
            n = int(self.cut * SR)
            x = x[:n] * np.linspace(1, 0, min(n, len(x)))[:, None] ** 0.5
        return x * self.gain * (0.45 + 0.55 * vel)


# ---------------------------------------------------------------- mixing

def pan_gains(p):  # p -1..1, constant power
    a = (p + 1) * np.pi / 4
    return np.cos(a), np.sin(a)


class Track:
    def __init__(self, name, length_s, pan=0.0, gain=1.0, hp=None, lp=None, verb=0.2):
        self.name, self.pan, self.gain, self.hp, self.lp, self.verb = name, pan, gain, hp, lp, verb
        self.buf = np.zeros((int(length_s * SR) + SR * 8, 2), np.float32)

    def add(self, t, y, pan=None, gain=1.0):
        i = int(round(t * SR))
        if i < 0:
            y, i = y[-i:], 0
        n = min(len(y), len(self.buf) - i)
        if n <= 0:
            return
        gl, gr = pan_gains(self.pan if pan is None else pan)
        self.buf[i:i + n, 0] += y[:n, 0] * gl * 1.41 * gain
        self.buf[i:i + n, 1] += y[:n, 1] * gr * 1.41 * gain

    def processed(self):
        y = self.buf * self.gain
        if self.hp:
            y = sosfilt(butter(2, self.hp, 'highpass', fs=SR, output='sos'), y, axis=0)
        if self.lp:
            y = sosfilt(butter(2, self.lp, 'lowpass', fs=SR, output='sos'), y, axis=0)
        return y.astype(np.float32)


def _comb(x, d, g, damp):
    # y[n] = x[n] + g * lowpass(y)[n-d]; worked a block of d samples at a time (each block only needs the last one)
    y = np.zeros_like(x)
    zi = np.zeros(1)
    prev = np.zeros(d)
    for s in range(0, len(x), d):
        lp, zi = lfilter([1 - damp], [1, -damp], prev, zi=zi)
        blk = x[s:s + d] + g * lp[:len(x[s:s + d])]
        y[s:s + len(blk)] = blk
        prev = np.concatenate([blk, np.zeros(d - len(blk))])
    return y


def _allpass(x, d, g=0.5):
    # y[n] = -g x[n] + x[n-d] + g y[n-d], block-wise as above
    y = np.zeros_like(x)
    px, py = np.zeros(d), np.zeros(d)
    for s in range(0, len(x), d):
        xb = x[s:s + d]
        k = len(xb)
        yb = -g * xb + px[:k] + g * py[:k]
        y[s:s + k] = yb
        px = np.concatenate([xb, np.zeros(d - k)])
        py = np.concatenate([yb, np.zeros(d - k)])
    return y


_IR = {}


def hall_ir(seconds=3.2, size=0.84, damp=0.3, pre_ms=18):
    """Impulse response of a Freeverb-style hall (8 combs + 4 allpasses per side), used by FFT convolution."""
    key = (seconds, size, damp, pre_ms)
    if key not in _IR:
        n = int(seconds * SR)
        pre = int(pre_ms * SR / 1000)
        ir = np.zeros((n, 2))
        for ch, spread in ((0, 0), (1, 23)):
            imp = np.zeros(n)
            imp[pre] = 1.0
            acc = sum(_comb(imp, int((c + spread) * SR / 44100), size, damp)
                      for c in (1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617))
            for a_ in (556, 441, 341, 225):
                acc = _allpass(acc, int((a_ + spread) * SR / 44100))
            ir[:, ch] = acc * np.linspace(1, 0, n) ** 0.5
        _IR[key] = ir / np.max(np.abs(ir)) * 0.06
    return _IR[key]


def reverb(x, **kw):
    """Hall on the send bus (an effect on the recordings, not a sound source)."""
    from scipy.signal import oaconvolve
    ir = hall_ir(**kw)
    out = np.stack([oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], axis=1)
    return out.astype(np.float32)


def master(tracks, verb_amount=1.0, target_peak=0.89, drive=1.0):
    dry = sum(t.processed() for t in tracks)
    send = sum(t.processed() * t.verb for t in tracks)
    send = sosfilt(butter(2, [180, 7000], 'bandpass', fs=SR, output='sos'), send, axis=0)
    wet = reverb(send) * verb_amount
    y = dry + wet
    # glue compression: RMS follower, 2.5:1 above -16 dB of the mix's own loudness
    rms = np.sqrt(lfilter([0.0015], [1, -0.9985], (y ** 2).mean(axis=1)) + 1e-12)
    ref = np.percentile(rms, 95)
    thr = ref * 10 ** (-6 / 20)
    gr = np.where(rms > thr, (thr / rms) ** (1 - 1 / 2.5), 1.0)
    gr = lfilter([0.002], [1, -0.998], gr) / 1.0
    y = y * gr[:, None]
    y = y / (np.max(np.abs(y)) + 1e-9) * drive
    y = np.tanh(y * 1.25) / np.tanh(1.25)  # gentle peak rounding
    y = y / (np.max(np.abs(y)) + 1e-9) * target_peak
    return y.astype(np.float32)


def write_wav(path, y):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    wavfile.write(path, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))


# ---------------------------------------------------------------- score helpers

def parse_line(s, default_vel=0.8):
    """'E5:1.5 F5:.5 r:1 | C5:2~ ...' -> [(beat, dur, midi or None, vel, flags)]. Bars must sum to 4 beats.
    Flags: ~ scoop-in bend, v vibrato, ! accent, > short (staccato), t trill-ish grace."""
    out, beat = [], 0.0
    for bi, bar in enumerate(s.split('|')):
        bb = 0.0
        for tok in bar.split():
            m = re.fullmatch(r'([A-Gr][#b]?-?\d?):([\d.]+)([~v!>t]*)', tok)
            assert m, f'bad token {tok!r}'
            n, d, fl = m.group(1), float(m.group(2)), m.group(3)
            vel = min(1.0, default_vel + (0.15 if '!' in fl else 0))
            out.append((beat + bb, d, None if n == 'r' else midi(n), vel, fl))
            bb += d
        assert abs(bb - 4) < 1e-6 or bar.strip() == '', f'bar {bi + 1} has {bb} beats: {bar}'
        beat += 4
    return out


def humanize(rng, t, ms=6):
    return t + rng.normal(0, ms / 1000)
