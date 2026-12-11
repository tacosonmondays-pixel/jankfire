# Four ORIGINAL battle-theme takes in a Japanese-flavoured boss style (taiko-style drums, koto-style zither, flute lead,
# strings, brass), every note played from real CC0 recordings (VSCO-2-CE + VCSL, vault). Melodies, riffs and
# progressions are written here from the in-scale (miyako-bushi: 1 b2 4 5 b6), nothing taken from any existing song.
#   python -P tools/roblox/ost/takes.py <sample_index.json> <outDir> [A B C D]
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostlib import SR, Bank, Hits, Inst, Track, master, parse_line, write_wav, midi

DYN = {'ppp': 0, 'pp': 1, 'p': 2, 'mp': 3, 'mf': 4, 'f': 5, 'ff': 6, 'fff': 7}


def layer_v(name):
    import re
    m = re.search(r'_v(?:l)?(\d)', name)
    if m:
        return int(m.group(1))
    for part in reversed(name.split('_')):
        if part in DYN:
            return DYN[part]
    return 0


def rms_ref(bank, rels, span=2.5):
    # loudest 100 ms window in the first `span` s of each sample (a gong swells, a drum is all attack), median over files
    v = []
    for r in rels[:6]:
        x = bank.load(r)[:int(span * SR)].mean(axis=1)
        w = int(0.1 * SR)
        e = np.convolve(x ** 2, np.ones(w) / w, 'valid') if len(x) > w else np.array([np.mean(x ** 2)])
        v.append(np.sqrt(np.max(e)) + 1e-9)
    return float(np.median(v))


def norm_inst(inst, target=0.12):
    loud = [z[2] for z in inst.zones if z[1] == inst.layers[-1]]
    inst.gain *= target / rms_ref(inst.bank, loud)
    return inst


def norm_hits(h, target=0.12, span=2.5):
    h.gain *= target / rms_ref(h.bank, h.layers[-1], span)
    return h


def peak_time(bank, rel):
    x = bank.load(rel).mean(axis=1)
    w = int(0.05 * SR)
    c = np.concatenate([[0], np.cumsum(x ** 2)])
    return float(np.argmax(c[w:] - c[:-w]) / SR)


