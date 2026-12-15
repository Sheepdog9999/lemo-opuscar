"""Side-view silhouette rig for the Sage World cast.

Conventions (never break them, see BIBLE.md):
- (x, y) is the point on the ground under the pelvis; s = 1 gives a figure about 640 px tall.
- f = +1 faces right, -1 faces left.
- Limb angles in degrees: 0 = straight down, + = toward the facing side (forward), - = backward.
  Forearm angle = shoulder angle - elbow angle. An aimed bow arm is sh +90; a drawing hand is sh +85, el ~172.
- Torso: + leans forward. Head: + nods forward. rot rotates the whole body about the ground point.
"""
import math
from core import *

# ---------------------------------------------------------------- heads (unit: ear at 0,0; skull top -.42; chin .62)
FACE = [(-.30, .40), (-.40, .25), (-.45, .05), (-.43, -.17), (-.33, -.33), (-.15, -.42), (.06, -.41), (.22, -.33), (.32, -.18),
        (.37, -.04), (.40, .04), (.37, .09), (.41, .14), (.51, .27), (.43, .31), (.44, .36), (.42, .41), (.44, .47), (.40, .55),
        (.30, .62), (.12, .64), (-.04, .62), (-.14, .70)]
FACE_STRONG = [(-.30, .40), (-.42, .25), (-.47, .05), (-.45, -.17), (-.34, -.34), (-.15, -.43), (.06, -.42), (.22, -.34), (.33, -.19),
        (.38, -.05), (.42, .03), (.38, .09), (.43, .14), (.54, .28), (.45, .32), (.46, .37), (.44, .42), (.47, .50), (.44, .60),
        (.32, .68), (.12, .70), (-.04, .66), (-.14, .72)]
CROWNS = {
    'mukut':  [(-.38, -.20), (-.37, -.38), (-.27, -.33), (-.18, -.60), (-.08, -.40), (.02, -.72), (.10, -.40), (.18, -.57), (.24, -.33), (.34, -.18)],
    'tall':   [(-.38, -.20), (-.36, -.46), (-.26, -.40), (-.16, -.78), (-.07, -.48), (.02, -.98), (.10, -.48), (.19, -.74), (.25, -.40), (.34, -.18)],
    'band':   [(-.42, -.14), (-.38, -.28), (.30, -.28), (.36, -.14)],
    'helmet': [(-.44, -.05), (-.40, -.36), (-.15, -.50), (-.02, -.80), (.06, -.50), (.28, -.36), (.36, -.12)],
}
BEARDS = {
    'long':  [(.42, .38), (.52, .52), (.58, .80), (.56, 1.06), (.48, 1.32), (.38, 1.50), (.30, 1.30), (.18, 1.06), (.06, .86), (-.04, .66)],
    'short': [(.42, .40), (.47, .55), (.43, .72), (.30, .80), (.12, .76), (-.02, .64)],
    'trim':  [(.42, .44), (.45, .56), (.38, .66), (.22, .70), (.06, .68)],
}

def _xf(pts, cx, cy, size, f, ang):
    out = []
    for x, y in pts:
        x, y = rot2((x * f, y), ang); out.append((cx + x * size, cy + y * size))
    return out

# ---------------------------------------------------------------- characters
class Char:
    def __init__(s, key, name, faction, crown=None, beard=None, mustache=False, hair='short', topknot=False, curly=False,
                 build=1.0, height=1.0, strong=False, weapon=None, accent=None, accent_on=(), feather=False, earrings=False,
                 robe=True, age='adult', note=''):
        s.__dict__.update(locals()); del s.__dict__['s']

