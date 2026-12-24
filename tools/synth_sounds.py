"""Synthesises every creature sound (mono ogg, 44.1 kHz) + assets/reevil/sounds.json. Run: python3 tools/synth_sounds.py [--check]   (needs numpy + ffmpeg)
Voices are physical-ish: glottal pulses with jitter and period doubling + breath -> a vocal tract whose resonances move while the mouth opens -> throat rattle, saturation, a little room.
--check writes nothing and only verifies levels of the files on disk."""
import json, os, subprocess, sys, zlib
from multiprocessing import Pool
import numpy as np
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/resources/assets/reevil/')
rng = np.random.default_rng(1)   # reseeded per sound, so one voice can be changed without touching the others

# ---------------------------------------------------------------- building blocks
def curve(n, pts):
    """smooth curve through values spread evenly over the sound"""
    x = np.linspace(0, len(pts) - 1, n); i = np.minimum(x.astype(int), len(pts) - 2); u = x - i; u = u * u * (3 - 2 * u); p = np.asarray(pts, float); return p[i] * (1 - u) + p[i + 1] * u
def wander(n, rate):
    """slow random value, about -1..1"""
    k = max(2, int(n / SR * rate) + 2); return curve(n, rng.uniform(-1, 1, k))
def spectral(x, H, size=1024):
    """time-varying filter: H(freqs, position 0..1) -> gain"""
    hop = size // 4; w = np.hanning(size + 1)[:-1]; y = np.zeros(len(x) + 2 * size); px = np.pad(x, (size, size)); fr = np.fft.rfftfreq(size, 1 / SR)
    for s in range(0, len(px) - size, hop): y[s:s + size] += np.fft.irfft(np.fft.rfft(px[s:s + size] * w) * H(fr, min(1, max(0, (s - size / 2) / len(x))))) * w
    return y[size:size + len(x)] / 1.5
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(X / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4), len(x))
def noise(n): return rng.standard_normal(n)
def rms(x): return float(np.sqrt(np.mean(x * x)) + 1e-9)
def room(x, wet=0.10, tail=0.35):
    n = int(SR * tail); ir = band(noise(n), 200, 3800) * np.exp(-np.linspace(0, 6.5, n)); ir /= np.sqrt(np.sum(ir ** 2)); m = len(x) + n; k = 1 << m.bit_length()
    return np.pad(x, (0, n)) + wet * np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:m]
def finish(x, level=0.17):
    """same loudness everywhere, soft limit, no clicks"""
    x = band(x, 28, 17000); e = np.abs(x) > 0.02 * np.max(np.abs(x)); x = x / rms(x[e]) * level; x = np.tanh(x * 1.25) / 1.25; x *= min(1, 0.92 / np.max(np.abs(x))); f = int(SR * 0.004); x[:f] *= np.linspace(0, 1, f); g = int(SR * 0.05); x[-g:] *= np.linspace(1, 0, g); return x

def glottis(f, sub, jitter):
    n = len(f); f = f * (1 + jitter * (0.6 * wander(n, 70) + 0.4 * wander(n, 17))); ph = np.cumsum(f) / SR + rng.random(); p = ph % 1; cyc = ph.astype(int)
    g = np.where(p < 0.42, np.sin(np.pi * p / 0.84) ** 2, np.where(p < 0.60, np.cos(np.pi * (p - 0.42) / 0.36), 0)); amp = 1 - sub * (cyc % 2) - 0.35 * sub * (cyc % 3 == 0); amp *= 1 + 0.25 * jitter * 8 * rng.uniform(-1, 1, cyc.max() + 2)[cyc]
    d = np.diff(g * amp, prepend=0); return d / rms(d), g
def bubbles(n, rate, lo, hi, env):
    y = np.zeros(n + SR); t = 0.0
    while True:
        t += rng.exponential(1 / rate); i = int(t * SR)
        if i >= n: return y[:n]
        m = int(SR * rng.uniform(0.012, 0.05)); u = np.arange(m) / SR; f = np.exp(rng.uniform(np.log(lo), np.log(hi))); y[i:i + m] += np.sin(2 * np.pi * (f * u + f * rng.uniform(2, 14) * u * u)) * np.exp(-u * 5 * SR / m) * np.minimum(1, u * 900) * env[i] * rng.uniform(0.3, 1)
def grains(n, times, lo, hi, dec, env):
    y = np.zeros(n + SR)
    for t in times:
        i = int(t * SR); m = int(SR * dec * 5)
        if 0 <= i < n: y[i:i + m] += band(noise(m), lo, hi) * np.exp(-np.arange(m) / SR / dec) * env[i] * rng.uniform(0.5, 1)
    return y[:n]