class Kit:
    def __init__(self, bank):
        b = bank
        V, C = 'VSCO-2-CE', 'VCSL'
        P = lambda *xs: [f for f in xs]
        # --- pitched
        self.koto = norm_inst(Inst(b, f'{C}/Chordophones/Zithers/Dan Tranh/Normal', layer_v, release=0.6, max_shift=2.5))
        self.koto_vib = norm_inst(Inst(b, f'{C}/Chordophones/Zithers/Dan Tranh/Vibrato', layer_v, release=0.6))
        self.koto_trem = norm_inst(Inst(b, f'{C}/Chordophones/Zithers/Dan Tranh/Tremolo', layer_v, release=0.25))
        self.pluck = norm_inst(Inst(b, f'{C}/Chordophones/Composite Chordophones/Strumstick/Finger', layer_v, release=0.08))
        self.vln_spic = norm_inst(Inst(b, f'{V}/Strings/Violin Section/Spic', layer_v, release=0.08))
        self.vln_pizz = norm_inst(Inst(b, f'{V}/Strings/Violin Section/Pizz', layer_v, release=0.1))
        self.vln_trem = norm_inst(Inst(b, f'{V}/Strings/Violin Section/Trem', layer_v, release=0.35))
        self.vln_sus = norm_inst(Inst(b, f'{V}/Strings/Violin Section/susVib', layer_v, release=0.35))
        self.vla_spic = norm_inst(Inst(b, f'{V}/Strings/Viola Section/spic', layer_v, release=0.08))
        self.vc_spic = norm_inst(Inst(b, f'{V}/Strings/Cello Section/spic', layer_v, release=0.08))
        self.vc_pizz = norm_inst(Inst(b, f'{V}/Strings/Cello Section/pizzT', layer_v, release=0.12))
        self.vc_sus = norm_inst(Inst(b, f'{V}/Strings/Cello Section/susvib', layer_v, release=0.4))
        self.cb_spic = norm_inst(Inst(b, f'{V}/Strings/Solo Contrabass/Spic', layer_v, release=0.08))
        self.cb_pizz = norm_inst(Inst(b, f'{V}/Strings/Solo Contrabass/Pizz', layer_v, release=0.15))
        self.fl = norm_inst(Inst(b, f'{V}/Woodwinds/Flute/susNV', layer_v, release=0.18))
        self.fl_stac = norm_inst(Inst(b, f'{V}/Woodwinds/Flute/stac', layer_v, release=0.06))
        self.picc = norm_inst(Inst(b, f'{V}/Woodwinds/Piccolo/Sus', layer_v, release=0.15, max_shift=4))
        self.hn = norm_inst(Inst(b, f'{V}/Brass/F Horn/sus', layer_v, release=0.25))
        self.hn_stac = norm_inst(Inst(b, f'{V}/Brass/F Horn/stac', layer_v, release=0.08))
        self.tb = norm_inst(Inst(b, f'{V}/Brass/Tenor Trombone/sus', layer_v, release=0.25))
        self.tb_stac = norm_inst(Inst(b, f'{V}/Brass/Tenor Trombone/stac', layer_v, release=0.08))
        self.tuba_stac = norm_inst(Inst(b, f'{V}/Brass/Tuba/stac', layer_v, release=0.1))
        # --- drums (soft -> loud layers of round robins)
        d2 = f'{C}/Membranophones/Struck Membranophones/Bass Drum 2/'
        vb = f'{V}/VSCO 1 Percussion/drums/bass/'
        self.odaiko = norm_hits(Hits(b, [[d2 + 'bassdrum_hit_mp1.wav', d2 + 'bassdrum_hit_mp2.wav'],
                                         [d2 + 'bassdrum_hit_mf1.wav', d2 + 'bassdrum_hit_mf2.wav'],
                                         [d2 + 'bassdrum_hit_f.wav', vb + 'bdrum_f_1.wav', vb + 'bdrum_f_2.wav'],
                                         [d2 + 'bassdrum_hit_ff.wav', vb + 'bdrum_ff_1.wav', vb + 'bdrum_fff_1.wav', vb + 'bdrum_fff_2.wav']],
                                     cut=1.6), 0.16)
        self.odaiko_muted = norm_hits(Hits(b, [[vb + 'bdrum_muted_ff_1.wav'], [vb + 'bdrum_muted_fff_1.wav', vb + 'bdrum_muted_fff_2.wav']]), 0.14)
        tl = f'{V}/VSCO 1 Percussion/drums/tenor/tenor_lower/'
        th = f'{V}/VSCO 1 Percussion/drums/tenor/tenor_higher/'
        self.nagado = norm_hits(Hits(b, [[tl + f'tenor_mp_1.wav', tl + 'tenor_pp_1.wav'],
                                         [tl + f'tenor_mf_{i}.wav' for i in (1, 2, 3, 4)],
                                         [tl + f'tenor_f_{i}.wav' for i in (1, 2)] + [tl + f'tenor_ff_{i}.wav' for i in (1, 2, 3)],
                                         [tl + f'tenor_fff_{i}.wav' for i in (1, 2, 3, 4)]], cut=0.9), 0.13)
        self.shime = norm_hits(Hits(b, [[th + f'tenorH_p_{i}.wav' for i in (1, 2, 3)] + [th + 'tenorH_mp_1.wav', th + 'tenorH_mp_2.wav'],
                                        [th + f'tenorH_mf_{i}.wav' for i in (1, 2, 3)],
                                        [th + f'tenorH_f_{i}.wav' for i in (1, 2, 3)] + [th + f'tenorH_ff_{i}.wav' for i in (1, 2, 3)],
                                        [th + f'tenorH_ff_{i}.wav' for i in (4, 5, 6)] + [th + f'tenorH_fff_{i}.wav' for i in (1, 2, 3, 4)]],
                                   cut=0.45), 0.10)
        t1 = f'{C}/Membranophones/Struck Membranophones/Tom 1/'
        t2 = f'{C}/Membranophones/Struck Membranophones/Tom 2/'
        self.ka = norm_hits(Hits(b, [[t1 + 'TomH_rimS_v2_rr1_Mid.wav', t1 + 'TomH_rimS_v2_rr2_Mid.wav', t2 + 'TomL_rimS_v2_rr1_Mid.wav', t2 + 'TomL_rimS_v2_rr2_Mid.wav'],
                                     [t1 + 'TomH_rimS_v4_rr1_Mid.wav', t1 + 'TomH_rimS_v4_rr2_Mid.wav', t2 + 'TomL_rimS_v4_rr1_Mid.wav', t2 + 'TomL_rimS_v4_rr2_Mid.wav']],
                                 cut=0.25), 0.07)
        self.tom = norm_hits(Hits(b, [[t2 + f'Mallet/TomL_HitM_v{v}_rr{r}_Mid.wav' for v in (2, 3) for r in (1, 2)],
                                      [t2 + f'Mallet/TomL_HitM_v4_rr{r}_Mid.wav' for r in (1, 2)] + [t1 + f'Mallet/TomH_HitM_v4_rr{r}_Mid.wav' for r in (1, 2)]],
                                  cut=0.8), 0.11)
        wb = f'{C}/Idiophones/Struck Idiophones/Woodblock/'
        self.wood = norm_hits(Hits(b, [[wb + 'wood_click_mp.wav', wb + 'wood_click2_mp.wav'], [wb + 'wood_click_f_rr1.wav', wb + 'wood_click_f_rr2.wav', wb + 'wood_click_ff.wav']], cut=0.3), 0.06)
        fd = f'{C}/Membranophones/Struck Membranophones/Frame Drum/'
        self.frame = norm_hits(Hits(b, [[fd + f'HDrumS_HitMuted_v{v}_rr{r}_Sum.wav' for v in (2, 3) for r in (1, 2)],
                                        [fd + f'HDrumS_Hit_v3_rr{r}_Sum.wav' for r in (1, 2)] + [fd + f'HDrumL_Hit_v3_rr{r}_Sum.wav' for r in (1, 2)]], cut=0.4), 0.07)
        g = f'{C}/Idiophones/Struck Idiophones/Gong 1/'
        self.gong = norm_hits(Hits(b, [[g + 'gong_mf.wav'], [g + 'gong_f.wav', g + 'gong_2_f.wav'], [g + 'gong_fff.wav']]), 0.035)
        cy = f'{C}/Idiophones/Struck Idiophones/Clash Cymbals 1/'
        self.crash = norm_hits(Hits(b, [[cy + 'cymbal_crash1_mf1.wav', cy + 'cymbal_crash1_mf2.wav'], [cy + 'cymbal_crash1_ff2.wav', cy + 'cymbal_crash1_ff3.wav']]), 0.03)
        self.crash_short = norm_hits(Hits(b, [[cy + 'cymbal_crash1_short1.wav', cy + 'cymbal_crash1_short2.wav']]), 0.03)
        self.swell = norm_hits(Hits(b, [[d2 + 'bassdrum_cresc_short.wav']]), 0.1, span=30)
        self.swell_peak = peak_time(b, d2 + 'bassdrum_cresc_short.wav')
        self.roll = norm_hits(Hits(b, [[d2 + 'bassdrum_roll_fast_f.wav']]), 0.08, span=30)
        gl = f'{C}/Chordophones/Zithers/Dan Tranh/Gliss/'
        self.gliss_up = norm_hits(Hits(b, [[gl + 'Gliss_Up_Med_mf_1.wav'], [gl + 'Gliss_Up_Med_ff_1.wav']]), 0.09)
        self.gliss_dn = norm_hits(Hits(b, [[gl + 'Gliss_Dwn_Med_mf_1.wav'], [gl + 'Gliss_Dwn_Med_ff_1.wav']]), 0.09)
        self.timp_files = [f'{V}/Percussion/Timpani/Timpani{k}_Hit_v4_rr1_Sum.wav' if k > 1 else f'{V}/Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav' for k in range(1, 6)]


# ------------------------------------------------------------------ the score machinery

IN_SCALE = [0, 1, 5, 7, 8]          # miyako-bushi on the tonic (E: E F A B C)
EXTRA = [0, 1, 3, 5, 7, 8, 10]     # + G, D as passing tones (E phrygian)


