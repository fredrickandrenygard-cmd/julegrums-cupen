#!/usr/bin/env python3
"""Lager komp-sporene til Juleslaget 2026 med ekte instrumentsamples.

Trommer, gitar og bass spilles fra FluidR3 GM-lydbanken (MIT-lisens, Frank Wen),
hver stemme rendres for seg med FluidSynth, og så mikses alt i numpy:
gitaren går gjennom fuzz, støyport og høyttalersimulering og dobbeltspores
venstre/høyre, bassen får litt drive og trommene buss-kompresjon.

Krever: fluidsynth, fluid-soundfont-gm, ffmpeg, python: mido numpy scipy
Bruk:   python3 lag_komp.py      (skriver oslo.mp3, punk.mp3, hardcore.mp3)
"""
import os, random, subprocess, tempfile
import numpy as np, mido
from scipy.signal import lfilter
from scipy.ndimage import maximum_filter1d

SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
TPB = 480                         # ticks per beat
E8 = TPB // 2                     # åttendedel

# GM-trommer
KICK, SNARE, SIDE, HH, PHH, OHH, CRASH, CRASH2, RIDE, TAMB = 36, 38, 37, 42, 44, 46, 49, 57, 51, 54
TOMS = [50, 48, 47, 45, 43, 41]   # høy -> lav

# ---------------------------------------------------------------- arrangement
_ = None      # la forrige slag klinge
X = 0         # demp (stopp)

def eighths(r): return [r] * 8