CAST = {
    'bhishma':     Char('bhishma', 'Bhishma', 'kaurava', crown='mukut', beard='long', mustache=True, hair='long', build=1.08, height=1.04,
                        weapon='bow', accent=(246, 238, 220), accent_on=('beard',), note='The grandsire. White beard and hair. Palm-tree banner.'),
    'drona':       Char('drona', 'Drona', 'kaurava', crown=None, topknot=True, beard='long', mustache=True, hair='long', build=1.0,
                        weapon='bow', accent=(236, 128, 40), accent_on=('thread',), note='Teacher of both sides. Brahmin topknot, saffron sacred thread.'),
    'karna':       Char('karna', 'Karna', 'kaurava', crown='mukut', beard=None, mustache=True, build=1.06, height=1.02, strong=True,
                        weapon='bow', accent=(255, 196, 70), accent_on=('chest', 'earrings'), earrings=True, note='Born with golden armour and earrings.'),
    'duryodhana':  Char('duryodhana', 'Duryodhana', 'kaurava', crown='tall', beard='trim', mustache=True, build=1.08, strong=True,
                        weapon='mace', accent=(214, 40, 34), accent_on=('crown',), note='Kaurava prince. Tall crown, mace. Cobra banner.'),
    'yudhishthira':Char('yudhishthira', 'Yudhishthira', 'pandava', crown='mukut', beard='short', mustache=True, build=1.0,
                        weapon='spear', accent=(210, 220, 235), accent_on=('crown',), note='Eldest Pandava, the just king. Moon banner.'),
    'bhima':       Char('bhima', 'Bhima', 'pandava', crown='band', beard=None, mustache=True, curly=True, build=1.25, height=1.06, strong=True,
                        weapon='mace', accent=(240, 120, 40), accent_on=('weapon',), note='Strongest Pandava. Huge build, curly hair, mace. Lion banner.'),
    'arjuna':      Char('arjuna', 'Arjuna', 'pandava', crown='mukut', beard=None, mustache=False, build=1.0, height=1.0,
                        weapon='bow', accent=(255, 200, 80), accent_on=('bow',), note='The archer. Gandiva bow glows gold. Monkey banner. Krishna drives his chariot.'),
    'krishna':     Char('krishna', 'Krishna', 'pandava', crown='mukut', beard=None, feather=True, hair='long', build=.98,
                        weapon='chakra', accent=(40, 170, 190), accent_on=('feather',), note='Peacock feather on the crown, never fights; drives Arjuna.'),
    'abhimanyu':   Char('abhimanyu', 'Abhimanyu', 'pandava', crown='band', beard=None, build=.9, height=.9, age='young',
                        weapon='sword', accent=(255, 220, 120), accent_on=('weapon',), note="Arjuna's 16-year-old son. Smaller, no beard."),
    'shikhandi':   Char('shikhandi', 'Shikhandi', 'pandava', crown=None, topknot=True, hair='long', build=.9, weapon='sword',
                        accent=(214, 40, 34), accent_on=('sash',), note='Amba reborn. Topknot, long hair, red sash.'),
    'guard_k':     Char('guard_k', 'Kaurava soldier', 'kaurava', crown='helmet', mustache=True, build=.95, weapon='spear', note='Faces right.'),
    'guard_p':     Char('guard_p', 'Pandava soldier', 'pandava', crown='helmet', mustache=True, build=.95, weapon='spear', note='Faces left.'),
}
FACTION_FACING = {'kaurava': 1, 'pandava': -1}   # screen direction, see BIBLE.md

def draw_head(sil, ch, hc, size, f, ang, t, wind=.6, acc=True):
    face = FACE_STRONG if ch.strong else FACE
    sil.poly(_xf(chaikin(face, 2), *hc, size, f, ang))
    if ch.crown:
        cp = _xf(chaikin(CROWNS[ch.crown], 1, closed=False) if ch.crown != 'band' else CROWNS['band'], *hc, size, f, ang)
        sil.poly(cp + _xf([(.30, -.15), (-.38, -.15)], *hc, size, f, ang))
        if ch.crown != 'helmet': sil.circ(_xf([(.0, -.24)], *hc, size, f, ang)[0], size * .05)
        if acc and 'crown' in ch.accent_on: sil.acc.append(('line', _xf([(-.36, -.22), (.32, -.22)], *hc, size, f, ang), size * .05, ch.accent))
    if ch.topknot:
        sil.circ(_xf([(-.22, -.50)], *hc, size, f, ang)[0], size * .15)
    if ch.curly:
        for a in range(-160, -10, 22):
            r = math.radians(a); sil.circ(_xf([(math.cos(r) * .40 - .03, math.sin(r) * .40)], *hc, size, f, ang)[0], size * .1)
    if ch.beard:
        sil.poly(_xf(chaikin(BEARDS[ch.beard], 2), *hc, size, f, ang))
        if acc and 'beard' in ch.accent_on:
            sil.acc.append(('line', _xf(chaikin([(.47, .44), (.55, .62), (.57, .86), (.54, 1.10), (.46, 1.34), (.38, 1.48)], 2, closed=False), *hc, size, f, ang), size * .07, ch.accent))
    if ch.mustache:
        sil.poly(_xf([(.42, .36), (.52, .42), (.48, .47), (.40, .42)], *hc, size, f, ang))
    if ch.hair == 'long':
        for i in range(4):
            pts = []
            for k in range(7):
                u = k / 6
                wx = -.38 - u * (.18 + .06 * i) * (0.5 + wind * .5)
                wy = -.05 + .11 * i + u * (.55 + .05 * i) + .03 * math.sin(t * 2.6 + i + u * 3) * u
                pts.append((wx, wy))
            P = _xf(pts, *hc, size, f, ang)
            for j in range(len(P) - 1):
                u = j / 6; taper(sil, P[j], P[j + 1], max(1, size * .06 * (1 - .7 * u)), max(1, size * .06 * (1 - .7 * (u + 1 / 6))))
    if ch.feather:
        st = _xf([(-.05, -.62), (-.30, -.98)], *hc, size, f, ang); sil.line(st, size * .03)
        eye = _xf([(-.34, -1.05)], *hc, size, f, ang)[0]
        sil.circ(eye, size * .11)
        if acc: sil.acc.append(('dot', (eye, size * .07), 0, ch.accent)); sil.acc.append(('dot', (eye, size * .03), 0, (30, 60, 140)))
    if ch.earrings:
        e = _xf([(.0, .30)], *hc, size, f, ang)[0]; sil.circ(e, size * .07)
        if acc: sil.acc.append(('dot', (e, size * .055), 0, ch.accent))