class Song:
    def __init__(self, kit, bpm, bars, transpose, seed):
        self.k, self.bpm, self.bars, self.tr = kit, bpm, bars, transpose
        self.spb = 60.0 / bpm
        self.len = bars * 4 * self.spb + 4
        self.rng = np.random.default_rng(seed)
        mk = lambda *a, **kw: Track(*a, length_s=self.len, **kw)
        self.t = {
            'odaiko': mk('odaiko', pan=0.0, gain=1.4, hp=28, verb=0.16),
            'nagado': mk('nagado', pan=-0.12, gain=1.15, hp=45, verb=0.16),
            'shime': mk('shime', pan=0.3, gain=0.9, hp=120, verb=0.14),
            'ka': mk('ka', pan=-0.35, gain=0.9, hp=300, verb=0.15),
            'koto': mk('koto', pan=-0.38, gain=0.9, hp=90, verb=0.28),
            'shami': mk('shami', pan=0.42, gain=0.6, hp=120, verb=0.2),
            'low': mk('low', pan=-0.05, gain=0.85, hp=30, verb=0.14),
            'hi': mk('hi', pan=0.28, gain=0.62, hp=160, verb=0.32),
            'lead': mk('lead', pan=0.05, gain=1.0, hp=200, verb=0.34),
            'brass': mk('brass', pan=-0.18, gain=0.75, hp=60, verb=0.3),
            'fx': mk('fx', pan=0.0, gain=0.7, hp=60, verb=0.45),
        }

    def sec(self, beat):
        return beat * self.spb

    def note(self, track, inst, beat, dur_beats, m, vel, pan=None, bend=None, vib=None, gain=1.0, jitter=5):
        if m is None:
            return
        t = self.sec(beat) + self.rng.normal(0, jitter / 1000)
        v = float(np.clip(vel + self.rng.normal(0, 0.035), 0.05, 1))
        y = inst.render(m + self.tr, v, dur_beats * self.spb, bend=bend, vib=vib)
        self.t[track].add(t, y, pan=pan, gain=gain)

    def hit(self, track, h, beat, vel, pan=None, gain=1.0, tune=None, jitter=4):
        t = self.sec(beat) + self.rng.normal(0, jitter / 1000)
        v = float(np.clip(vel + self.rng.normal(0, 0.04), 0.05, 1))
        self.t[track].add(t, h.render(v, tune=tune), pan=pan, gain=gain)

    def line(self, track, inst, s, start_bar, vel=0.8, octave=0, gain=1.0, legato=1.0, pan=None, style='lead'):
        for beat, d, m, v, fl in parse_line(s, vel):
            if m is None:
                continue
            bend = (-1.0, 0.09) if '~' in fl else None
            vib = (0.22, 5.3, 0.28) if ('v' in fl and d * self.spb > 0.5) else None
            dd = d * (0.45 if '>' in fl else legato)
            self.note(track, inst, start_bar * 4 + beat, dd, m + 12 * octave, v, bend=bend, vib=vib, gain=gain, pan=pan)
            if 't' in fl:  # quick upper-neighbour grace (koto/flute ornament)
                self.note(track, inst, start_bar * 4 + beat - 0.12, 0.1, m + 12 * octave + 1, v * 0.8, gain=gain * 0.8, pan=pan)

    def drums(self, bar, pat, vel=0.85):
        """pat: lane -> 16-char string. O/o odaiko, M muted odaiko, N/n nagado, S/s shime, K/k ka (rim), W wood,
        F/f frame drum, T tom, X crash, G gong."""
        lanes = {'O': ('odaiko', self.k.odaiko, 1.0), 'o': ('odaiko', self.k.odaiko, 0.55),
                 'M': ('odaiko', self.k.odaiko_muted, 0.9),
                 'N': ('nagado', self.k.nagado, 0.95), 'n': ('nagado', self.k.nagado, 0.5),
                 'S': ('shime', self.k.shime, 0.95), 's': ('shime', self.k.shime, 0.45),
                 'K': ('ka', self.k.ka, 0.95), 'k': ('ka', self.k.ka, 0.45),
                 'W': ('ka', self.k.wood, 0.9), 'F': ('shime', self.k.frame, 0.9), 'f': ('shime', self.k.frame, 0.45),
                 'T': ('nagado', self.k.tom, 0.85), 'X': ('fx', self.k.crash, 0.9), 'x': ('fx', self.k.crash_short, 0.8),
                 'G': ('fx', self.k.gong, 0.95)}
        for lane in pat.values():
            assert len(lane) == 16, lane
            for i, c in enumerate(lane):
                if c == '.':
                    continue
                tr, h, v = lanes[c]
                self.hit(tr, h, bar * 4 + i / 4, v * vel)

    def swell_to(self, beat, vel=0.85):
        """Bass-drum crescendo roll timed so its loudest moment lands on `beat`."""
        self.hit('fx', self.k.swell, beat - self.k.swell_peak / self.spb, vel, jitter=0)

    def render(self):
        return master(list(self.t.values()))


