# Index the OST sample folders (VSCO-2-CE + VCSL, CC0, in the vault) and MEASURE each pitched sample's real pitch.
# The libraries name octaves differently (VSCO's "A2" violin is really A3), and some takes are a few cents off, so
# every note gets its measured root (MIDI float) instead of trusting the name.
#   python -I tools/roblox/ost/index_samples.py "<vault>/Assets/ost-samples-11dec" out/sample_index.json
import json
import os
import re
import sys

import numpy as np
from scipy.io import wavfile

PC = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
NOTE_RE = re.compile(r'(?:^|_)([A-Ga-g]#?)(-?\d)(?=_|$)')


def load_mono(path):
    sr, x = wavfile.read(path)
    x = x.astype(np.float64)
    if x.ndim == 2:
        x = x.mean(axis=1)
    peak = np.max(np.abs(x)) or 1.0
    return sr, x / peak


def yin(frame, sr, fmin, fmax, thresh=0.12):
    n = len(frame) // 2
    tmin, tmax = max(2, int(sr / fmax)), min(n - 1, int(sr / fmin))
    x = frame - frame.mean()
    # difference function via FFT autocorrelation
    f = np.fft.rfft(np.concatenate([x, np.zeros_like(x)]))
    acf = np.fft.irfft(f * np.conj(f))[:n + 1]
    cs = np.concatenate([[0], np.cumsum(x * x)])
    d = np.array([cs[n] - cs[0] + cs[n + t] - cs[t] - 2 * acf[t] for t in range(n + 1)])
    d[0] = 0
    cmnd = np.ones_like(d)
    cmnd[1:] = d[1:] * np.arange(1, n + 1) / np.maximum(np.cumsum(d[1:]), 1e-12)
    cand = None
    for t in range(tmin, tmax):
        if cmnd[t] < thresh and cmnd[t] <= cmnd[t + 1]:
            cand = t
            break
    if cand is None:
        cand = tmin + int(np.argmin(cmnd[tmin:tmax]))
        if cmnd[cand] > 0.35:
            return None, float(cmnd[cand])
    a, b, c = cmnd[cand - 1], cmnd[cand], cmnd[cand + 1]
    den = a - 2 * b + c
    off = 0.5 * (a - c) / den if den != 0 else 0.0
    return sr / (cand + off), float(b)


def measure(path, named_midi):
    sr, x = load_mono(path)
    env = np.abs(x)
    on = int(np.argmax(env > 0.2)) if np.any(env > 0.2) else 0
    f_named = 440.0 * 2 ** ((named_midi - 69) / 12)
    fmin, fmax = f_named / 2 ** (26 / 12), f_named * 2 ** (26 / 12)
    size = 8192 if f_named < 200 else 4096
    ests = []
    for k in range(6):
        s = on + int(sr * (0.08 + 0.07 * k))
        fr = x[s:s + size]
        if len(fr) < size:
            break
        f0, q = yin(fr, sr, max(25, fmin), min(4000, fmax))
        if f0:
            ests.append(69 + 12 * np.log2(f0 / 440.0))
    if not ests:
        return None
    return float(np.median(ests))


def main(root, out):
    index = []
    for dirpath, _, files in os.walk(root):
        for f in sorted(files):
            if not f.lower().endswith('.wav'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, f), root).replace('\\', '/')
            stem = f[:-4]
            m = NOTE_RE.search(stem)
            pitched = m is not None and not any(k in rel for k in ('Percussion', 'Membranophones', 'Idiophones', 'Gliss'))
            e = {'path': rel, 'name': stem}
            if pitched:
                pc = PC[m.group(1).upper()]
                named = 12 * (int(m.group(2)) + 1) + pc
                e['named'] = named
                try:
                    e['measured'] = measure(os.path.join(dirpath, f), named)
                except Exception as ex:  # unreadable or odd file: keep the name only
                    e['err'] = str(ex)
            index.append(e)
    # per folder: the octave offset most samples agree on, then per-sample fine tune (cents) when it is close
    by = {}
    for e in index:
        if 'measured' in e and e['measured'] is not None:
            by.setdefault(os.path.dirname(e['path']), []).append(round((e['measured'] - e['named']) / 12))
    oct_of = {d: int(np.median(v)) for d, v in by.items()}
    for e in index:
        if 'named' not in e:
            continue
        o = oct_of.get(os.path.dirname(e['path']), 0)
        base = e['named'] + 12 * o
        meas = e.get('measured')
        fine = (meas - base) if meas is not None and abs(meas - base) < 0.6 else 0.0
        e['root'] = base + fine
        e['oct'] = o
        e['cents'] = round(fine * 100, 1)
    json.dump({'root': root, 'folders_octave_offset': oct_of, 'samples': index}, open(out, 'w'), indent=1)
    for d, o in sorted(oct_of.items()):
        vals = [e['cents'] for e in index if os.path.dirname(e['path']) == d and 'cents' in e]
        print(f'{o:+d} oct  cents med {np.median(vals):+6.1f} max|{np.max(np.abs(vals)):5.1f}|  n={len(vals):3d}  {d}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