def voice(d, pitch, amp, mouth, tract=1.0, breath=0.35, sub=0.3, jitter=0.03, rattle=0.3, wet=0.0, drive=1.5, bright=1.0):
    """pitch Hz, amp, mouth opening 0..1: control points over the sound; tract > 1 = bigger throat"""
    n = int(SR * d); f = curve(n, pitch) * (1 + 0.03 * wander(n, 6)); a = np.maximum(0, curve(n, amp)); src, g = glottis(f, sub, jitter); air = noise(n) * (0.35 + 0.65 * g); s = src * (1 - breath) + air * breath * 0.9
    r = np.cumsum(rng.uniform(22, 44) * (1 + 0.5 * wander(n, 5))) / SR % 1; s *= 1 - rattle * (0.5 + 0.5 * np.cos(2 * np.pi * r)) ** 2
    mo = np.clip(curve(64, mouth), 0, 1); dr = rng.uniform(-0.06, 0.06, (4, 64)); dr = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 6, 'edge'), np.ones(13) / 13, 'valid'), 1, dr)
    def H(fr, u):
        i = int(u * 63); o = mo[i]; F = [260 + 560 * o, 820 + 620 * o, 2250 + 350 * o, 3400 + 300 * o]; h = 0.015 * bright
        for k, (c, bw, gn) in enumerate(zip(F, (110, 150, 260, 380), (1, 0.75, 0.42 * bright, 0.26 * bright))): c = c * (1 + dr[k, i]) / tract; h = h + gn / np.sqrt(1 + ((fr - c) / (bw * (0.7 + 0.5 * tract))) ** 2)
        return h * (0.35 + 0.65 * o)
    y = spectral(s, H) * a; y = np.tanh(drive * y / (np.max(np.abs(y)) + 1e-9) * 1.6)
    if wet: b = bubbles(n, 26 + 60 * wet, 180 / tract, 1100 / tract, a); y = y / rms(y) + b / rms(b) * wet; y /= np.max(np.abs(y))
    return y * np.minimum(1, a * 3)
def mix(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def modal(d, f0, partials, dec):
    t = np.arange(int(SR * d)) / SR; return sum(np.sin(2 * np.pi * f0 * p * t + rng.random() * 6) * np.exp(-t / dec * (1 + 0.35 * i)) / (1 + 0.35 * i) for i, p in enumerate(partials))
def at(t, x): return np.pad(x, (int(t * SR), 0))

# ---------------------------------------------------------------- one performance per kind: (length, pitch, loudness, mouth), v = variant
def acts(kind, v, p, slow=1.0):
    r = lambda s: 1 + rng.uniform(-s, s)
    if kind == 'ambient': return ((1.5 + 0.35 * v) * slow, [p * k * r(.06) for k in ([.9, 1.08, 1.0, .78], [1.0, .85, 1.12, .95, .75], [.8, .9, 1.2, .85], [1.1, .95, .8, .72])[v % 4]], [0, .7, 1, .55, 0] if v % 2 == 0 else [0, .9, .35, 1, .6, 0], ([.1, .5, .35, .1], [.05, .3, .1, .6, .1], [.2, .25, .7, .2], [.3, .15, .4, .05])[v % 4])
    if kind == 'hurt': return ((.42 + .1 * v) * slow ** .5, [p * 1.35 * r(.08), p * 1.75 * r(.08), p * 1.15], [.2, 1, .75, .25, 0], [.4, 1, .6, .2])
    if kind == 'death': return ((1.9 + .3 * v) * slow, [p * 1.5 * r(.05), p * 1.7, p * 1.15, p * .85, p * .55], [.1, 1, .85, .6, .4, .18, 0], [.5, 1, .8, .45, .3, .1])
    return ((.65 + .12 * v) * slow ** .5, [p * .95, p * (1.35 + .15 * v) * r(.05), p * 1.5, p * 1.05], [.05, .75, 1, .6, 0], [.2, .75, 1, .5])
def chitter(kind, v, lo=2300, hi=7500):
    d = {'ambient': 1.1 + .25 * v, 'hurt': .4, 'death': 1.5, 'attack': .65}[kind]; n = int(SR * d); a = np.maximum(0, curve(n, {'ambient': [0, 1, .3, .9, .2, .8, 0], 'hurt': [.4, 1, .6, 0], 'death': [.6, 1, .8, .9, .4, .5, .2, 0], 'attack': [.2, .8, 1, .7, 0]}[kind]))
    rate = curve(n, {'ambient': [26, 44, 22, 38], 'hurt': [70, 52], 'death': [60, 40, 18, 7], 'attack': [30, 85, 60]}[kind]); ph = np.cumsum(rate) / SR; ticks = np.nonzero(np.diff(ph.astype(int)))[0] / SR
    y = grains(n, ticks + rng.normal(0, .0015, len(ticks)), lo, hi, .0035, a); y = y / rms(y) + .5 * grains(n, ticks[::2], 700, 1800, .006, a) / .05; b = np.cumsum(curve(n, [150, 190, 165]) * (1 + .05 * wander(n, 20))) / SR % 1
    return y / rms(y) + .55 * band(b - .5, 300, 4500) * a * (0.6 + 0.4 * wander(n, 9)) / .15
def hissing(kind, v):
    d, _, a, m = acts(kind, v, 100, .9); n = int(SR * d); e = np.maximum(0, curve(n, a)); mo = curve(64, m)
    def H(fr, u): o = mo[int(u * 63)]; return sum(g / (1 + ((fr - c) / w) ** 2) for c, w, g in ((1500 + 900 * o, 420, .55), (3300 + 1500 * o, 700, 1), (6400 + 1200 * o, 1300, .8)))
    fl = 1 - .45 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(17 + 6 * wander(n, 4)) / SR)); return spectral(noise(n), H, 512) * e * fl