def snap(m, tonic, scale=IN_SCALE):
    """Nearest pitch of the scale (tonic = MIDI pitch class root)."""
    best = None
    for o in range(-1, 2):
        for s in scale:
            c = (m // 12 + o) * 12 + (tonic % 12) + s
            if best is None or abs(c - m) < abs(best - m) or (abs(c - m) == abs(best - m) and c < best):
                best = c
    return best


# koto broken-chord figures per bass root, in semitones over the root (snapped to the in-scale of E)
KOTO_FIG = {
    'E': [0, 7, 12, 13, 12, 7, 5, 7], 'F': [0, 7, 12, 11, 12, 7, 4, 7], 'A': [0, 7, 12, 14, 12, 7, 3, 7],
    'C': [0, 7, 12, 11, 12, 7, 5, 4], 'B': [0, 6, 12, 13, 12, 6, 5, 6], 'G': [0, 7, 12, 9, 12, 7, 5, 4],
    'D': [0, 7, 12, 10, 12, 7, 6, 7],
}
ROOT = {'E': midi('E3'), 'F': midi('F3'), 'G': midi('G3'), 'A': midi('A3'), 'B': midi('B2'), 'C': midi('C3'), 'D': midi('D3')}
FIFTH = {'E': 7, 'F': 7, 'G': 7, 'A': 7, 'B': 6, 'C': 7, 'D': 7}


def koto_bar(S, bar, root, vel=0.72, octave=0, inst=None, pattern=None, accent=(0, 3, 6)):
    fig = pattern or KOTO_FIG[root]
    for i, iv in enumerate(fig):
        m = ROOT[root] + iv + 12 * octave
        S.note('koto', inst or S.k.koto, bar * 4 + i * 0.5, 0.5, m, vel + (0.12 if i in accent else 0))


def low_bar(S, bar, root, vel=0.75, pattern='RRRORRRO', octave=-1, bass=True):
    """Driving low strings 8ths: R root, O octave up, F fifth, . rest."""
    base = ROOT[root] + 12 * octave
    if root in 'FGA':
        base -= 12 if base > midi('E2') + 5 else 0
    for i, c in enumerate(pattern):
        if c == '.':
            continue
        m = base + {'R': 0, 'O': 12, 'F': FIFTH[root]}[c]
        v = vel + (0.12 if i in (0, 3, 6) else 0)
        S.note('low', S.k.vc_spic, bar * 4 + i * 0.5, 0.45, m, v)
        if bass:
            S.note('low', S.k.cb_spic, bar * 4 + i * 0.5, 0.45, m - 12, v * 0.9, gain=0.8)


def stab(S, bar, beat, root, vel=0.9, dur=0.6, inst=None, top=True):
    """Brass power chord: root, fifth, octave (open, wafuu-friendly)."""
    r = ROOT[root] + (12 if ROOT[root] < midi('D3') else 0)
    for iv, ins in ((0, inst or S.k.tb_stac), (FIFTH[root], S.k.hn_stac), (12, S.k.hn_stac)):
        S.note('brass', ins, bar * 4 + beat, dur, r + iv - (12 if ins is S.k.tb_stac else 0), vel)


def pad(S, bar, beats, root, vel=0.55, inst=None, octave=1):
    r = ROOT[root] + 12 * octave
    for iv in (0, FIFTH[root], 12):
        S.note('hi', inst or S.k.vln_trem, bar * 4, beats, r + iv, min(1, vel + 0.18), jitter=12, gain=0.9)


def timp(S, bar, beat, root, vel=0.9):
    # timpani hit re-pitched to the bass root (the drum nearest in pitch, <= ~3 semitones)
    S.note('odaiko', S.k.timp, bar * 4 + beat, 1.5, ROOT[root] - 12, vel)


# ------------------------------------------------------------------ grooves (16ths per bar)

G_DRIVE = {'O': 'O.....o...O.....', 'N': 'N..N..N.N..N..N.', 'S': 's.s.S.s.s.s.S.s.', 'K': '..k...k...k...K.'}
G_DRIVE2 = {'O': 'O.....o...O...o.', 'N': 'N..N..N.N.N.N.N.', 'S': 's.s.S.s.s.s.S.s.', 'K': '..k...k...k.K.K.'}
G_FILL = {'O': 'O.......O.......', 'N': 'N..N..N.NNNNNNNN', 'S': 's.s.s.s.ssssSSSS', 'K': '................'}
G_HALF = {'O': 'O...............', 'N': '........N.......', 'S': 's...s...s...s...', 'K': '............K...'}
G_HALF2 = {'O': 'O.........O.....', 'N': '......N.N.......', 'S': 's...s...s...s.s.', 'K': '....k.......K...'}
G_BUILD = [{'O': 'O...............', 'K': '........K.......'}, {'O': 'O.......O.......', 'K': '....K.......K...'},
           {'O': 'O...O...O...O...', 'N': '..N...N...N...N.'}, {'O': 'O.......O.......', 'N': 'N.N.N.N.NNNNNNNN', 'S': '........SSSSSSSS'}]
G_FAST = {'O': 'O.....o...O.....', 'N': 'N.NN..N.N.NN..N.', 'S': 'sSsSsSsSsSsSsSsS', 'K': '....K.......K...'}
G_SWING = {'O': 'O.....O.........', 'N': 'N..N....N..N..N.', 'S': 'S.sS.sS.sS.sS.sS', 'K': '....k..k....k..K'}


def drum_section(S, start, nbars, groove, alt=None, fill_every=4, vel=0.85, crash_first=True):
    for i in range(nbars):
        b = start + i
        if fill_every and (i + 1) % fill_every == 0 and i:
            S.drums(b, G_FILL, vel)
        else:
            S.drums(b, alt if (alt and i % 2) else groove, vel)
    if crash_first:
        S.hit('fx', S.k.crash, start * 4, 0.85)


def timp_setup(S):
    # each timpani drum's own measured pitch decides its root
    from ostlib import Inst as _I
    class Timp:
        pass
    t = Timp()
    t.zones = []
    roots = TIMP_ROOTS
    for rel, r in zip(S.k.timp_files, roots):
        t.zones.append((r, 0, rel))
    def render(m, vel, dur, bend=None, vib=None):
        r, _, rel = min(t.zones, key=lambda z: abs(z[0] - m))
        x = S.k.odaiko.bank.shifted(rel, m - r)
        return x[:int(2.2 * SR)] * (0.45 + 0.55 * vel) * TIMP_GAIN
    t.render = render
    S.k.timp = t


TIMP_ROOTS = [midi('C3'), midi('B2'), midi('G2'), midi('E2'), midi('C2')]  # replaced by measure_timpani()
TIMP_GAIN = 1.0


def measure_timpani(bank, kit):
    """Rough pitch of each timpani hit: strongest spectral peak 50-260 Hz over 0.15-0.9 s."""
    global TIMP_ROOTS, TIMP_GAIN
    roots = []
    for rel in kit.timp_files:
        x = bank.load(rel).mean(axis=1)
        seg = x[int(0.15 * SR):int(0.9 * SR)]
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 17))
        f = np.fft.rfftfreq(1 << 17, 1 / SR)
        band = (f > 50) & (f < 260)
        f0 = f[band][np.argmax(spec[band])]
        roots.append(69 + 12 * np.log2(f0 / 440))
    TIMP_ROOTS = roots
    TIMP_GAIN = 0.12 / rms_ref(bank, kit.timp_files)
    return roots


# ------------------------------------------------------------------ the four takes

