"""Sage World SFX kit (numpy/scipy synthesis, mono float arrays at SR) and a stereo Bus to place them.
bus = Bus(dur); bus.add(boom(), 3.98, g=1.0, pan=0); bus.duck(voice); bus.write('mix.wav', voice)"""
import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(1)
def t_(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def env(n, a, r):
    e = np.ones(n); A = int(a * SR); R = int(r * SR)
    if A: e[:A] = np.linspace(0, 1, A)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e

# ---- hits and drums
def boom(d=2.5, f0=55):
    t = t_(d); ph = 2 * np.pi * np.cumsum(f0 * (1 + 2.5 * np.exp(-t / .05))) / SR
    return np.tanh(1.5 * (np.sin(ph) * np.exp(-t / .7) + .4 * lp(noise(d), 300) * np.exp(-t / .15)))
def dhol(f0=90, d=.5, slap=.5):
    t = t_(d); ph = 2 * np.pi * np.cumsum(f0 * (1 + .8 * np.exp(-t / .02))) / SR
    return np.sin(ph) * np.exp(-t / .18) + slap * bp(noise(d), 800, 4000) * np.exp(-t / .02)
def tick():
    t = t_(.08); return bp(noise(.08), 2000, 6000) * np.exp(-t / .01)
def gong(d=6, f0=98):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * t + rng.random() * 6) * np.exp(-t / (d * .35 / m ** .3)) for m, a in [(1, 1), (2.41, .5), (2.98, .4), (4.1, .25), (5.3, .15)])
    return x * (1 - np.exp(-t / .005))
def thunk():
    t = t_(.25); return np.sin(2 * np.pi * 180 * t) * np.exp(-t / .04) + .6 * bp(noise(.25), 500, 2500) * np.exp(-t / .015)

# ---- motion
def whoosh(d=.45):
    t = t_(d); return bp(noise(d), 300, 3000) * np.sin(np.pi * t / d) ** 2 * .6
def arrow_zip(d=.35):
    t = t_(d); n = noise(d); h = len(t) // 2
    y = np.concatenate([bp(n[:h], 2400, 5600), bp(n[h:], 600, 1500)])
    return y * np.sin(np.pi * t / d)
def riser(d):
    t = t_(d); n = noise(d)
    y = np.concatenate([bp(n[i:i + 2400], 200 + 3000 * (i / len(t)), 400 + 6000 * (i / len(t))) for i in range(0, len(t), 2400)])[:len(t)]
    return y * (t / d) ** 2

# ---- war
def conch(d=2.6, f0=233):
    """Shankha: breathy horn with a pitch scoop up and a wavering sustain."""
    t = t_(d); f = f0 * (1 - .12 * np.exp(-t / .25)) * (1 + .006 * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(m * ph) for m, a in [(1, 1), (2, .55), (3, .35), (4, .18), (5, .1)])
    breath = bp(noise(d), 600, 3000) * .25
    return np.tanh(1.3 * (x + breath)) * env(len(t), .18, .6) * .6
def gallop(d=3.0, rate=2.3, dist=1.0):
    """Hoofbeats: four-beat gallop groups."""
    out = np.zeros(int(d * SR)); per = 1 / rate
    for g in np.arange(0, d, per):
        for o in (0, .07, .14, .26):
            i = max(0, int((g + o + rng.uniform(-.008, .008)) * SR))
            hit = lp(noise(.08), 900) * np.exp(-t_(.08) / .015) + np.sin(2 * np.pi * 110 * t_(.08)) * np.exp(-t_(.08) / .02)
            if i >= len(out): continue
            out[i:i + len(hit)] += hit[:len(out) - i] * rng.uniform(.6, 1)
    return lp(out, 2500 / dist) * .5
def chariot_rumble(d=3.0):
    t = t_(d); x = lp(np.cumsum(noise(d)), 120); x /= np.abs(x).max() + 1e-9
    creak = bp(noise(d), 900, 1600) * (np.sin(2 * np.pi * 1.7 * t) > .92) * .5
    return (x * .8 + creak) * env(len(t), .3, .5)
def sword_clash():
    d = 1.2; t = t_(d)
    ring = sum(a * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / tau) for f, a, tau in [(2350, .6, .35), (3720, .45, .25), (5210, .3, .18), (1460, .4, .3)])
    return np.tanh(2 * (ring + hp(noise(d), 3000) * np.exp(-t / .01)))