# ---------------------------------------------------------------- body
DEF = dict(torso=0, head=0, shB=-8, elB=-12, shF=8, elF=-12, hipB=-6, knB=4, hipF=8, knF=6, rot=0)
TORSO = [(-.18, 0), (-.19, .16), (-.15, .34), (-.20, .60), (-.24, .84), (-.16, .98), (-.05, 1.02), (.07, 1.0),
         (.24, .92), (.31, .76), (.27, .58), (.17, .46), (.15, .30), (.18, .12), (.17, 0)]
TORSO_C = chaikin(TORSO, 2)

def figure(sil, key, x, y, s, f=1, pose=None, t=0.0, wind=0.6, weapon='default', bow=None, acc=True):
    """Draw cast member `key`. bow = draw amount 0..1 for bow users (None = not drawn / held)."""
    ch = CAST[key]
    P = dict(DEF); P.update(pose or {})
    k = s * ch.height; bw = ch.build
    TH, SH, TO, NE, HD = 158 * k, 150 * k, 205 * k, 20 * k, 130 * k / ch.height ** .5
    UA, FA = 112 * k, 104 * k
    rad = math.radians
    def limb(o, a, L):
        aa = rad(a) * f; return (o[0] + math.sin(aa) * L, o[1] + math.cos(aa) * L)
    def legpts(hip, kn, pel):
        knee = limb(pel, hip, TH); foot = limb(knee, hip - kn, SH); return knee, foot
    _, fB = legpts(P['hipB'], P['knB'], (0, 0)); _, fF = legpts(P['hipF'], P['knF'], (0, 0))
    drop = max(fB[1], fF[1]) + 10 * k
    pel = (0, -drop) if 'py' not in P else (0, -P['py'] * k)
    R = rad(P['rot'])
    def W_(p):
        q = rot2(p, R); return (x + q[0], y + q[1])
    tor = rad(P['torso']) * f
    ux, uy = math.sin(tor), -math.cos(tor); vx, vy = math.cos(tor) * f, math.sin(tor) * f
    def TP(v, u): return (pel[0] + ux * u * TO + vx * v * TO * bw, pel[1] + uy * u * TO + vy * v * TO * bw)
    neck = TP(.01, 1.0); shoulder = TP(-.02, .88)
    hc = (neck[0] + ux * (NE + HD * .3), neck[1] + uy * (NE + HD * .3))
    kB, fB = legpts(P['hipB'], P['knB'], pel); kF, fF = legpts(P['hipF'], P['knF'], pel)
    hipj = TP(0, .06)
    for kn_, ft in ((kB, fB), (kF, fF)):
        taper(sil, W_(hipj), W_(kn_), 25 * k * bw, 15 * k * bw ** .5)
        cm = ((kn_[0] * .7 + ft[0] * .3) - 3 * k * f, kn_[1] * .7 + ft[1] * .3)
        taper(sil, W_(kn_), W_(cm), 15 * k * bw ** .5, 15 * k * bw ** .5); taper(sil, W_(cm), W_(ft), 15 * k * bw ** .5, 8 * k)
        sil.poly([W_((ft[0] - 12 * k * f, ft[1] - 6 * k)), W_((ft[0] - 14 * k * f, ft[1] + 8 * k)), W_((ft[0] + 40 * k * f, ft[1] + 8 * k)),
                  W_((ft[0] + 34 * k * f, ft[1] - 2 * k)), W_((ft[0] + 6 * k * f, ft[1] - 12 * k))])
    sil.poly([W_(TP(v, u)) for v, u in TORSO_C])
    if ch.robe:
        wv = math.sin(t * 2.3) * 8 * k * wind
        mid = ((kF[0] + kB[0]) / 2, (kF[1] + kB[1]) / 2)
        fr = kF if (kF[0] - kB[0]) * f > 0 else kB; bk = kB if fr is kF else kF
        rp = [TP(-.20, .06), TP(.19, .06), (fr[0] + 8 * k * f, fr[1] + 6 * k), (mid[0] + 2 * k * f + wv * .3, mid[1] - 10 * k),
              (bk[0] - 10 * k * f + wv * .6, bk[1] + 10 * k), (bk[0] - (14 + 26 * wind) * k * f + wv, bk[1] - 14 * k), TP(-.25, .16)]
        sil.poly([W_(p) for p in chaikin(rp, 2)])
    # scarf hangs down the back (never horizontal: a horizontal scarf reads as an arrow)
    sp = []
    for i in range(8):
        u = i / 7; base = TP(-.1, .86)
        sp.append((base[0] - f * u * 75 * k * (0.4 + wind * .5) - f * 10 * k * math.sin(t * 3.1 + u * 4) * u, base[1] + u * 190 * k))
    for i in range(len(sp) - 1):
        u = i / 7; taper(sil, W_(sp[i]), W_(sp[i + 1]), (12 - 7 * u) * k, (12 - 7 * (u + 1 / 7)) * k)
    if acc and 'sash' in ch.accent_on: sil.acc.append(('line', [W_(p) for p in sp[2:-1]], 10 * k, ch.accent))
    if acc and 'thread' in ch.accent_on: sil.acc.append(('line', [W_(TP(-.12, .95)), W_(TP(.05, .6)), W_(TP(.18, .3))], 5 * k, ch.accent))
    if acc and 'chest' in ch.accent_on:
        sil.acc.append(('poly', [W_(TP(v * .8, u)) for v, u in chaikin([(-.14, .5), (-.16, .8), (-.05, .92), (.16, .86), (.22, .72), (.18, .54), (0, .46)], 2)], 0, ch.accent))
    sil.line([W_(neck), W_(hc)], 30 * k * bw ** .5)
    hang = tor + rad(P['head']) * f
    draw_head(sil, ch, W_(hc), HD, f, hang + R, t, wind, acc)
    eB = limb(shoulder, P['shB'] + P['torso'], UA); hB = limb(eB, P['shB'] + P['torso'] - P['elB'], FA)
    eF = limb(shoulder, P['shF'] + P['torso'], UA); hF = limb(eF, P['shF'] + P['torso'] - P['elF'], FA)
    for e, h in ((eB, hB), (eF, hF)):
        taper(sil, W_(shoulder), W_(e), 21 * k * bw, 13 * k * bw ** .5); taper(sil, W_(e), W_(h), 12 * k * bw ** .5, 8 * k)
        hd_ = (h[0] + (h[0] - e[0]) * .16, h[1] + (h[1] - e[1]) * .16)
        taper(sil, W_(h), W_(hd_), 10 * k, 7 * k)
    out = dict(hF=W_(hF), hB=W_(hB), head=W_(hc), pel=W_(pel), neck=W_(neck), feet=(W_(fB), W_(fF)), k=k, f=f,
               shoulder=W_(shoulder), eF=W_(eF), eB=W_(eB))
    wp = ch.weapon if weapon == 'default' else weapon
    if wp == 'bow': draw_bow(sil, ch, out, W_(shoulder), bow, k, acc)
    elif wp == 'sword': draw_sword(sil, ch, out, k, acc)
    elif wp == 'mace': draw_mace(sil, ch, out, k, acc)
    elif wp == 'spear': draw_spear(sil, out, k)
    elif wp == 'chakra':
        c = (out['hF'][0], out['hF'][1] - 40 * k)
        if P.get('chakra', 0) > 0:
            r = 30 * k; sil.circ(c, r)
            if acc: sil.acc.append(('dot', (c, r * .8), 0, (255, 210, 100)))
    if wp == 'bow' or key in ('karna', 'drona'):
        qb = W_(TP(-.28, .45)); qt = W_(TP(-.30, 1.02))
        taper(sil, qb, qt, 10 * k, 13 * k)
        for i in range(3): sil.line([qt, (qt[0] - f * (4 + 6 * i) * k, qt[1] - (18 + 4 * i) * k)], 4 * k)
    return out