def take_A(kit):
    """ONI GATE: 160 BPM, E in-scale. Taiko groove + koto ostinato, flute lead with scoops, strings + horn stabs."""
    S = Song(kit, 160, 52, 0, 11)
    timp_setup(S)
    mel = ('E5:1.5~ F5:.5 E5:1 B4:1 | C5:1.5 B4:.5 A4:1 F4:1 | A4:.5 B4:.5 C5:1 B4:.5 A4:.5 F4:1 | E4:3v r:.5 B4:.5 | '
           'E5:1.5~ F5:.5 A5:1 F5:1 | E5:1.5 C5:.5 B4:1 A4:1 | B4:.5 C5:.5 E5:1 F5:.5 E5:.5 C5:1 | B4:3v r:1')
    mel2 = mel.rsplit('|', 1)[0] + '| E5:3v r:1'
    prog_riff = ['E', 'E', 'F', 'E', 'E', 'E', 'C', 'B']
    prog_theme = ['E', 'F', 'A', 'E', 'A', 'F', 'C', 'B']
    # intro 0-3
    for i, g in enumerate(G_BUILD):
        S.drums(i, g, 0.6 + 0.1 * i)
    S.note('low', kit.vc_sus, 0, 16, midi('E2'), 0.5)
    S.note('low', kit.cb_spic, 0, 1, midi('E1'), 0.8)
    S.swell_to(4 * 4)
    S.hit('koto', kit.gliss_up, 3 * 4 + 2.2, 0.8)
    S.hit('fx', kit.gong, 4 * 4, 0.9)
    # riff 4-11
    drum_section(S, 4, 8, G_DRIVE, G_DRIVE2)
    for i, r in enumerate(prog_riff):
        b = 4 + i
        koto_bar(S, b, 'E' if r in 'EB' else r)
        low_bar(S, b, r)
        if i % 2 == 0:
            stab(S, b, 0, r, 0.85)
            stab(S, b, 1.5, r, 0.7, dur=0.3)
        pad(S, b, 4, r, 0.42)
    # theme 12-19 (flute), 20-27 (flute + violins octave, horns)
    for half, (start, m) in enumerate(((12, mel), (20, mel2))):
        drum_section(S, start, 8, G_DRIVE, G_DRIVE2, vel=0.8 + 0.08 * half)
        S.line('lead', kit.fl, m, start, vel=0.75 + 0.1 * half, octave=0)
        if half:
            S.line('hi', kit.vln_sus, m, start, vel=0.7, octave=0, gain=0.9)
            S.line('brass', kit.hn, m, start, vel=0.6, octave=-1, gain=0.7)
        for i, r in enumerate(prog_theme):
            b = start + i
            koto_bar(S, b, r, vel=0.62)
            low_bar(S, b, r, 0.72)
            if i % 4 == 0:
                stab(S, b, 0, r, 0.8)
            if not half:
                pad(S, b, 4, r, 0.38)
    # bridge 28-35 half time: trombones + cellos sing, koto tremolo
    br = 'C4:4 | B3:4 | A3:2 B3:2 | E3:4 | C4:3 E4:1 | F4:4 | E4:2 C4:2 | B3:4v'
    br_prog = ['C', 'B', 'A', 'E', 'C', 'F', 'C', 'B']
    for i, r in enumerate(br_prog):
        b = 28 + i
        S.drums(b, G_HALF if i % 2 == 0 else G_HALF2, 0.85)
        S.note('koto', kit.koto_trem, b * 4, 4, ROOT[r] + 12, 0.6)
        S.note('low', kit.cb_pizz, b * 4, 2, ROOT[r] - 12, 0.8)
        low_bar(S, b, r, 0.6, pattern='R...R.R.', bass=False)
        timp(S, b, 0, r, 0.85)
    S.line('brass', kit.tb, br, 28, vel=0.75, legato=0.95)
    S.line('brass', kit.hn, br, 28, vel=0.7, octave=1, gain=0.8)
    S.line('hi', kit.vc_sus, br, 28, vel=0.65, octave=0, gain=0.8)
    S.hit('fx', kit.gong, 28 * 4, 0.8)
    # break 36-39: drums call and response, koto glissandos
    S.drums(36, {'O': 'O.....O.....O...', 'K': '...K.....K......'}, 0.9)
    S.drums(37, {'N': 'N..N..N.N..N..N.', 'K': 'k.k.k.k.k.k.k.k.'}, 0.85)
    S.drums(38, {'O': 'O.....O.....O...', 'K': '...K.....K......'}, 0.95)
    S.drums(39, {'N': 'NNNNNNNNNNNNNNNN', 'O': 'O.......O...O.O.', 'S': '........SSSSSSSS'}, 0.95)
    S.hit('koto', kit.gliss_dn, 37 * 4, 0.7)
    S.hit('koto', kit.gliss_up, 39 * 4 + 1.6, 0.9)
    # climax 40-47: melody in horns + violins + flute an octave up
    drum_section(S, 40, 8, G_DRIVE2, G_DRIVE, vel=0.95)
    S.line('lead', kit.fl, mel2, 40, vel=0.9, octave=1, gain=0.8)
    S.line('hi', kit.vln_sus, mel2, 40, vel=0.85)
    S.line('brass', kit.hn, mel2, 40, vel=0.85, octave=-1)
    S.line('brass', kit.tb, mel2, 40, vel=0.75, octave=-2, gain=0.6)
    for i, r in enumerate(prog_theme):
        b = 40 + i
        koto_bar(S, b, r, vel=0.7)
        low_bar(S, b, r, 0.85)
        stab(S, b, 0, r, 0.9)
        timp(S, b, 0, r, 0.8)
    # outro 48-51: riff, then the last hits
    drum_section(S, 48, 3, G_DRIVE, crash_first=True, fill_every=0)
    for i, r in enumerate(['E', 'F', 'E']):
        koto_bar(S, 48 + i, r)
        low_bar(S, 48 + i, r, 0.85)
    S.drums(51, {'O': 'O.....O.....O...', 'N': 'N.....N.....N...', 'K': '...K.....K......'}, 1.0)
    for beat in (0, 1.5, 3):
        stab(S, 51, beat, 'E', 0.95, dur=0.5 if beat < 3 else 1.6)
    S.note('low', kit.cb_spic, 51 * 4 + 3, 1, midi('E1'), 1.0)
    S.note('low', kit.vc_spic, 51 * 4 + 3, 1, midi('E2'), 1.0)
    S.hit('fx', kit.gong, 51 * 4 + 3, 1.0)
    S.hit('fx', kit.crash, 51 * 4 + 3, 0.95)
    return S