def make(arch, kind, v):
    A = acts
    if arch == 'groan': return room(voice(*A(kind, v, 92 + 9 * v, 1.15), tract=1.08, breath=.38, sub=.45, jitter=.05, rattle=.45, wet=.16, drive=1.6))
    if arch == 'growl': x = voice(*A(kind, v, 78 + 8 * v, .85), tract=1.12, breath=.42, sub=.7, jitter=.07, rattle=.75, drive=2.6); return room(x if kind != 'hurt' else voice(*A(kind, v, 330 + 60 * v, .85), tract=.92, breath=.3, sub=.35, jitter=.05, rattle=.3, drive=2))
    if arch == 'roar': x = voice(*A(kind, v, 62 + 6 * v, 1.25), tract=1.5, breath=.40, sub=.6, jitter=.05, rattle=.55, drive=3.2); y = voice(*A(kind, v, 118 + 9 * v, 1.25), tract=1.25, breath=.5, sub=.3, jitter=.08, rattle=.4, drive=3); return room(mix(x, .55 * y), .16, .6)
    if arch == 'hiss': h = hissing(kind, v); g = voice(*A(kind, v, 58, .9), tract=1.1, breath=.3, sub=.7, jitter=.08, rattle=.8, wet=.35); return room(mix(h / rms(h) * .9, g / rms(g) * .45))
    if arch == 'screech': p = {'ambient': 560, 'hurt': 760, 'death': 640, 'attack': 690}[kind]; d, f, a, m = A(kind, v, p + 40 * v, .55); a = [0, 1, .8, 0, 1, .7, 0] if kind == 'ambient' else a; return room(voice(d, f, a, [max(.5, q) for q in m], tract=.62, breath=.42, sub=.5, jitter=.10, rattle=.45, drive=3, bright=1.8))
    if arch == 'squelch':
        x = voice(*A(kind, v, 47 + 5 * v), tract=1.55, breath=.45, sub=.6, jitter=.09, rattle=.7, wet=1.1); n = len(x); e = np.maximum(0, curve(n, [.2, 1, .5, .9, .3, 0])); s = band(noise(n), 180, 2600) * np.clip(wander(n, 16), 0, 1) ** 2 * e; return room(mix(x / rms(x), .55 * s / rms(s)))
    if arch == 'insect': return room(chitter(kind, v), .08)
    if arch == 'metal':
        x = voice(*A(kind, v, 70 + 6 * v, 1.1), tract=1.35, breath=.5, sub=.5, jitter=.04, rattle=.5, drive=2); k = int(SR * .0061); y = x.copy()
        for i in range(1, 6): y[k * i:] += x[:-k * i] * .62 ** i   # a voice inside a helmet
        c = [at(t, modal(.8, rng.uniform(210, 420), (1, 2.76, 5.4, 8.9, 11.3), .10) * g) for t, g in (((.05, .5), (.38, .35)) if kind != 'death' else ((.1, .5), (.8, .9), (1.02, .7), (1.2, .5)))]; return room(mix(y / rms(y), *[q / 1.6 for q in c]), .16, .5)
    if arch == 'human': return room(voice(*A(kind, v, 112 + 7 * v, .8 if kind != 'ambient' else .65), tract=1.0, breath=.30, sub=.12, jitter=.025, rattle=.12, drive=1.7))
    if arch == 'witch':
        if kind == 'ambient':   # low laughter
            d = 1.5; n = int(SR * d); k = 5 + v; e = np.zeros(n)
            for i in range(k): j = int(n * (i + .15) / (k + .6)); m = int(SR * .15); e[j:j + m] = np.maximum(e[j:j + m], np.sin(np.linspace(0, np.pi, m))[:n - j] * (1 - .10 * i))
            x = voice(d, [255, 285, 240, 215, 200], [1, 1, .9, .8, .6], [.5, .7, .45, .5], tract=.84, breath=.35, sub=.15, jitter=.03, rattle=.1); return room(x * e, .16, .6)
        return room(voice(*A(kind, v, 270 + 20 * v, .9), tract=.82, breath=.32, sub=.25, jitter=.045, rattle=.25, drive=2.2, bright=1.4), .16, .6)