def mace_thud():
    d = .9; t = t_(d); ph = 2 * np.pi * np.cumsum(70 * (1 + 1.2 * np.exp(-t / .03))) / SR
    return np.tanh(2 * (np.sin(ph) * np.exp(-t / .2) + .7 * lp(noise(d), 1500) * np.exp(-t / .05)))
def crowd_roar(d=3.0):
    t = t_(d); x = sum(bp(noise(d), lo, lo * 1.8) for lo in (250, 420, 700, 1100))
    return x / np.abs(x).max() * env(len(t), .6, 1.0) * .5
def bowstring():
    d = .25; t = t_(d); return np.sin(2 * np.pi * 140 * t * (1 + .5 * np.exp(-t / .02))) * np.exp(-t / .05) + .4 * bp(noise(d), 1500, 5000) * np.exp(-t / .008)

# ---- beds
def wind(d):
    n = np.cumsum(noise(d)); n -= np.linspace(n[0], n[-1], len(n)); n = hp(n, 40)
    return lp(n / np.abs(n).max(), 700) * (.6 + .4 * np.sin(np.arange(len(n)) / SR * .7))
def crickets(d, density=7):
    out = np.zeros(int(d * SR))
    for _ in range(int(d * density)):
        i = int(rng.uniform(0, d - .06) * SR); tt = t_(.05)
        out[i:i + len(tt)] += np.sin(2 * np.pi * 4300 * tt) * np.sin(np.pi * tt / .05) * (np.sin(2 * np.pi * 40 * tt) > 0) * .3
    return out
def fire(d):
    c = noise(d) * (rng.random(int(d * SR)) > .9993)
    return bp(np.convolve(c, np.exp(-np.arange(300) / 40), 'same'), 800, 5000) * .6 + lp(noise(d), 300) * .05
def drone(d, root=73.42, bright=1.0):
    t = t_(d); x = np.zeros(len(t))
    for h in range(1, 12):
        for det in (-.15, .15): x += np.sin(2 * np.pi * (root * h + det) * t + rng.random() * 6) / h ** 1.2
    x += .6 * sum(np.sin(2 * np.pi * root * 1.5 * h * t) / h ** 1.4 for h in range(1, 6))
    return lp(x, 500 + 900 * bright) * .12
def pad(d, freqs, cut=1200):
    t = t_(d); x = np.zeros(len(t))
    for f in freqs:
        for det in (-.6, 0, .6):
            ph = np.cumsum(np.full(len(t), f + det)) / SR; x += 2 * (ph % 1) - 1
    return lp(x, cut, 4) * .05
D2 = 73.42
MINOR = [D2 * 2, D2 * 2 * 1.189, D2 * 3]
MAJOR = [D2 * 2, D2 * 2 * 1.26, D2 * 3, D2 * 4]

class Bus:
    def __init__(s, dur):
        s.N = int(dur * SR); s.L = np.zeros(s.N); s.R = np.zeros(s.N)
    def add(s, x, at, g=1.0, pan=0.0, fade=None):
        if fade: x = x * env(len(x), *fade)
        i = int(at * SR); x = np.asarray(x)[:max(0, s.N - max(i, 0))]
        if i < 0: x = x[-i:]; i = 0
        s.L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.414
        s.R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.414
    def drums(s, t0, t1, bpm, g=.6, pan=.2):
        b = 60 / bpm
        for i in range(int((t1 - t0) / (b / 2))):
            at = t0 + i * b / 2
            if i % 2 == 0: s.add(dhol(85, .5, .3), at, g if i % 4 == 0 else g * .65, -pan)
            else: s.add(dhol(180, .25, .6), at, g * .4, pan)
    def write(s, path, voice_path=None, music_gain=.55, duck=.45):
        mx = np.stack([s.L, s.R], 1)
        v = np.zeros(s.N)
        if voice_path:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', voice_path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
            v = np.frombuffer(raw, np.float32).astype(np.float64); v = np.pad(v, (0, max(0, s.N - len(v))))[:s.N]
            e = np.sqrt(np.clip(lp(v ** 2, 8), 0, None)); mx *= (1 - duck * np.clip(e / (e.max() * .25 + 1e-9), 0, 1))[:, None]
        mx = mx / (np.abs(mx).max() + 1e-9) * .7
        out = np.tanh((mx * music_gain + np.stack([v, v], 1)) * 1.1) / 1.1
        with wave.open(path, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