def take_B(kit):
    """RED LANTERN DUEL: 176 BPM, A in-scale (+5). Fast staccato tune on flute + violins, plucked 'shamisen' chops."""
    S = Song(kit, 176, 52, 5, 22)
    timp_setup(S)
    mel = ('E5:.5 E5:.5 F5:.5 E5:.5 B4:1 A4:1 | B4:.5 C5:.5 B4:.5 A4:.5 F4:1 E4:1 | '
           'E5:.5 E5:.5 F5:.5 A5:.5 F5:1 E5:1 | C5:.5 B4:.5 A4:.5 B4:.5 E4:2v | '
           'A4:.5 A4:.5 B4:.5 C5:.5 E5:1 C5:1 | B4:.5 C5:.5 E5:.5 F5:.5 E5:2v | '
           'F5:.5 E5:.5 C5:.5 B4:.5 C5:.5 B4:.5 A4:.5 F4:.5 | E4:2 B4:1 E5:1!')
    prog = ['E', 'E', 'E', 'E', 'A', 'B', 'F', 'E']
    def chops(b, r, vel=0.7):  # offbeat plucked chops (strumstick + violin pizz): the shamisen role
        for i in range(8):
            if i % 2 == 1 or i == 0:
                m = ROOT[r] + 12 + (0 if i % 4 != 3 else FIFTH[r])
                S.note('shami', kit.pluck, b * 4 + i * 0.5, 0.3, m, vel + (0.1 if i == 0 else 0))
                S.note('shami', kit.vln_pizz, b * 4 + i * 0.5, 0.3, m + 12, vel * 0.8, gain=0.7)
    # intro 0-3: shime roll + koto + violin pizz motif
    S.drums(0, {'S': 's.s.s.s.s.s.s.s.', 'K': 'K.......K.......'}, 0.6)
    S.drums(1, {'S': 's.s.s.s.s.s.s.s.', 'K': 'K.......K...K...', 'O': 'O...............'}, 0.7)
    S.drums(2, {'S': 'sSsSsSsSsSsSsSsS', 'N': 'N...N...N...N...', 'O': 'O...............'}, 0.8)
    S.drums(3, {'S': 'SSSSSSSSSSSSSSSS', 'N': 'N.N.N.N.NNNNNNNN', 'O': 'O.......O.......'}, 0.9)
    for b in range(4):
        koto_bar(S, b, 'E', vel=0.55 + 0.08 * b, octave=0)
    S.hit('koto', kit.gliss_up, 3 * 4 + 2.4, 0.9)
    # A 4-11: riff on violins spic + koto, chops
    riff = 'E4:.5 E4:.5 B4:.5 E4:.5 F4:.5 E4:.5 C5:.5 B4:.5 | ' * 2
    drum_section(S, 4, 8, G_FAST, G_DRIVE2)
    for i, r in enumerate(prog):
        b = 4 + i
        koto_bar(S, b, r, vel=0.7)
        low_bar(S, b, r, 0.8, pattern='RRORRROR')
        chops(b, r)
        if i % 2 == 0:
            stab(S, b, 0, r, 0.85, dur=0.4)
    for k in range(4):
        S.line('hi', kit.vln_spic, riff[:-2], 4 + 2 * k, vel=0.75, octave=0, gain=0.8, legato=0.5)
    # B 12-19 tune on flute stac + violins spic; 20-27 again with piccolo on top + horns
    for half, start in enumerate((12, 20)):
        drum_section(S, start, 8, G_FAST, G_DRIVE2, vel=0.85 + 0.07 * half)
        S.line('lead', kit.fl_stac if not half else kit.fl, mel, start, vel=0.8, legato=0.8 if half else 0.6)
        S.line('hi', kit.vln_spic, mel, start, vel=0.75, gain=0.75, legato=0.5)
        if half:
            S.line('lead', kit.picc, mel, start, vel=0.65, octave=1, gain=0.45)
            S.line('brass', kit.hn, mel, start, vel=0.6, octave=-1, gain=0.6)
        for i, r in enumerate(prog):
            b = start + i
            koto_bar(S, b, r, vel=0.58)
            low_bar(S, b, r, 0.78, pattern='RRORRROR')
            chops(b, r, 0.6)
            if i % 4 == 0:
                stab(S, b, 0, r, 0.85)
    # C 28-35: half-time breath, koto tremolo + cello line, taiko big
    cl = 'A3:4 | B3:2 C4:2 | E4:4 | F4:2 E4:2 | C4:4 | B3:2 A3:2 | F3:2 A3:2 | B3:4'
    for i, r in enumerate(['A', 'B', 'E', 'F', 'C', 'B', 'F', 'B']):
        b = 28 + i
        S.drums(b, G_HALF2 if i % 2 else G_HALF, 0.85)
        S.note('koto', kit.koto_trem, b * 4, 4, ROOT[r] + 12, 0.55)
        pad(S, b, 4, r, 0.45)
        timp(S, b, 0, r, 0.8)
    S.line('low', kit.vc_sus, cl, 28, vel=0.75, gain=1.1)
    S.line('brass', kit.tb, cl, 28, vel=0.6, octave=-1, gain=0.7)
    S.drums(35, G_FILL, 0.95)
    # D 36-47: tune twice, full
    for half, start in enumerate((36, 44)):
        nb = 8 if not half else 4
        drum_section(S, start, nb, G_FAST, G_DRIVE2, vel=0.95)
        m = mel if not half else mel.split('|')
        if half:
            m = '|'.join(m[4:])
        S.line('lead', kit.fl, m, start, vel=0.9, octave=1 if not half else 0, gain=0.8)
        S.line('hi', kit.vln_sus, m, start, vel=0.85)
        S.line('brass', kit.hn, m, start, vel=0.8, octave=-1)
        pr = prog if not half else prog[4:]
        for i, r in enumerate(pr):
            b = start + i
            koto_bar(S, b, r, vel=0.65)
            low_bar(S, b, r, 0.85, pattern='RRORRROR')
            chops(b, r, 0.65)
            stab(S, b, 0, r, 0.9)
    # end 48-51
    drum_section(S, 48, 3, G_FAST, fill_every=0)
    for i, r in enumerate(['E', 'F', 'E']):
        koto_bar(S, 48 + i, r)
        low_bar(S, 48 + i, r, 0.85, pattern='RRORRROR')
        chops(48 + i, r)
    S.drums(51, {'O': 'O..O..O.........', 'N': 'N..N..N.........', 'S': 'S..S..S.........'}, 1.0)
    for beat in (0, 0.75, 1.5):
        stab(S, 51, beat, 'E', 1.0, dur=0.35 if beat < 1.5 else 1.8)
    S.note('low', kit.cb_spic, 51 * 4 + 1.5, 1, midi('E1'), 1.0)
    S.hit('fx', kit.gong, 51 * 4 + 1.5, 1.0)
    S.hit('fx', kit.crash, 51 * 4 + 1.5, 0.95)
    return S


