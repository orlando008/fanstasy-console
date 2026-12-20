# Daemon Defender's audio: carts/src/daemon-defender/audio.json.
#   python3 carts/src/daemon-defender/audio.py carts/src/daemon-defender/audio.json
# Songs: 0 title, 1 bios (the shop between waves), 2 combat (waves 1-7), 3 overdrive (later and boss waves), 4 crash (game
# over, plays once). Effects 0..26 are numbered as the SFX table in code.js. Dark synthwave: saw and pulse basses, pulse arps,
# string and choir pads, electric piano, sampled drums, each song in its own minor key and echo.
# Rules (playbook section 5): leads quiet, octave 4, no vibrato, a pad or arp before the lead enters; songs on channels 0-5
# (lead 0, counter or arp 1, bass 2, pad 3 and 4, drums 5; the tempo on row 0 of channel 7), effects on 6 and 7.
# After a change: node tools/devkit/music/loud.mjs carts/daemon-defender.nova --check, python3 tools/devkit/music/clash.py
# carts/src/daemon-defender/audio.json and node tools/devkit/music/sfx.mjs carts/daemon-defender.nova 7.
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/devkit/music'))
from kit import *

a = Audio(chip=2)
a.sample(kick()); a.sample(snare()); a.sample(hat(0.05, 70, 3)); a.sample(hat(0.15, 22, 5))

# --- Song voices ---
a.instrument('KICK', 'sample', 0, 0, 15, 0, 13, sample=0, echo=1)
a.instrument('SNARE', 'sample', 0, 0, 15, 0, 11, sample=1, echo=6)
a.instrument('HAT', 'sample', 0, 0, 15, 0, 5, pan=0.25, sample=2)
a.instrument('OHAT', 'sample', 0, 0, 15, 0, 5, pan=-0.2, sample=3, echo=3)
a.voice('CLAP', 'clap', 9, 0.05, echo=6)
a.voice('CYMBAL', 'crash', 6, 0.1)
a.voice('TOM', 'tom', 10, 0.0)
a.instrument('SAWBASS', 'saw', 0, 14, 7, 4, 6, curve='exp')
a.instrument('SUBBASS', 'triangle', 0, 30, 10, 6, 11, curve='exp')
a.voice('FINGER', 'bass', 12)
a.instrument('ARP', 'pulse25', 0, 10, 0, 4, 5, pan=0.3, echo=8, curve='exp')
a.voice('STRINGS', 'strings', 6, 0.15)
a.voice('CHOIR', 'choir', 6, -0.15)
a.voice('EPIANO', 'epiano', 9, -0.2, echo=8)
a.voice('HORN', 'brass', 6, -0.1, a=4, echo=6)
a.voice('STRLEAD', 'strings', 6, -0.1, a=1, r=12, echo=7)
a.voice('CELESTA', 'celesta', 10, 0.25, echo=10)
a.voice('ORCHHIT', 'orchhit', 7, 0.0)
# --- Effect voices ---
a.instrument('BLIP', 'pulse12', 0, 3, 0, 0, 15)
a.instrument('ZAP', 'pulse25', 0, 5, 0, 0, 14, curve='exp')
a.instrument('TICK', 'triangle', 0, 4, 0, 0, 15, curve='exp')
a.instrument('CLICK', 'noise-short', 0, 2, 0, 0, 15)
a.instrument('HISS', 'noise', 0, 10, 4, 4, 10, curve='exp')
a.instrument('SAWFX', 'saw', 0, 4, 10, 6, 12, curve='exp')
a.instrument('SQFX', 'pulse50', 0, 6, 8, 4, 8, curve='exp')
a.voice('CHIME', 'celesta', 12, 0.0, echo=6)
a.voice('MARIMBA', 'marimba', 15, 0.0)

# --- Composing helpers: a section is rows of 8 channels, written part by part ---
QUAL = {'m': (0, 3, 7), '': (0, 4, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'sus2': (0, 2, 7),
        'sus4': (0, 5, 7), '5': (0, 7), 'dim': (0, 3, 6), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), 'm9': (0, 3, 7, 10, 14)}
def chord(name):
    """'Em', 'Bb', 'F#m7', 'CM7', 'Dsus4': the root's pitch class and the chord's intervals."""
    root = ROOTS[name[0]]; q = name[1:]
    if q[:1] in '#b' and q: root += 1 if q[0] == '#' else -1; q = q[1:]
    return root % 12, QUAL[q]

