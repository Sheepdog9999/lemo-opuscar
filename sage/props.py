"""Props: galloping horses, chariots with per-hero banners, arrows in flight."""
import math
from core import *

def horse(sil, x, y, s, f=1, t=0.0, gait='gallop', speed=1.0):
    """Side-view horse, (x, y) = ground under the barrel centre. s = 1 -> withers ~520 px."""
    k = s; per = .42 if gait == 'gallop' else (.8 if gait == 'trot' else 1e9)
    ph = (t / per) % 1 if gait != 'stand' else 0
    bob = (math.sin(2 * math.pi * ph) * 10 * k) if gait != 'stand' else 0
    def P(px, py): return (x + px * k * f, y + py * k + bob)
    by = -330
    body = [(-175, by - 30), (-120, by - 70), (40, by - 75), (125, by - 70), (165, by - 35), (150, by + 35), (60, by + 60), (-80, by + 60), (-160, by + 40), (-185, by + 5)]
    sil.poly([P(*p) for p in chaikin(body, 2)])
    nod = math.sin(2 * math.pi * ph) * 6
    neck = [(105, by - 60), (165, by - 175 + nod * .5), (205, by - 235 + nod), (250, by - 230 + nod), (230, by - 165 + nod), (175, by - 40)]
    sil.poly([P(*p) for p in chaikin(neck, 2)])
    head = [(205, by - 245 + nod), (240, by - 260 + nod), (318, by - 182 + nod), (322, by - 160 + nod), (300, by - 150 + nod), (232, by - 185 + nod)]
    sil.poly([P(*p) for p in chaikin(head, 2)])
    sil.poly([P(212, by - 250 + nod), P(222, by - 290 + nod), P(234, by - 252 + nod)])  # ear
    for i in range(5):  # mane
        a = (120 + i * 22, by - 120 - i * 26 + nod * .6)
        sil.line([P(*a), P(a[0] - 40 - 10 * math.sin(t * 9 + i), a[1] - 8)], 9 * k)
    tp = [(-180, by - 20)]
    for i in range(1, 7):
        u = i / 6; tp.append((-180 - u * 120, by - 10 + u * 150 + 14 * math.sin(t * 7 + u * 4) * u))
    for i in range(len(tp) - 1): taper(sil, P(*tp[i]), P(*tp[i + 1]), (16 - 9 * i / 6) * k, (16 - 9 * (i + 1) / 6) * k)
    for lx, off in ((115, .0), (95, .12), (-135, .5), (-155, .62)):  # front pair, hind pair
        lp = (ph + off) % 1
        if gait == 'stand': a1, a2 = 0, 0
        else:
            a1 = 38 * math.sin(2 * math.pi * lp); a2 = 70 * max(0, math.sin(2 * math.pi * lp + 1.2))
        if lx < 0: a2 = -a2 * .6
        top = (lx, by + 30); r1 = math.radians(a1) * f
        kn = (top[0] * k * f + math.sin(r1) * 150 * k, top[1] * k + math.cos(r1) * 150 * k)
        r2 = math.radians(a1 - a2) * f
        ho = (kn[0] + math.sin(r2) * 150 * k, kn[1] + math.cos(r2) * 150 * k)
        T = (x + top[0] * k * f, y + top[1] * k + bob); K = (x + kn[0], y + kn[1] + bob); Ho = (x + ho[0], y + ho[1] + bob)
        taper(sil, T, K, 30 * k, 15 * k); taper(sil, K, Ho, 14 * k, 11 * k); sil.circ(Ho, 14 * k)
    return dict(yoke=P(150, by - 60), chest=P(170, by))