def take_C(kit):
    """SHOGUN'S LAST STAND: 132 BPM, D in-scale (-2). Heavy half-time taiko, low brass theme, koto tremolo + glissandos."""
    S = Song(kit, 132, 40, -2, 33)
    timp_setup(S)
    mel = 'E4:2~ F4:1 E4:1 | C4:2 B3:2v | A3:1 B3:1 C4:1 E4:1 | F4:3v E4:1 | A4:2~ F4:1 E4:1 | C4:1.5 B3:.5 A3:2 | B3:1 C4:1 E4:1 F4:1 | E4:4v'
    prog = ['E', 'C', 'A', 'F', 'A', 'F', 'B', 'E']
    G_HEAVY = {'O': 'O.....O...O.....', 'N': '....N.......N...', 'S': 's.s.s.s.s.s.s.s.', 'K': '..........k...K.'}
    G_HEAVY2 = {'O': 'O.....O.O.....O.', 'N': '....N.......N.NN', 'S': 's.s.s.s.s.s.sSsS', 'K': '..k.......k...K.'}
    # intro 0-3: slow big hits, gong, koto glissando
    for b in range(4):
        S.drums(b, {'O': 'O.......O.......' if b < 3 else 'O...O...O.O.OOOO', 'K': '......K.......K.'}, 0.65 + 0.1 * b)
        S.note('low', kit.vc_sus, b * 4, 4, midi('E2'), 0.55)
        S.note('low', kit.cb_pizz, b * 4, 2, midi('E1'), 0.8)
    S.hit('fx', kit.gong, 0, 0.8)
    S.hit('koto', kit.gliss_dn, 1 * 4, 0.6)
    S.hit('koto', kit.gliss_up, 3 * 4 + 2.2, 0.9)
    # A 4-11: theme on horns + trombones unison (octaves), cellos; koto ostinato quarter-note
    for half, start in enumerate((4, 12)):
        for i in range(8):
            S.drums(start + i, G_HEAVY2 if i % 2 else G_HEAVY, 0.85 + 0.05 * half)
        S.hit('fx', kit.crash, start * 4, 0.85)
        S.line('brass', kit.hn, mel, start, vel=0.75 + 0.1 * half, octave=1 if half else 0)
        S.line('brass', kit.tb, mel, start, vel=0.75, octave=-1 if not half else 0, gain=0.85)
        if half:
            S.line('hi', kit.vln_sus, mel, start, vel=0.75, octave=1, gain=0.8)
            S.line('lead', kit.fl, mel, start, vel=0.7, octave=2, gain=0.6)
        for i, r in enumerate(prog):
            b = start + i
            koto_bar(S, b, r, vel=0.62)
            low_bar(S, b, r, 0.78, pattern='R.RRR.RO')
            timp(S, b, 0, r, 0.85)
            if not half:
                pad(S, b, 4, r, 0.4)
    # B 20-27: koto lead (with bends) over taiko half-time, low strings
    kmel = 'B4:1~ C5:.5 B4:.5 A4:1 F4:1 | E4:3v r:1 | A4:1~ B4:.5 C5:.5 E5:1 C5:1 | B4:4v | C5:1~ B4:.5 A4:.5 F4:1 A4:1 | B4:2 C5:1 E5:1 | F5:1.5 E5:.5 C5:1 B4:1 | E5:4v'
    for i, r in enumerate(['A', 'E', 'A', 'B', 'F', 'B', 'F', 'E']):
        b = 20 + i
        S.drums(b, G_HALF2 if i % 2 else G_HALF, 0.85)
        S.note('low', kit.vc_sus, b * 4, 4, ROOT[r] - 12 + (12 if ROOT[r] < midi('C3') else 0), 0.6)
        S.note('low', kit.cb_pizz, b * 4, 2, ROOT[r] - 24 + (12 if ROOT[r] < midi('C3') else 0), 0.75)
        pad(S, b, 4, r, 0.35)
    S.line('koto', kit.koto, kmel, 20, vel=0.85, octave=-1, gain=1.2)
    S.line('koto', kit.koto_vib, kmel, 20, vel=0.5, octave=-1, gain=0.4)
    S.hit('fx', kit.gong, 20 * 4, 0.75)
    S.drums(27, G_FILL, 0.95)
    # C 28-35: theme tutti
    for i in range(8):
        S.drums(28 + i, G_HEAVY2 if i % 2 else G_HEAVY, 1.0)
    S.hit('fx', kit.crash, 28 * 4, 0.95)
    S.line('brass', kit.hn, mel, 28, vel=0.95, octave=1)
    S.line('brass', kit.tb, mel, 28, vel=0.9, octave=0)
    S.line('hi', kit.vln_sus, mel, 28, vel=0.9, octave=1)
    S.line('lead', kit.fl, mel, 28, vel=0.85, octave=2, gain=0.7)
    for i, r in enumerate(prog):
        b = 28 + i
        koto_bar(S, b, r, vel=0.7)
        low_bar(S, b, r, 0.9, pattern='R.RRR.RO')
        timp(S, b, 0, r, 0.95)
        stab(S, b, 0, r, 0.9)
    # end 36-39
    for b in range(36, 39):
        S.drums(b, {'O': 'O.......O.......', 'N': '....N.......N...', 'K': '......K.......K.'}, 0.85)
        koto_bar(S, b, 'E', vel=0.6)
        S.note('low', kit.vc_sus, b * 4, 4, midi('E2'), 0.6)
    S.drums(39, {'O': 'O...O...O.......', 'N': 'N...N...N.......'}, 1.0)
    for beat in (0, 1, 2):
        stab(S, 39, beat, 'E', 1.0, dur=0.5 if beat < 2 else 2.2)
    S.hit('fx', kit.gong, 39 * 4 + 2, 1.0)
    S.note('low', kit.cb_spic, 39 * 4 + 2, 1, midi('E1'), 1.0)
    return S