class Song:
    def __init__(s, bpm, kit):
        s.bpm, s.kit = bpm, kit
        s.gtr = []     # (step, root, len_steps, mute, vel)
        s.bass = []    # (step, note, len_steps, vel)
        s.drm = []     # (tick, note, vel)
        s.step = 0     # i åttendedeler
        s.lead_only = set()

    def hum(s, ms):   # menneskelig slingring i ticks
        return int(random.gauss(0, ms) / 1000 * s.bpm / 60 * TPB)

    def countin(s):
        for b in range(4): s.drm.append((s.step * E8 + b * TPB, SIDE, 100 if b == 0 else 85))
        s.step += 8

    def section(s, bars, drums='rock', mute=False, bass='8', fill=True, crash=4,
                gtr_only=False, build_last=False, vel=100):
        for bi, bar in enumerate(bars):
            last = bi == len(bars) - 1
            # gitar: et slag varer til neste slag eller demping
            for k, h in enumerate(bar):
                if h is None or h == X: continue
                n = 1
                while k + n < 8 and bar[k + n] is None: n += 1
                if k + n >= 8 and not mute and bi + 1 < len(bars) and bars[bi + 1][0] is None:
                    n += 8
                acc = k in (0, 4)
                s.gtr.append((s.step + k, h, n, mute, vel + (8 if acc else -4)))
            # bass: åttendedeler på gjeldende grunntone
            cur = None
            for k in range(8):
                if bar[k] not in (None, X): cur = bar[k]
                elif bar[k] == X: cur = None
                if cur is None and k == 0:
                    # finn grunntonen som klinger fra forrige takt
                    for st, r, n, m, v in reversed(s.gtr):
                        if st < s.step and st + n > s.step: cur = r; break
                if cur is None or gtr_only: continue
                if bass == '8' or (bass == 'hits' and bar[k] not in (None, X)):
                    s.bass.append((s.step + k, cur - 12, 0.9 if bass == '8' else 2, 96 if k % 2 == 0 else 84))
            if not gtr_only:
                pat = 'build' if (build_last and last) else drums
                s.drum_bar(pat, bi, crash, fill and last and not build_last)
            s.step += 8

    def drum_bar(s, pat, bi, crash, fill):
        t0 = s.step * E8
        hit = lambda st, note, v: s.drm.append((t0 + int(st * E8) + s.hum(5), note, max(1, min(127, v + random.randint(-6, 6)))))
        if crash and bi % crash == 0: hit(0, CRASH if (bi // crash) % 2 == 0 else CRASH2, 112)
        upto = 4 if fill else 8
        for k in range(upto):
            if pat == 'rock':
                if k in (0, 4, 5): hit(k, KICK, 110 if k != 5 else 92)
                if k in (2, 6): hit(k, SNARE, 118)
                hit(k, HH, 92 if k % 2 == 0 else 70)
            elif pat == 'rockopen':
                if k in (0, 3, 4): hit(k, KICK, 112)
                if k in (2, 6): hit(k, SNARE, 122)
                if k % 2 == 0: hit(k, OHH, 88)
                else: hit(k, RIDE, 70)
            elif pat == 'punk':
                if k in (0, 4) or (k == 3 and bi % 2): hit(k, KICK, 112)
                if k in (2, 6): hit(k, SNARE, 120)
                hit(k, HH, 98 if k % 2 == 0 else 78)
            elif pat == 'punkopen':
                if k in (0, 3, 4, 7): hit(k, KICK, 112)
                if k in (2, 6): hit(k, SNARE, 124)
                hit(k, OHH if k % 2 == 0 else RIDE, 90 if k % 2 == 0 else 74)
            elif pat == 'polka':
                if k % 2 == 0: hit(k, KICK, 114)
                else: hit(k, SNARE, 112)
                hit(k, RIDE if k % 2 == 0 else HH, 86)
            elif pat == 'polkaopen':
                if k % 2 == 0: hit(k, KICK, 116)
                else: hit(k, SNARE, 116)
                if k % 2 == 0: hit(k, CRASH2 if k == 4 else RIDE, 92 if k != 4 else 100)
            elif pat == 'stop':
                if k == 0: hit(k, KICK, 120)
                if k in (2, 4, 6): hit(k, PHH, 70)
            elif pat == 'half':
                if k in (0, 3): hit(k, KICK, 116)
                if k == 4: hit(k, SNARE, 124)
                if k % 2 == 0: hit(k, OHH, 84)
            elif pat == 'build':
                hit(k, SNARE, 60 + k * 8); hit(k + .5, SNARE, 56 + k * 8)
                if k % 2 == 0: hit(k, KICK, 110)
        if fill:   # 16-deler over trommene, siste halvtakt
            seq = [SNARE, SNARE, TOMS[0], TOMS[0], TOMS[2], TOMS[2], TOMS[5], TOMS[5]]
            for j, n in enumerate(seq):
                hit(4 + j / 2, n, 96 + j * 3)
            hit(4, KICK, 108); hit(6, KICK, 108)

    def ending(s, root):
        s.gtr.append((s.step, root, 16, False, 118))
        s.bass.append((s.step, root - 12, 14, 110))
        t0 = s.step * E8
        for n, v in ((KICK, 124), (CRASH, 124), (CRASH2, 118)): s.drm.append((t0, n, v))
        s.step += 20

# ---------------------------------------------------------------- MIDI
def write_mid(path, bpm, events, prog_by_ch):
    """events: (tick, ch, note, vel, dur_ticks)"""
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))
    for ch, p in prog_by_ch.items(): tr.append(mido.Message('program_change', channel=ch, program=p, time=0))
    msgs = []
    for t, ch, n, v, d in events:
        t = max(0, t)
        msgs.append((t, 1, mido.Message('note_on', channel=ch, note=n, velocity=v)))
        msgs.append((t + max(1, d), 0, mido.Message('note_off', channel=ch, note=n, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    now = 0
    for t, _, m in msgs:
        m.time = t - now; now = t; tr.append(m)
    mid.save(path)

def render(mid, wav, reverb=False):
    subprocess.run(['fluidsynth', '-ni', '-q', '-F', wav, '-r', str(SR), '-g', '0.6',
                    '-o', f'synth.reverb.active={1 if reverb else 0}', '-o', 'synth.chorus.active=0',
                    SF2, mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import wave
    with wave.open(wav) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x.reshape(-1, 2)

def guitar_events(song, seed, chan_open=0, chan_mute=1):
    random.seed(seed); ev = []
    for st, root, n, mute, vel in song.gtr:
        t = st * E8 + song.hum(7)
        dur = int((n - (0.12 if mute else 0.04)) * E8) if n < 8 else int(n * E8)
        if mute: dur = min(dur, int(0.85 * E8))
        for i, iv in enumerate((0, 7, 12)):           # powerchord, nedslag
            ev.append((t + int(i * 0.006 * song.bpm / 60 * TPB), chan_mute if mute else chan_open,
                       root + iv, max(1, min(127, vel - i * 6 + random.randint(-5, 5))), dur))
    return ev

# ---------------------------------------------------------------- DSP
def biquad(x, kind, f, q=0.707, gain_db=0.0):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    if kind == 'lp':   b = [(1 - c) / 2, 1 - c, (1 - c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'hp': b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    else:              b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)

def smooth(x, ms):
    k = np.exp(-1 / (SR * ms / 1000)); return lfilter([1 - k], [1, -k], x)

def fuzz(dry):
    x = dry.mean(axis=1)
    x = biquad(x, 'hp', 140); x = biquad(x, 'peak', 900, 0.8, 4)
    x = x / (np.abs(x).max() + 1e-9)
    env = smooth(np.abs(x), 6); th = 0.02             # støyport (relativ)
    gate = smooth(np.clip((env - th) / th, 0, 1), 6)
    y = np.tanh(14 * x + 0.15) - np.tanh(0.15)          # asymmetrisk fuzz
    y = np.tanh(2.0 * biquad(y, 'lp', 7000))            # andre trinn
    y = 0.85 * y + 0.15 * np.tanh(4 * x) / np.tanh(4)   # litt anslag fra plekteret
    y *= gate
    # 4x12-ish høyttaler: smalbåndet, litt mid-scoop og presence
    for f in (90, 95): y = biquad(y, 'hp', f)
    for f in (5200, 5600, 6000): y = biquad(y, 'lp', f, 0.6)
    y = biquad(y, 'peak', 110, 1.0, 2); y = biquad(y, 'peak', 280, 1.0, -4); y = biquad(y, 'peak', 1500, 0.9, 4); y = biquad(y, 'peak', 3000, 1.2, 2)
    # tidlige refleksjoner (lite rom)
    out = y.copy()
    for ms, g in ((9, .22), (17, .14), (29, .08)):
        d = int(SR * ms / 1000); out[d:] += g * y[:-d]
    return out

def comp(x, th_db, ratio, att=5, rel=80, makeup=0.0):
    lvl = np.sqrt(smooth((x ** 2).mean(axis=1) if x.ndim == 2 else x ** 2, 10)) + 1e-9
    db = 20 * np.log10(lvl); over = np.maximum(db - th_db, 0)
    gr = over * (1 - 1 / ratio)
    gr = np.maximum(smooth(gr, att), smooth(gr, rel))
    g = 10 ** ((makeup - gr) / 20)
    return x * (g[:, None] if x.ndim == 2 else g)

def rms_db(x):
    a = np.abs(x).mean(axis=1) if x.ndim == 2 else np.abs(x)
    active = x[a > 1e-3] if True else x
    return 10 * np.log10((active ** 2).mean() + 1e-12)

def to_level(x, db): return x * 10 ** ((db - rms_db(x)) / 20)

def limiter(x, ceil=0.89):
    pk = maximum_filter1d(np.abs(x).max(axis=1), size=int(SR * .006))
    g = np.minimum(1, ceil / (pk + 1e-9))
    g = -maximum_filter1d(-g, size=int(SR * .006))
    g = np.minimum(g, smooth(g, 40))
    return np.clip(x * g[:, None], -ceil, ceil)

def pan(m, p):   # p -1..1, konstant effekt
    a = (p + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], axis=1)

def pad(*xs):
    n = max(len(x) for x in xs); return [np.pad(x, ((0, n - len(x)), (0, 0))) for x in xs]

# ---------------------------------------------------------------- mix
def build(song, name):
    with tempfile.TemporaryDirectory() as td:
        p = lambda f: os.path.join(td, f)
        gL = guitar_events(song, 11); gR = guitar_events(song, 23)
        write_mid(p('gl.mid'), song.bpm, gL, {0: 27, 1: 28})
        write_mid(p('gr.mid'), song.bpm, gR, {0: 27, 1: 28})
        random.seed(5)
        write_mid(p('b.mid'), song.bpm, [(st * E8 + song.hum(4), 2, n, v, int(d * E8)) for st, n, d, v in song.bass], {2: 34})
        write_mid(p('d.mid'), song.bpm, [(t, 9, n, v, E8) for t, n, v in song.drm], {9: song.kit})
        GL, GR, B, D = (render(p(f + '.mid'), p(f + '.wav'), reverb=(f == 'd')) for f in ('gl', 'gr', 'b', 'd'))
    gl = pan(fuzz(GL), -.85); gr = pan(fuzz(GR), .85)
    b = B.mean(axis=1); b = np.tanh(2.5 * b / (np.abs(b).max() + 1e-9)); b = biquad(b, 'lp', 2200); b = biquad(b, 'hp', 40)
    b = comp(pan(b, 0), -22, 4)
    d = biquad(D, 'hp', 35); d = comp(d, -20, 3, 3, 120)
    d = 0.8 * d + 0.2 * np.tanh(3 * d)                  # litt parallell knas
    gl, gr, b, d = to_level(gl, -20), to_level(gr, -20), to_level(b, -22.5), to_level(d, -16.5)
    gl, gr, b, d = pad(gl, gr, b, d)
    mix = gl + gr + b + d
    mix = comp(mix, -16, 2.5, 10, 150)
    mix = to_level(mix, -13)
    mix = limiter(mix)
    # stillhet bak + kort fade
    n = len(mix); f = int(SR * 1.5); mix[n - f:] *= np.linspace(1, 0, f)[:, None]
    wav = os.path.join(HERE, name + '.wav')
    import wave
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    mp3 = os.path.join(HERE, name + '.mp3')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-codec:a', 'libmp3lame', '-b:a', '128k', mp3], check=True)
    os.remove(wav)
    print(name, '%.1f s' % (n / SR), os.path.getsize(mp3) // 1024, 'KB')

# ---------------------------------------------------------------- låtene
def oslo():
    """Garasjerock i E, 152 BPM. Riff E-G-A / E-D-A, refreng A-E-D-E."""
    S = Song(152, 8)                     # Room-trommesett
    R1 = [40, _, X, 40, 43, _, 45, X]; R2 = [40, _, X, 40, 38, _, 45, 43]
    Q1 = [45, _, _, 45, _, _, 45, _]; Q2 = [40, _, _, 40, _, _, 40, _]
    Q3 = [38, _, _, 38, _, 45, _, _]; Q4 = [40, _, _, 40, _, _, 40, 40]
    verse = [R1, R2, R1, R2, R1, R2, [45, _, _, _, 47, _, _, _], eighths(47)]
    chorus = [Q1, Q2, Q3, Q4, Q1, Q2, Q3, [47, _, _, _, 47, 47, 47, 47]]
    S.countin()
    S.section([R1, R2], gtr_only=True)
    S.section([R1, R2, R1, R2], 'rock')
    S.section(verse, 'rock', build_last=True)
    S.section(chorus, 'rockopen', crash=2)
    S.section(verse, 'rock', build_last=True)
    S.section(chorus, 'rockopen', crash=2)
    S.section([[49, _, _, _, _, _, _, _], [45, _, _, _, _, _, _, _], [40, _, _, _, _, _, _, _], [47, _, _, _, _, _, _, _]], 'stop', bass='hits', crash=1, fill=False)
    S.section([R1, R2, R1, eighths(47)], 'rock', build_last=True)
    S.section(chorus + chorus, 'rockopen', crash=2)
    S.section([R1, R2, R1, R2], 'rock')
    S.ending(40)
    return S

def punk():
    """Punkrock i E, 176 BPM. Vers E-B-C#-A dempet, refreng A-B-E-E-A-B-C#-B åpent."""
    S = Song(176, 16)                    # Power-trommesett
    V = [eighths(r) for r in (40, 40, 47, 47, 49, 49, 45, 45)]
    C = [eighths(r) for r in (45, 47, 40, 40, 45, 47, 49, 47)]
    S.countin()
    S.section([eighths(40), eighths(40)], mute=True, gtr_only=True)
    S.section([eighths(r) for r in (40, 47, 49, 45)], 'punkopen', crash=2)
    S.section(V, 'punk', mute=True)
    S.section(C, 'punkopen', crash=2)
    S.section(V, 'punk', mute=True)
    S.section(C, 'punkopen', crash=2)
    S.section([[45, _, _, _, _, _, _, _], [45, _, _, _, _, _, _, _], [47, _, _, _, _, _, _, _], [47, _, _, _, _, _, _, _]], 'stop', bass='hits', crash=1, fill=False)
    S.section([eighths(47)] * 4, 'punk', mute=True, build_last=True)
    S.section(C + C, 'punkopen', crash=2)
    S.ending(40)
    return S

def hardcore():
    """Hardcore i E, 212 BPM. Polka-beat, E-G-A-B, breakdown i halv tid."""
    S = Song(212, 16)
    V = [eighths(r) for r in (40, 43, 45, 47) * 2]
    C = [eighths(r) for r in (40, 40, 43, 43, 45, 45, 47, 47)]
    S.countin()
    S.section([eighths(40), eighths(40)], mute=True, gtr_only=True)
    S.section(V, 'polka', mute=True)
    S.section(C, 'polkaopen', crash=2)
    S.section(V, 'polka', mute=True)
    S.section(C, 'polkaopen', crash=2)
    S.section([[40, 40, _, 40, _, _, 40, _]] * 4, 'half', mute=True, bass='hits', crash=4)
    S.section(C + C, 'polkaopen', crash=2)
    S.ending(40)
    return S

if __name__ == '__main__':
    for name, f in (('oslo', oslo), ('punk', punk), ('hardcore', hardcore)):
        random.seed(1); build(f(), name)
