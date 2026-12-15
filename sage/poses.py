"""Pose library: eased keyframe clips, a walk with planted feet, idle breathing.

A clip is a list of (time, pose, ease_into_this_key). pose_at(clip, t) interpolates every numeric key.
All arm angles follow rig.py: + forward, - backward. Use STAND_PY when a clip mixes standing and py-driven poses.
"""
import math
from core import clamp, lerp, ease, eout, ein, eback

STAND_PY = 300
EASES = {'ease': ease, 'out': eout, 'in': ein, 'back': lambda u: eback(u, 1.4), 'snap': lambda u: eback(u, 2.4), 'lin': lambda u: clamp(u)}

STAND = dict(torso=0, head=0, shF=8, elF=-12, shB=-8, elB=-12, hipF=8, knF=6, hipB=-6, knB=4)
P = {
    'stand':   STAND,
    'guard':   dict(STAND, shF=25, elF=-40, shB=-5, elB=-15, hipF=14, hipB=-12),
    'aim':     dict(torso=-4, head=4, shF=90, elF=0, shB=85, elB=12, hipF=16, knF=4, hipB=-14, knB=2, bow=0),
    'draw':    dict(torso=-6, head=4, shF=90, elF=0, shB=85, elB=172, hipF=16, knF=4, hipB=-14, knB=2, bow=1),
    'release': dict(torso=-2, head=2, shF=88, elF=-4, shB=60, elB=150, hipF=16, knF=4, hipB=-14, knB=2, bow=0),
    'bow_low': dict(torso=4, head=16, shF=14, elF=-8, shB=-4, elB=-10, hipF=12, knF=4, hipB=-10, knB=2, bow=0),
    'kneel':   dict(torso=14, head=20, shF=55, elF=-60, shB=50, elB=-60, hipF=82, knF=82, hipB=-8, knB=84, py=168),
    'kneel_up':dict(torso=0, head=0, shF=8, elF=-12, shB=-8, elB=-12, hipF=8, knF=6, hipB=-6, knB=4, py=STAND_PY),
    'namaste': dict(STAND, shF=28, elF=-118, shB=24, elB=-116, head=8),
    'bless':   dict(STAND, shF=150, elF=-28, shB=-6, elB=-14, head=-6),
    'point':   dict(STAND, shF=95, elF=-2, shB=-10, elB=-12, torso=4),
    'raise_sword': dict(torso=-6, head=-4, shF=165, elF=-20, shB=-30, elB=-20, hipF=20, knF=8, hipB=-16, knB=4),
    'strike':  dict(torso=16, head=10, shF=55, elF=-5, shB=-40, elB=-20, hipF=28, knF=24, hipB=-22, knB=4),
    'mace_up': dict(torso=-10, head=-4, shF=175, elF=-60, shB=-40, elB=-30, hipF=18, knF=10, hipB=-18, knB=4),
    'mace_hit':dict(torso=22, head=14, shF=60, elF=10, shB=-30, elB=-20, hipF=30, knF=30, hipB=-24, knB=4),
    'seated':  dict(torso=-2, head=4, shF=30, elF=-50, shB=20, elB=-40, hipF=84, knF=84, hipB=78, knB=80, py=170),
    'lying':   dict(rot=-90, torso=0, head=-20, shF=6, elF=-8, shB=-4, elB=-6, hipF=2, knF=0, hipB=-2, knB=0, py=145),
    'fallen':  dict(rot=-84, torso=-6, head=-28, shF=-55, elF=10, shB=-70, elB=10, hipF=6, knF=0, hipB=-6, knB=0, py=200),
    'stagger': dict(rot=-10, torso=-14, head=-20, shF=-30, elF=-20, shB=-50, elB=-20, hipF=18, knF=10, hipB=-20, knB=4, py=STAND_PY),
    'conch':   dict(STAND, shF=120, elF=-95, shB=110, elB=-100, head=-14, torso=-6),
    'grief':   dict(torso=30, head=40, shF=60, elF=-120, shB=55, elB=-118, hipF=82, knF=82, hipB=-8, knB=84, py=168),
}