def draw_bow(sil, ch, out, sh, bow, k, acc):
    """Bow in the front hand, belly toward the target, string toward the archer."""
    hF, hB = out['hF'], out['hB']
    a = math.atan2(hF[1] - sh[1], hF[0] - sh[0])
    perp = (-math.sin(a), math.cos(a)); L = 185 * k; c = hF
    d = bow or 0
    bend = 46 * k * (1 + .6 * d)
    arc = []
    for i in range(17):
        u = i / 16 * 2 - 1
        fw = -bend * .75 * u * u + bend * .35 * u ** 8
        arc.append((c[0] + perp[0] * L * u + math.cos(a) * fw, c[1] + perp[1] * L * u + math.sin(a) * fw))
    for i in range(len(arc) - 1):
        r = 7 * k * (1 - .55 * abs(i / 15 * 2 - 1)) + 2; taper(sil, arc[i], arc[i + 1], r, r)
    tip1, tip2 = arc[1], arc[-2]
    nock = hB if d > 0.05 else ((tip1[0] + tip2[0]) / 2, (tip1[1] + tip2[1]) / 2)
    sil.line([tip1, nock], 3 * k); sil.line([nock, tip2], 3 * k)
    if d > 0.05:
        arrow(sil.thin(), nock, (c[0] + math.cos(a) * 60 * k, c[1] + math.sin(a) * 60 * k), 4 * k)
    if acc and 'bow' in ch.accent_on: sil.acc.append(('line', arc, 6 * k + 2, ch.accent))
    out['bow'] = (tip1, tip2, c, a)