# ---------------------------------------------------------------- banners
def emblem(kind, c, r, f):
    """Accent polygons for a banner emblem centred at c, radius r."""
    cx, cy = c
    if kind == 'monkey':      # Arjuna's Kapidhvaja
        polys = [[(cx + math.cos(a) * r * .28 + r * .25 * f, cy - r * .35 + math.sin(a) * r * .28) for a in np.linspace(0, 6.28, 12)],
                 [(cx + math.cos(a) * r * .38, cy + r * .1 + math.sin(a) * r * .45) for a in np.linspace(0, 6.28, 14)]]
        tail = [(cx - r * .3 * f, cy + r * .3), (cx - r * .7 * f, cy + r * .1), (cx - r * .75 * f, cy - r * .4), (cx - r * .5 * f, cy - r * .55)]
        return polys, [tail]
    if kind == 'palm':        # Bhishma's Talaketu
        lines = [[(cx, cy + r * .8), (cx, cy - r * .3)]] + [[(cx, cy - r * .3), (cx + math.cos(a) * r * .8, cy - r * .3 + math.sin(a) * r * .55)] for a in np.linspace(-2.8, -.3, 6)]
        return [], lines
    if kind == 'cobra':       # Duryodhana
        return [[(cx - r * .35, cy - r * .2), (cx, cy - r * .75), (cx + r * .35, cy - r * .2), (cx, cy - r * .05)]], \
               [[(cx, cy - r * .1), (cx + r * .3, cy + r * .25), (cx - r * .3, cy + r * .5), (cx + r * .2, cy + r * .8)]]
    if kind == 'lion':        # Bhima
        return [[(cx + math.cos(a) * r * .55, cy + math.sin(a) * r * .55 * (1 + .25 * math.sin(a * 6))) for a in np.linspace(0, 6.28, 24)]], []
    if kind == 'moon':        # Yudhishthira
        outer = [(cx + math.cos(a) * r * .6, cy + math.sin(a) * r * .6) for a in np.linspace(.7, 5.6, 16)]
        inner = [(cx + r * .25 + math.cos(a) * r * .45, cy + math.sin(a) * r * .45) for a in np.linspace(5.4, .9, 16)]
        return [outer + inner], []
    if kind == 'elephant':    # Karna (elephant-rope banner)
        return [[(cx - r * .6, cy + r * .5), (cx - r * .6, cy - r * .2), (cx - r * .2, cy - r * .5), (cx + r * .4, cy - r * .4), (cx + r * .6, cy), (cx + r * .55, cy + r * .6),
                 (cx + r * .4, cy + r * .1), (cx + r * .3, cy + r * .5), (cx - r * .4, cy + r * .5)]], []
    if kind == 'kamandalu':   # Drona
        return [[(cx + math.cos(a) * r * .5, cy + r * .2 + math.sin(a) * r * .4) for a in np.linspace(0, 6.28, 16)], [(cx - r * .15, cy - r * .2), (cx + r * .15, cy - r * .2), (cx + r * .1, cy - r * .6), (cx - r * .1, cy - r * .6)]], []
    return [], []

BANNERS = {'arjuna': ('monkey', (255, 200, 80)), 'bhishma': ('palm', (246, 238, 220)), 'duryodhana': ('cobra', (214, 40, 34)),
           'bhima': ('lion', (240, 120, 40)), 'yudhishthira': ('moon', (210, 220, 235)), 'karna': ('elephant', (255, 196, 70)),
           'drona': ('kamandalu', (236, 128, 40))}

def banner(sil, base, s, t, owner, f=1, h=640):
    k = s
    top = (base[0], base[1] - h * k)
    sil.line([base, top], 8 * k)
    w = 230 * k; fl = []
    for i in range(10):
        u = i / 9; fl.append((top[0] - u * w * f, top[1] + 8 * k + math.sin(t * 7 + u * 5) * 16 * k * u))
    for i in range(9, -1, -1):
        u = i / 9; fl.append((top[0] - u * w * f, top[1] + 130 * k - u * 26 * k + math.sin(t * 7 + u * 5 + .4) * 16 * k * u))
    sil.poly(fl)
    if owner in BANNERS:
        kind, col = BANNERS[owner]
        c = (top[0] - w * .42 * f, top[1] + 66 * k + math.sin(t * 7 + 2.1) * 7 * k * .4)
        polys, lines = emblem(kind, c, 46 * k, -f)
        for p in polys: sil.acc.append(('poly', p, 0, col))
        for l in lines: sil.acc.append(('line', l, 6 * k, col))

def chariot(sil, x, y, s, t, f=1, owner=None, horses=2, gait='gallop', wheel_speed=6):
    """A two-horse war chariot facing f. Returns slots: 'warrior' and 'driver' ground points on the deck."""
    k = s; r = 125 * k; c = (x, y - r)
    for wd, rr in ((14 * k, r), (8 * k, r * .3)):
        sil.d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], outline=255, width=int(max(2, wd)))
    for i in range(8):
        a = t * wheel_speed * f + i * math.pi / 4
        sil.line([c, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r)], 6 * k)
    def Q(px, py): return (c[0] + px * k * f, c[1] + py * k)
    body = [(-210, -30), (200, -30), (240, -175), (165, -185), (130, -70), (-185, -70), (-225, -160)]
    sil.poly([Q(*p) for p in body])
    if horses:
        hx = x + 440 * k * f
        for i in range(horses):
            horse(sil, hx + (i * 40 - 20) * k * f, y + i * 6 * k, .82 * s, f, t + i * .11, gait)
        sil.line([Q(200, -60), (hx - 30 * k * f, y - 330 * .82 * k)], 12 * k)
    banner(sil, Q(-170, -60), k, t, owner, f)
    return dict(warrior=Q(-60, -70), driver=Q(110, -70))

def arrow_volley(sil, t, start, src, dst, n=12, spread=60, speed=1.0, seed=3, arc=160):
    """Arrows in flight from src to dst (thin layer, no rim)."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        t0 = start + rng.uniform(0, .6); u = (t - t0) * speed
        if not 0 <= u <= 1: continue
        ox, oy = rng.uniform(-spread, spread), rng.uniform(-spread, spread)
        def at(v): return (lerp(src[0], dst[0], v) + ox, lerp(src[1], dst[1], v) + oy - arc * math.sin(math.pi * v))
        a, b = at(max(0, u - .05)), at(u)
        arrow(sil.thin(), a, b, 3)