def take_D(kit):
    """NIGHT PARADE: 152 BPM, G# in-scale (+4). Koto lead (bends, graces), flute answers, pizz strings, playful drive."""
    S = Song(kit, 152, 48, 4, 44)
    timp_setup(S)
    kmel = ('B4:.5 E5:.5 r:.5 E5:.5 F5:.5 E5:.5 B4:1 | C5:.5 B4:.5 A4:.5 B4:.5~ r:1 E4:1 | '
            'A4:.5 B4:.5 C5:.5 E5:.5 r:.5 F5:.5 E5:1 | B4:3v r:1 | '
            'E5:.5 F5:.5 A5:.5 F5:.5 E5:.5 C5:.5 B4:1 | A4:.5 B4:.5 C5:.5 A4:.5 F4:1 E4:1 | '
            'E4:.5 F4:.5 A4:.5 B4:.5 C5:.5 B4:.5 E5:1! | E5:2v r:2')
    fl_ans = ('r:4 | r:2 E5:.5 F5:.5 E5:1 | r:4 | r:2 C5:.5 B4:.5 A4:1 | r:4 | r:2 B4:.5 C5:.5 E5:1 | r:4 | r:2 F5:1~ E5:1')
    prog = ['E', 'C', 'A', 'B', 'E', 'F', 'A', 'E']
    def pizz_bar(b, r, vel=0.65):
        for i, iv in enumerate([0, 12, 7, 12, 0, 12, 7, 13 if r == 'E' else 12]):
            S.note('shami', kit.vln_pizz, b * 4 + i * 0.5, 0.3, ROOT[r] + iv, vel + (0.1 if i in (0, 3, 6) else 0))
            if i % 2 == 0:
                S.note('low', kit.vc_pizz, b * 4 + i * 0.5, 0.4, ROOT[r] - 12 + (12 if ROOT[r] < midi('C3') else 0), vel)
    # intro 0-3: woodblock + frame drum, koto solo pick-up
    S.drums(0, {'W': 'W.....W.....W...', 'F': 'f.f.f.f.f.f.f.f.'}, 0.65)
    S.drums(1, {'W': 'W.....W.....W.W.', 'F': 'f.f.f.f.f.f.f.f.', 'O': 'O...............'}, 0.7)
    S.drums(2, {'W': 'W.....W.....W...', 'F': 'fFfFfFfFfFfFfFfF', 'O': 'O.......O.......', 'N': '....N.......N...'}, 0.8)
    S.drums(3, G_FILL, 0.85)
    S.line('koto', kit.koto, 'E4:.5 B4:.5 E5:1 F5:.5 E5:.5 B4:1 | C5:.5 B4:.5 A4:.5 F4:.5 E4:2v | E4:.5 B4:.5 E5:1 F5:.5 E5:.5 A5:1 | F5:1 E5:1 C5:1 B4:1', 0, vel=0.7, octave=-1, gain=1.15)
    # A 4-11 koto tune, 12-19 koto + flute answers + violins pad
    for half, start in enumerate((4, 12)):
        drum_section(S, start, 8, G_SWING, G_DRIVE, vel=0.82 + 0.06 * half)
        S.line('koto', kit.koto, kmel, start, vel=0.85, octave=-1, gain=1.25)
        if half:
            S.line('lead', kit.fl, fl_ans, start, vel=0.75, octave=0)
        for i, r in enumerate(prog):
            b = start + i
            pizz_bar(b, r, 0.6)
            if half:
                pad(S, b, 4, r, 0.4)
            if i % 4 == 0:
                stab(S, b, 0, r, 0.8)
    # B 20-27: flute takes the tune (octave up), koto ostinato, horns answer
    drum_section(S, 20, 8, G_DRIVE2, G_SWING, vel=0.9)
    S.line('lead', kit.fl, kmel, 20, vel=0.85, octave=0, legato=0.95)
    S.line('brass', kit.hn, fl_ans, 20, vel=0.75, octave=-1)
    for i, r in enumerate(prog):
        b = 20 + i
        koto_bar(S, b, r, vel=0.62)
        low_bar(S, b, r, 0.75, pattern='R.RO.RRO')
        if i % 2 == 0:
            stab(S, b, 0, r, 0.8)
    # break 28-31: drums + koto glissandos
    S.drums(28, {'O': 'O.....O.....O...', 'W': '...W.....W....W.'}, 0.9)
    S.drums(29, {'N': 'N..N..N.N..N..N.', 'F': 'f.f.f.f.f.f.f.f.'}, 0.85)
    S.drums(30, {'O': 'O.....O.....O...', 'W': '...W.....W....W.'}, 0.95)
    S.drums(31, G_FILL, 1.0)
    S.hit('koto', kit.gliss_dn, 28 * 4 + 2, 0.7)
    S.hit('koto', kit.gliss_up, 31 * 4 + 1.8, 0.9)
    # C 32-43: full — koto + flute octave unison, violins, horns
    drum_section(S, 32, 8, G_DRIVE2, G_SWING, vel=0.98)
    S.line('koto', kit.koto, kmel, 32, vel=0.95, octave=-1, gain=1.25)
    S.line('lead', kit.fl, kmel, 32, vel=0.9, octave=0, gain=0.8, legato=0.9)
    S.line('hi', kit.vln_sus, kmel, 32, vel=0.8, octave=0, gain=0.8)
    S.line('brass', kit.hn, kmel, 32, vel=0.75, octave=-1, gain=0.7)
    for i, r in enumerate(prog):
        b = 32 + i
        pizz_bar(b, r, 0.65)
        low_bar(S, b, r, 0.85, pattern='R.RO.RRO')
        stab(S, b, 0, r, 0.9)
        timp(S, b, 0, r, 0.8)
    for i, r in enumerate(['E', 'C', 'A', 'B']):
        b = 40 + i
        S.drums(b, G_SWING if i < 3 else G_FILL, 0.9)
        koto_bar(S, b, r, vel=0.7)
        pizz_bar(b, r, 0.6)
        low_bar(S, b, r, 0.8, pattern='R.RO.RRO')
    S.line('lead', kit.fl, fl_ans.split('|', 4)[-1] if False else 'r:2 E5:.5 F5:.5 E5:1 | r:2 C5:.5 B4:.5 A4:1 | r:2 B4:.5 C5:.5 E5:1 | F5:2v E5:2', 40, vel=0.85)
    # end 44-47
    drum_section(S, 44, 3, G_DRIVE2, fill_every=0)
    S.line('koto', kit.koto, 'B4:.5 E5:.5 r:.5 E5:.5 F5:.5 E5:.5 B4:1 | C5:.5 B4:.5 A4:.5 B4:.5 r:1 E4:1 | E4:.5 F4:.5 A4:.5 B4:.5 C5:.5 B4:.5 E5:1!', 44, vel=0.9, octave=-1, gain=1.25)
    for i, r in enumerate(['E', 'C', 'B']):
        pizz_bar(44 + i, r)
    S.drums(47, {'O': 'O.....O.....O...', 'N': 'N.....N.....N...', 'W': '...W.....W......'}, 1.0)
    for beat in (0, 1.5, 3):
        stab(S, 47, beat, 'E', 0.95, dur=0.5 if beat < 3 else 1.8)
    S.note('koto', kit.koto_vib, 47 * 4 + 3, 2, midi('E4'), 0.9)
    S.hit('fx', kit.gong, 47 * 4 + 3, 1.0)
    S.hit('fx', kit.crash, 47 * 4 + 3, 0.9)
    return S


TAKES = {'A': ('oni_gate', take_A), 'B': ('red_lantern_duel', take_B), 'C': ('shoguns_last_stand', take_C),
         'D': ('night_parade', take_D)}

if __name__ == '__main__':
    idx, out = sys.argv[1], sys.argv[2]
    which = sys.argv[3:] or list(TAKES)
    bank = Bank(idx)
    kit = Kit(bank)
    print('timpani roots', [round(r, 1) for r in measure_timpani(bank, kit)])
    for w in which:
        name, fn = TAKES[w]
        S = fn(kit)
        y = S.render()
        end = int((S.bars * 4 * S.spb + 3.0) * SR)  # keep 3 s of tail after the last bar
        y = y[:end]
        y[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))[:, None]
        write_wav(f'{out}/take{w}_{name}.wav', y)
        print(w, name, f'{len(y) / SR:.1f}s', f'{S.bpm} bpm')