CLIPS = {
    'shoot':   [(0, P['aim'], 'ease'), (.55, P['draw'], 'ease'), (.62, P['release'], 'snap'), (1.0, P['aim'], 'ease')],
    'kneel':   [(0, P['kneel_up'], 'ease'), (.45, P['kneel'], 'back')],
    'rise':    [(0, P['kneel'], 'ease'), (.55, P['kneel_up'], 'back')],
    'lower_bow': [(0, P['draw'], 'ease'), (.3, P['aim'], 'out'), (1.2, P['bow_low'], 'ease')],
    'fall':    [(0, dict(P['stagger'], rot=0, py=STAND_PY), 'ease'), (.25, P['stagger'], 'out'), (1.3, P['fallen'], 'out')],
    'sword':   [(0, P['guard'], 'ease'), (.35, P['raise_sword'], 'back'), (.55, P['strike'], 'snap'), (1.0, P['guard'], 'ease')],
    'mace':    [(0, P['guard'], 'ease'), (.45, P['mace_up'], 'back'), (.65, P['mace_hit'], 'snap'), (1.2, P['guard'], 'ease')],
    'bless':   [(0, P['stand'], 'ease'), (.4, P['bless'], 'back')],
    'namaste': [(0, P['stand'], 'ease'), (.4, P['namaste'], 'back')],
    'point':   [(0, P['stand'], 'ease'), (.3, P['point'], 'back')],
    'conch':   [(0, P['stand'], 'ease'), (.5, P['conch'], 'back')],
}

def interp(a, b, u):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, b.get(k)), b.get(k, a.get(k))
        out[k] = lerp(va, vb, u)
    return out

def pose_at(clip, t, loop=False):
    if isinstance(clip, str): clip = CLIPS[clip]
    T = clip[-1][0]
    if loop and T > 0: t = t % T
    if t <= clip[0][0]: return dict(clip[0][1])
    for (t0, p0, _), (t1, p1, e) in zip(clip, clip[1:]):
        if t < t1: return interp(p0, p1, EASES[e]((t - t0) / (t1 - t0)))
    return dict(clip[-1][1])

def idle(pose, t, seed=0, amt=1.0):
    """Breathing and weight shift so nobody stands frozen."""
    p = dict(pose); w = t * 1.6 + seed * 1.7
    for k, a in (('torso', 1.2), ('head', 2.0), ('shF', 2.5), ('shB', 2.5)):
        if k in p: p[k] += a * amt * math.sin(w + len(k))
    return p

def walk(t, s=1.0, speed=170, f=1, run=False, x0=0.0):
    """Walk (or run) with planted feet. Returns (pose, x) where x is the ground point under the pelvis.
    speed in px/s at s = 1. Stance foot stays fixed in the world."""
    L = (158 + 150) * s
    period = (1.05 if not run else .62)
    stride = speed * s * period / 2          # distance the pelvis travels during one stance
    x = x0 + f * speed * s * t
    def leg(ph):
        if ph < .5:   # stance: foot planted
            u = ph / .5; d = stride / 2 - u * stride
            return math.degrees(math.asin(clamp(d / L, -.95, .95))), 4
        u = (ph - .5) / .5                    # swing: forward with a knee lift
        a0 = math.degrees(math.asin(clamp(-stride / 2 / L, -.95, .95)))
        return lerp(a0, -a0, ease(u)), (55 if not run else 85) * math.sin(math.pi * u)
    ph = (t / period) % 1
    hF, kF = leg(ph); hB, kB = leg((ph + .5) % 1)
    arm = 22 if not run else 45
    sw = math.sin(2 * math.pi * ph)
    pose = dict(hipF=hF, knF=kF, hipB=hB, knB=kB, torso=(3 if not run else 14) + 1.5 * abs(sw), head=-2,
                shF=-arm * sw, elF=-15 - (40 if run else 0), shB=arm * sw, elB=-15 - (40 if run else 0))
    return pose, x