def draw_sword(sil, ch, out, k, acc):
    h, e = out['hF'], out['eF']
    a = math.atan2(h[1] - e[1], h[0] - e[0]) - math.pi / 2 * out['f'] * .9
    tip = (h[0] + math.cos(a) * 170 * k, h[1] + math.sin(a) * 170 * k)
    taper(sil, h, tip, 7 * k, 2 * k)
    g = (math.cos(a + math.pi / 2) * 18 * k, math.sin(a + math.pi / 2) * 18 * k); sil.line([(h[0] - g[0], h[1] - g[1]), (h[0] + g[0], h[1] + g[1])], 6 * k)
    if acc and 'weapon' in ch.accent_on: sil.acc.append(('line', [h, tip], 4 * k, ch.accent))

def draw_mace(sil, ch, out, k, acc):
    h, e = out['hF'], out['eF']
    a = math.atan2(h[1] - e[1], h[0] - e[0]) - math.pi / 2 * out['f'] * .9
    head = (h[0] + math.cos(a) * 150 * k, h[1] + math.sin(a) * 150 * k)
    taper(sil, (h[0] - math.cos(a) * 20 * k, h[1] - math.sin(a) * 20 * k), head, 7 * k, 9 * k)
    sil.circ(head, 34 * k); sil.circ((head[0] + math.cos(a) * 30 * k, head[1] + math.sin(a) * 30 * k), 12 * k)
    if acc and ('weapon' in ch.accent_on or ch.key == 'duryodhana'):
        sil.acc.append(('dot', (head, 22 * k), 0, ch.accent if 'weapon' in ch.accent_on else GOLD))

def draw_spear(sil, out, k):
    h = out['hF']; f = out['f']
    sil.line([(h[0], h[1] + 130 * k), (h[0] + 10 * k * f, h[1] - 420 * k)], 7 * k)
    sil.poly([(h[0] + 10 * k * f - 9 * k, h[1] - 410 * k), (h[0] + 10 * k * f + 9 * k, h[1] - 410 * k), (h[0] + 12 * k * f, h[1] - 470 * k)])