class Sec:
    def __init__(s, chords, bar=16):
        s.chords, s.bar = chords, bar
        s.rows = [[None] * 8 for _ in range(bar * len(chords))]
    def put(s, r, ch, c): s.rows[r][ch] = c
    def line(s, ch, bars, inst, grid=2, v=None):
        """Note names a token each ('-' holds, '.' releases), one string per bar."""
        for b, text in enumerate(bars):
            if text is None: continue
            toks = text.split()
            assert len(toks) * grid == s.bar, (text, grid)
            for k, t in enumerate(toks):
                r = b * s.bar + k * grid
                if t == '-': continue
                if t == '.': s.put(r, ch, {'n': 'OFF'}); continue
                s.put(r, ch, cell(pitch(t), a.I[inst], v))
    def bass(s, ch, pattern, inst, octave=2, v=None, grid=2):
        """pattern: tokens per bar (one string for every bar, or a list): r root, 5 fifth, 8 octave, 3 third, b7, '-' '.'."""
        for b, (name) in enumerate(s.chords):
            root, ivs = chord(name)
            p = pattern[b] if isinstance(pattern, list) else pattern
            toks = p.split()
            g = s.bar // len(toks)
            for k, t in enumerate(toks):
                r = b * s.bar + k * g
                if t == '-': continue
                if t == '.': s.put(r, ch, {'n': 'OFF'}); continue
                semi = {'r': 0, '3': ivs[1], '5': 7, '8': 12, 'b7': 10, '4': 5, '2': 2}[t]
                s.put(r, ch, cell(12 * octave + root + semi, a.I[inst], v))
    def arp(s, ch, inst, seq, octave=4, grid=1, v=None, bars=None):
        """seq: indices into the chord's tones climbing over two octaves (0 root, 1 third, 2 fifth, 3 root up...)."""
        for b, name in enumerate(s.chords):
            if bars is not None and b not in bars: continue
            root, ivs = chord(name)
            tones = [12 * octave + root + iv for iv in ivs[:3]]
            tones += [t + 12 for t in tones] + [t + 24 for t in tones]
            for k in range(s.bar // grid):
                i = seq[k % len(seq)]
                if i is None: continue
                s.put(b * s.bar + k * grid, ch, cell(tones[i], a.I[inst], v))
    def pad(s, chs, inst, lo, hi, v=None, bars=None, prev=None):
        """Hold the chord on these channels, each voice moving to the nearest chord tone (a voice-led pad)."""
        n = len(chs)
        for b, name in enumerate(s.chords):
            if bars is not None and b not in bars:
                if prev: [s.put(b * s.bar, c, {'n': 'OFF'}) for c in chs]
                prev = None; continue
            root, ivs = chord(name)
            cand = [m for m in range(lo, hi + 1) if (m - root) % 12 in [iv % 12 for iv in ivs]]
            best = None
            for combo in itertools.combinations(cand, n):
                pcs = {m % 12 for m in combo}
                if len(pcs) < min(n, len(ivs)): continue
                cost = sum(abs(x - y) for x, y in zip(combo, prev)) if prev else abs(sum(combo) / n - (lo + hi) / 2)
                if best is None or cost < best[0]: best = (cost, combo)
            voices = best[1]
            for c, m, p in zip(chs, voices, prev or [None] * n):
                if m != p: s.put(b * s.bar, c, cell(m, a.I[inst], v))
            prev = list(voices)
        return prev
    def drums(s, ch, bars, vols=None):
        """One 16-char string a bar (or one for all): K kick, k soft kick, S snare, s ghost snare, C clap, h hat, o open
        hat, X cymbal, t T low and high tom, '.' nothing."""
        kit = {'K': ('KICK', 'C-4', None), 'k': ('KICK', 'C-4', 8), 'S': ('SNARE', 'C-4', None), 's': ('SNARE', 'C-4', 6),
               'C': ('CLAP', 'C-4', None), 'h': ('HAT', 'C-4', None), 'o': ('OHAT', 'C-4', None), 'X': ('CYMBAL', 'C-4', None),
               't': ('TOM', 'G-3', None), 'm': ('TOM', 'C-4', None), 'T': ('TOM', 'F-4', None)}
        for b in range(len(s.chords)):
            p = bars[b] if isinstance(bars, list) else bars
            if p is None: continue
            assert len(p) == s.bar, p
            for k, c in enumerate(p):
                if c == '.': continue
                inst, note, v = kit[c]
                s.put(b * s.bar + k, ch, cell(note, a.I[inst], v))
    def off(s, chs, bar=0):
        for c in chs: s.put(bar * s.bar, c, {'n': 'OFF'})

def song(key, speed, echo, sections, loop=0):
    S = a.song(key, speed, echo)
    for sec in sections: S.rows += sec.rows
    S.finish(loop)

# =============================================================================================================
# 0 TITLE: "Cold Boot", D minor, 112 bpm (speed 8), 20 bars = 5 patterns, about 43 s.
# A choir and string pad with a pulse arp first, then the horn's theme over a slow pulse of saw bass.
TA = ['Dm', 'Bb', 'Gm', 'A']
TB = ['Bb', 'C', 'Dm', 'A']
ARP16 = [0, 2, 3, 4, 3, 2, 0, 2, 0, 2, 3, 4, 5, 4, 3, 2]
DRUM_T_INTRO = 'k.......k.......'
DRUM_T = 'K.h.S.h.K.hKS.ho'

def title_bed(sec, drums, bassp, pad=True):
    sec.arp(1, 'ARP', ARP16, octave=4)
    sec.bass(2, bassp, 'SAWBASS', 2)
    if pad: sec.pad((3, 4), 'CHOIR', 55, 70)
    sec.drums(5, drums)

intro = Sec(TA); title_bed(intro, DRUM_T_INTRO, 'r - - r - - r -')
intro.drums(5, ['k.h...h.k.h...h.', 'k.h...h.k.h...h.', 'k.h...h.k.h...h.', 'k.h...h.k.h.s.s.'])
a1 = Sec(TA + TA); title_bed(a1, DRUM_T, 'r - r r - r r 8')
a1.line(0, ['D4 - - F4 - - A4 -', 'Bb4 - - - F4 - D4 -', 'G4 - - - D4 - G4 -', 'A4 - - - E4 - C#4 -',
            'D4 - - F4 - - A4 -', 'Bb4 - - C5 - - D5 -', 'C5 - - Bb4 - - G4 -', 'A4 - - - - - - .'], 'HORN', v=13)
b1 = Sec(TB); title_bed(b1, DRUM_T, 'r - r r - r r 8')
b1.line(0, ['D5 - - - C5 - Bb4 -', 'C5 - - - - - G4 -', 'A4 - - - F4 - D4 -', 'E4 - - - - - - .'], 'HORN', v=13)
brk = Sec(TA); title_bed(brk, ['K.h...h.K.h...h.'] * 3 + ['K.h...h.K.h.s.ss'], 'r - - r - - r -')
brk.line(0, ['A3 - - - - - - -', 'F4 - - - - - - -', 'D4 - - - - - - -', 'C#4 - - - - - - .'], 'EPIANO')
song(Key('D', MINOR), 8, (9, 6, 6, 7), [intro, a1, b1, brk])

# =============================================================================================================
# 1 BIOS: "Firmware Menu", A minor, 100 bpm (speed 9), 16 bars = 4 patterns, about 38 s.
# Electric piano broken chords like a terminal's scrolling text, a choir bed, a soft bass pulse and a quiet celesta line.
BC = ['Am9', 'FM7', 'CM7', 'Em7', 'Am9', 'FM7', 'Dm7', 'Em7']
EP_SEQ = [0, None, 2, None, 3, None, 1, None, 4, None, 2, None, 3, None, None, None]

def bios_bed(sec):
    sec.arp(1, 'EPIANO', EP_SEQ, octave=4, v=11)
    sec.bass(2, 'r - - - - - 5 - r - - - - - - -', 'FINGER', 2, v=10, grid=1)
    sec.pad((3, 4), 'CHOIR', 52, 67, v=10)
    sec.drums(5, 'k.....h...h.k.h.', vols=None)

bi = Sec(BC); bios_bed(bi)
bm = Sec(BC); bios_bed(bm)
bm.line(0, ['E4 - - - - - - -', 'A4 - - - G4 - - -', 'E4 - - - - - D4 -', 'B3 - - - - - - .',
            'C4 - - - E4 - - -', 'A4 - - - C5 - - -', 'A4 - - - F4 - - -', 'G4 - - - - - - .'], 'CELESTA')
song(Key('A', MINOR), 9, (12, 7, 7, 6), [bi, bm])

# =============================================================================================================
# 2 COMBAT: "Packet Storm", E minor, 150 bpm (speed 6), 32 bars = 8 patterns, about 51 s.
CA = ['Em', 'C', 'D', 'B']
CB = ['Am', 'C', 'Em', 'B']
CK = ['C', 'D', 'Em', 'Em']
DRV = 'K.h.S.hKK.h.S.h.'
DRV2 = 'K.h.S.hKK.hKS.ho'
FILL = 'K.h.S.hKS.ssS.SS'
BASS8 = 'r r 8 r r r 8 r'

def combat_bed(sec, drums, arp=True, pad=True, bassp=BASS8):
    sec.bass(2, bassp, 'SAWBASS', 2)
    if arp: sec.arp(1, 'ARP', [0, 2, 3, 2, 4, 2, 3, 2], octave=4, grid=2)
    if pad: sec.pad((3, 4), 'STRINGS', 52, 67)
    sec.drums(5, drums)

ci = Sec(CA); combat_bed(ci, ['K.h.K.h.K.h.K.h.'] * 3 + ['K.h.K.h.K.s.SsSS'])
ca = Sec(CA + CA); combat_bed(ca, [DRV, DRV, DRV, DRV2, DRV, DRV, DRV, FILL])
ca.line(0, ['E4 - E4 G4 - - B4 -', 'C5 - - - G4 - E4 -', 'F#4 - - - A4 - D5 -', 'D#5 - - - B4 - F#4 -',
            'E4 - E4 G4 - - B4 -', 'C5 - D5 - G4 - C5 -', 'D5 - - - A4 - F#4 -', 'B4 - - - - - - .'], 'HORN', v=12)
cb = Sec(CB + CB); combat_bed(cb, [DRV, DRV, DRV, DRV2, DRV, DRV, DRV, FILL], bassp='r 8 r 8 r 8 r 8')
cb.line(0, ['A4 - - - C5 - E5 -', 'E5 - D5 - C5 - G4 -', 'G4 - - - B4 - E5 -', 'D#5 - - - - - B4 -',
            'C5 - - - A4 - E4 -', 'G4 - - - C5 - E5 -', 'E5 - - - B4 - G4 -', 'F#4 - - - D#4 - - .'], 'HORN', v=12)
ck = Sec(CK); combat_bed(ck, ['K.h.K.h.K.h.K.h.', 'K.h.K.h.K.h.K.h.', 'K.h.S.h.K.h.S.h.', 'K.h.S.h.S.ssSSSS'], pad=False)
ck.pad((3, 4), 'CHOIR', 52, 67)
ca2 = Sec(CA + CA); combat_bed(ca2, ['X.h.S.hKK.h.S.h.', DRV, DRV, DRV2, DRV, DRV, DRV, 'K.h.S.hKS.ssSsSS'])
ca2.line(0, ['E4 - E4 G4 - - B4 -', 'C5 - - - G4 - E4 -', 'F#4 - - - A4 - D5 -', 'D#5 - - - B4 - F#4 -',
             'E4 - E4 G4 - - B4 -', 'C5 - D5 - G4 - C5 -', 'D5 - - - A4 - F#4 -', 'B4 - - - - - - .'], 'HORN', v=12)
song(Key('E', MINOR), 6, (5, 5, 5, 8), [ci, ca, cb, ck, ca2])

# =============================================================================================================
# 3 OVERDRIVE: "Root Access", F minor, 180 bpm (speed 5), 32 bars = 8 patterns, about 43 s.
# Sixteenth saw bass, two arps, a heavier kit with toms and claps, the string lead.
OA = ['Fm', 'Db', 'Eb', 'C']
OB = ['Bbm', 'Fm', 'Db', 'C']
HVY = 'K.hKS.hKK.hKS.hh'
HVY2 = 'K.hKC.hKK.hKC.ho'
TFILL = 'K.hKS.hKT.T.m.tt'
B16 = 'r r 8 r r r 8 r r r 8 r 5 r 8 r'

def over_bed(sec, drums, pad=True, bassp=B16):
    sec.bass(2, bassp, 'SAWBASS', 2)
    sec.arp(1, 'ARP', [0, 1, 2, 3, 4, 3, 2, 1], octave=4, grid=1)
    if pad: sec.pad((3, 4), 'STRINGS', 53, 68)
    sec.drums(5, drums)

oi = Sec(OA); over_bed(oi, ['X.hKS.hKK.hKS.hh', HVY, HVY, TFILL])
oa = Sec(OA + OA); over_bed(oa, [HVY, HVY, HVY, HVY2, HVY, HVY, HVY, TFILL])
LEAD_OA = ['F4 - - Ab4 - - C5 -', 'Db5 - - - Ab4 - F4 -', 'G4 - - Bb4 - - Eb5 -', 'E5 - - - C5 - G4 -',
           'F4 - - Ab4 - - C5 -', 'Db5 - Eb5 - Ab4 - Db5 -', 'Eb5 - - - Bb4 - G4 -', 'C5 - - - - - - .']
oa.line(0, LEAD_OA, 'STRLEAD')
ob = Sec(OB + OB); over_bed(ob, [HVY2, HVY, HVY2, HVY, HVY2, HVY, HVY2, TFILL])
ob.line(0, ['Bb4 - - - Db5 - F5 -', 'F5 - Eb5 - C5 - Ab4 -', 'Ab4 - - - F4 - Db4 -', 'E4 - - - G4 - C5 -',
            'Db5 - - - Bb4 - F4 -', 'C5 - - - Ab4 - F4 -', 'F4 - - - Ab4 - Db5 -', 'C5 - - - G4 - E4 .'], 'STRLEAD')
ok = Sec(OA); over_bed(ok, ['X...S...K...S...', 'K...S...K...S...', 'K.hKS.hKK.hKS.hh', 'K.hKS.hKT.T.m.tt'], pad=False, bassp='r - - - r - - - r - - - r - - -')
ok.pad((3, 4), 'CHOIR', 53, 68)
oa2 = Sec(OA + OA); over_bed(oa2, ['X.hKS.hKK.hKS.hh', HVY, HVY, HVY2, HVY, HVY, HVY, TFILL])
oa2.line(0, LEAD_OA, 'STRLEAD')
song(Key('F', MINOR), 5, (4, 5, 5, 8), [oi, oa, ob, ok, oa2])

# =============================================================================================================
# 4 CRASH: "Kernel Panic", one pattern at speed 5 (about 5.3 s), plays once. An orchestra hit and a cymbal, the saw bass
# sliding down like a dying drive, a pulse arp falling in semitones, then a last low thud.
cr = Sec(['Em'] * 4)
cr.put(0, 5, cell('C-4', a.I['CYMBAL']))
cr.put(0, 1, cell('E-4', a.I['ORCHHIT']))
for k, n in enumerate(['E-5', 'D#5', 'D-5', 'C#5', 'C-5', 'B-4', 'A#4', 'A-4', 'G#4', 'G-4', 'F#4', 'F-4']):
    cr.put(2 + k * 2, 3, {'n': n, 'i': a.I['ARP'], 'fx': '047'})
cr.put(0, 2, cell('E-3', a.I['SAWFX']))
for r in range(1, 40): cr.put(r, 2, {'fx': '204'})
cr.put(40, 2, {'n': 'OFF'})
cr.line(0, ['E4 - - - D#4 - - -', 'D4 - - - C#4 - - -', 'C4 - - - - - - .', None], 'HORN')
cr.put(26, 4, cell('A-2', a.I['SUBBASS']))
cr.put(40, 5, cell('E-2', a.I['TOM']))
cr.put(40, 4, cell('E-1', a.I['SUBBASS']))
cr.put(52, 4, {'n': 'OFF'})
song(Key('E', MINOR), 5, (6, 6, 6, 6), [cr], loop=None)

# =============================================================================================================
# Effects: the order is the SFX table in code.js.
def fxrows(speed, cells):
    """cells: (note or None or 'OFF', instrument or None, fx or None[, volume 0-15]) a row."""
    rows = []
    for n, i, f, *v in cells:
        c = {}
        if n: c['n'] = n
        if i and n != 'OFF': c['i'] = a.I[i]
        if v and n != 'OFF': c['v'] = v[0]
        if f: c['fx'] = f
        rows.append(c or None)
    return a.effect_rows(speed, rows)

a.effect(1, ['A-5', None, 'OFF'], 'BLIP')                                                    # 0 move
a.effect(2, ['E-5', 'B-5', None, 'OFF'], 'CHIME')                                      # 1 select
a.effect(2, ['B-5', 'E-5', None, 'OFF'], 'CHIME')                                      # 2 pause
a.effect(2, ['C-3', None, 'C-3', None, 'OFF'], 'SQFX')                                             # 3 back / not allowed buzz
a.effect(2, ['E-5', 'B-5', 'E-6', None, 'OFF'], 'MARIMBA')                             # 4 buy
a.effect(2, ['B-5', 'E-5', None, 'OFF'], 'MARIMBA')                                    # 5 sell
a.effect(1, ['C-6', 'G-5', 'E-6', 'A-5', 'D-6', None, 'OFF'], 'BLIP')                  # 6 reroll
fxrows(2, [('C-4', 'CHIME', None, 10), ('G-4', 'CHIME', None), (None, None, None), ('OFF', None, None)])   # 7 place
a.effect(2, ['E-5', 'G-5', 'B-5', 'E-6', 'G-6', 'B-6', None, 'OFF'], 'CHIME')          # 8 merge
fxrows(1, [('C-7', 'ZAP', '2C0'), (None, None, '2C0'), (None, None, '2C0'), ('OFF', None, None)])     # 9 zap
fxrows(1, [('E-5', 'SQFX', '280', 9), (None, None, '280'), (None, None, '280'), ('OFF', None, None)])            # 10 tshot
fxrows(1, [('C-6', 'CLICK', None), ('G-5', 'CLICK', None, 8), ('OFF', None, None)])                                                   # 11 hit
fxrows(1, [('C-5', 'HISS', '240'), (None, None, '240'), ('G-3', 'CLICK', None), (None, None, None), ('OFF', None, None)])   # 12 kill
fxrows(1, [('E-6', 'CHIME', None, 9), (None, None, None), ('B-6', 'CHIME', None, 9), (None, None, None), ('OFF', None, None)])                                # 13 pickdata
fxrows(1, [('A-5', 'SQFX', '1C0'), (None, None, '1C0'), (None, None, '1C0'), ('OFF', None, None)])   # 14 pickcycle
fxrows(2, [('C-5', 'SAWFX', '230'), (None, None, '230'), (None, None, '230'), (None, None, '230'), (None, None, '230'), ('OFF', None, None)])   # 15 mutate
fxrows(2, [('E-3', 'SAWFX', '2A0'), (None, None, '2A0'), ('E-3', 'SAWFX', '2A0'), (None, None, '2A0'), ('OFF', None, None)])   # 16 corehit
fxrows(3, [('E-5', 'SQFX', '220'), (None, None, '220'), (None, None, '220'), (None, None, '220'), (None, None, '220'), ('OFF', None, None)])   # 17 offline
fxrows(3, [('E-4', 'SQFX', '120'), (None, None, '120'), (None, None, '120'), (None, None, '120'), ('E-6', 'SQFX', None, 9), (None, None, None), ('OFF', None, None)])   # 18 online
fxrows(4, [('A-4', 'SQFX', None), ('E-5', 'SQFX', None), ('A-4', 'SQFX', None), ('E-5', 'SQFX', None), ('OFF', None, None)])   # 19 wavestart
a.effect(3, ['E-5', 'G-5', 'B-5', 'E-6', None, None, 'OFF'], 'CHIME')                  # 20 waveclear
fxrows(1, [('C-4', 'HISS', '160'), (None, None, '160'), (None, None, '160'), (None, None, '160'), ('OFF', None, None)])   # 21 dash
fxrows(5, [('E-4', 'SAWFX', '208'), ('D#4', 'SAWFX', '208'), ('D-4', 'SAWFX', '208'), ('C#4', 'SAWFX', '210'), (None, None, '210'), ('OFF', None, None)])   # 22 over
a.effect(4, ['E-5', 'G-5', 'B-5', 'E-6', None, 'B-5', 'E-6', 'G-6', None, None, 'OFF'], 'CHIME')   # 23 record
fxrows(2, [('B-5', 'CHIME', '0C7'), (None, None, '0C7'), ('E-6', 'CHIME', '0C7'), (None, None, '0C7'), (None, None, None), ('OFF', None, None)])   # 24 nvram
fxrows(1, [('C-6', 'HISS', '230'), (None, None, '230'), ('C-4', 'HISS', '230'), (None, None, '230'), (None, None, '230'), (None, None, '230'), ('OFF', None, None)])   # 25 rail
fxrows(1, [('E-5', 'SQFX', '037'), ('OFF', None, None), ('A-5', 'SQFX', '037'), (None, None, None), ('OFF', None, None)])   # 26 fork

a.write(sys.argv[1], songs=5)