def misc(kind, v):
    if kind == 'impact':
        n = int(SR * .45); t = np.arange(n) / SR; x = np.sin(2 * np.pi * (52 * t + 26 * (1 - np.exp(-t * 26)) / 6.5 * 2)) * np.exp(-t * 17) * 1.2; c = grains(n, np.sort(rng.uniform(0, .05, 7)), 500, 3800, .006, np.ones(n)); s = bubbles(n, 90, 260, 1500, np.exp(-t * 14)); w = band(noise(n), 250, 1900) * np.exp(-t * 30)
        return room(np.tanh(2 * mix(x, .9 * c / np.max(np.abs(c)), .45 * s, 1.1 * w / np.max(np.abs(w)))), .10, .25)
    if kind == 'step':
        n = int(SR * .5); t = np.arange(n) / SR; f = 34 + 5 * v; x = np.sin(2 * np.pi * (f * t + 1.1 * (1 - np.exp(-t * 34)))) * np.exp(-t * 12); g = grains(n, np.sort(rng.exponential(.06, 26)), 300, 2600, .004, np.exp(-t * 9)); return room(np.tanh(1.8 * mix(x, .28 * g / np.max(np.abs(g)), .3 * band(noise(n), 60, 420) * np.exp(-t * 24))), .12, .35)
    d = .34 + .05 * v; n = int(SR * d); c = curve(64, [350, 1500 + 200 * v, 500]); e = curve(n, [0, .25, 1, .4, 0]) ** 1.5   # swing
    return spectral(noise(n), lambda fr, u: 1 / (1 + ((fr - c[int(u * 63)]) / (c[int(u * 63)] * .45)) ** 2), 512) * e

# ---------------------------------------------------------------- output
SUB = {'groan': 'Creature groans', 'growl': 'Creature growls', 'hiss': 'Creature hisses', 'roar': 'Creature roars', 'screech': 'Creature screeches', 'squelch': 'Creature squelches', 'insect': 'Creature chitters', 'metal': 'Armour groans', 'human': 'Someone grunts', 'witch': 'Someone shrieks'}
VARIANTS = {'ambient': 4, 'hurt': 3, 'death': 2, 'attack': 3}; MISC = {'impact': ('Creature strikes', 4, .22), 'step': ('Heavy footstep', 4, .20), 'swing': ('Something swings', 4, .10)}
def jobs(): return [(a, k, v) for a in SUB for k, c in VARIANTS.items() for v in range(c)] + [('misc', k, v) for k, m in MISC.items() for v in range(m[1])]
def path(j): return OUT + f'sounds/voice/{j[0]}_{j[1]}{j[2]}.ogg'
def render(j):
    global rng
    rng = np.random.default_rng(zlib.crc32('_'.join(map(str, j)).encode())); x = finish(misc(j[1], j[2]), MISC[j[1]][2]) if j[0] == 'misc' else finish(make(*j), .17)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', path(j)], input=(x * 32767).astype('<i2').tobytes(), check=True)
def check(j):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path(j), '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2') / 32768; bad = []
    if not .2 < len(x) / SR < 4.5: bad.append('length')
    if np.max(np.abs(x)) > .999 or np.max(np.abs(x)) < .1: bad.append('peak %.2f' % np.max(np.abs(x)))
    if abs(np.mean(x)) > .01: bad.append('offset')
    if rms(x) < .02: bad.append('quiet %.3f' % rms(x))
    return ('_'.join(map(str, j)), bad) if bad else None
if __name__ == '__main__':
    J = jobs()
    with Pool() as pool:
        if '--check' not in sys.argv:
            os.makedirs(OUT + 'sounds/voice', exist_ok=True); pool.map(render, J, 4); snd = {}
            for a, k, v in J:
                key = f'misc.{k}' if a == 'misc' else f'voice.{a}.{k}'; snd.setdefault(key, {'sounds': [], 'subtitle': f'subtitles.reevil.misc.{k}' if a == 'misc' else f'subtitles.reevil.voice.{a}'})['sounds'].append(f'reevil:voice/{a}_{k}{v}')
            json.dump(snd, open(OUT + 'sounds.json', 'w'), indent=1); p = OUT + 'lang/en_us.json'; d = json.load(open(p)); d.update({f'subtitles.reevil.voice.{a}': s for a, s in SUB.items()}); d.update({f'subtitles.reevil.misc.{k}': m[0] for k, m in MISC.items()}); json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
        bad = [b for b in pool.map(check, J, 4) if b]
    print(len(J), 'sounds', 'ok' if not bad else bad); sys.exit(bool(bad))
