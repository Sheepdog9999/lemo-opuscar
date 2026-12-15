"""Pose test reel: every library pose, the planted-feet walk, horses, chariots and banners. No narration."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from short import *
from rig import figure, CAST, FACTION_FACING
from poses import P, pose_at, idle, walk
from props import chariot, horse, arrow_volley
import sets

S = Short(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pose-reel', dur=25.0)

def label(img, txt, sub=None, t=1.0):
    paste_center(img, text_layer(txt, 84, CREAM, INK, 6, FONT_TITLE, track=6), W / 2, 330, 1.15 - .15 * eback(t / .25, 2), clamp(t / .1))
    if sub: paste_center(img, text_layer(sub, 40, GOLD, INK, 4, FONT_CAP), W / 2, 420, 1, clamp((t - .2) / .2))

def walk_in(keys, f, t, sky, sun, title, sub):
    cam = Cam(540, 1080, 1.0)
    img, L = sets.battlefield(cam, t, sky, sun)
    sil = Sil()
    for i, k in enumerate(keys):
        stop = 880 - i * 210 if f > 0 else 200 + i * 210
        x0 = stop - f * 560
        tt = min(t, 560 / (400 * .5))
        pose, x = walk(tt, .5, 400, f, x0=x0)
        if t > tt: pose = idle(P['stand'], t, i)
        figure(sil, k, x, 1250, .5, f, pose, t + i)
    sil.comp(img, (-f, -.1), rw=4)
    label(img, title, sub, t)
    return img, dict(sil=sil, rays=(L['sun'], .5), emb=.4)

def sh_kau(t, T): return walk_in(['bhishma', 'drona', 'karna', 'duryodhana'][::-1], 1, t, 'dusk', (300, 1150, 220), 'KAURAVAS', 'ALWAYS FACE RIGHT  ·  FEET STAY PLANTED')
def sh_pan(t, T): return walk_in(['arjuna', 'krishna', 'yudhishthira', 'bhima', 'abhimanyu'][::-1], -1, t, 'day', (800, 1150, 220), 'PANDAVAS', 'ALWAYS FACE LEFT')

def sh_shoot(t, T):
    cam = Cam(600, 1000, 1.25)
    img, L = sets.battlefield(cam, t, 'blood', (850, 1130, 230))
    sil = Sil()
    pose = pose_at('shoot', t * 1.1, loop=True)
    gx, gy = cam.pt(760, 1250)
    out = figure(sil, 'arjuna', gx, gy, .85 * cam.k(), -1, pose, t, bow=pose.get('bow', 0))
    for j in range(3): arrow_volley(sil, t, j * 1 / 1.1 + .62 / 1.1, (gx - 200, gy - 520), (-300, 700), n=1, spread=10, speed=1.6, seed=j, arc=60)
    sil.comp(img, (1, 0), rw=6)
    label(img, 'AIM · DRAW · RELEASE', "ARJUNA'S GANDIVA GLOWS GOLD", t)
    return img, dict(sil=sil, rays=(L['sun'], .7), emb=.5)

def sh_mace(t, T):
    cam = Cam(540, 1000, 1.2)
    img, L = sets.battlefield(cam, t, 'dusk', (300, 1150, 200))
    sil = Sil(); gx, gy = cam.pt(560, 1250)
    figure(sil, 'bhima', gx, gy, .85 * cam.k(), -1, pose_at('mace', t), t)
    sil.comp(img, (1, 0), rw=6); label(img, 'MACE', 'BHIMA', t)
    return img, dict(sil=sil, rays=(L['sun'], .6), emb=.5, mb=True)

def sh_sword(t, T):
    cam = Cam(540, 1000, 1.25)
    img, L = sets.battlefield(cam, t, 'blood', (700, 1150, 200))
    sil = Sil(); gx, gy = cam.pt(520, 1250)
    figure(sil, 'abhimanyu', gx, gy, .85 * cam.k(), -1, pose_at('sword', t * 1.2, loop=True), t)
    sil.comp(img, (1, 0), rw=6); label(img, 'SWORD', 'ABHIMANYU', t)
    return img, dict(sil=sil, rays=(L['sun'], .6), emb=.5, mb=True)

def sh_bless(t, T):
    cam = Cam(540, 1050, 1.1)
    img, L = sets.battlefield(cam, t, 'day', (540, 1100, 260))
    sil = Sil()
    pk = pose_at('bless', t); pk['chakra'] = 1 if t > .5 else 0
    figure(sil, 'krishna', *cam.pt(700, 1250), .7 * cam.k(), -1, idle(pk, t), t)
    figure(sil, 'yudhishthira', *cam.pt(330, 1250), .7 * cam.k(), -1, idle(pose_at('namaste', t), t, 2), t, weapon=None)
    sil.comp(img, (0, -1), rw=5); label(img, 'BLESS · NAMASTE', 'KRISHNA · YUDHISHTHIRA', t)
    return img, dict(sil=sil, rays=(L['sun'], .7), emb=.4)

def sh_chariot_p(t, T):
    cam = Cam(540 - 260 * t, 1080, 1.0)
    img, L = sets.battlefield(cam, t, 'blood', (200, 1150, 220))
    sil = Sil(); x = 700 - 260 * t
    gx, gy = cam.pt(x, 1250)
    sl = chariot(sil, gx, gy, .7, t, -1, owner='arjuna')
    figure(sil, 'krishna', *sl['driver'], .45, -1, dict(P['stand'], shF=70, elF=-20, torso=8), t, weapon=None)
    figure(sil, 'arjuna', *sl['warrior'], .45, -1, pose_at('shoot', t, loop=True), t, bow=pose_at('shoot', t, loop=True).get('bow', 0))
    sil.comp(img, (-1, 0), rw=4); label(img, "ARJUNA'S CHARIOT", 'KRISHNA DRIVES · MONKEY BANNER', t)
    return img, dict(sil=sil, rays=(L['sun'], .6), emb=.4, mb=True)

def sh_chariot_k(t, T):
    cam = Cam(540 + 260 * t, 1080, 1.0)
    img, L = sets.battlefield(cam, t, 'dusk', (900, 1150, 220))
    sil = Sil(); x = 380 + 260 * t
    sl = chariot(sil, *cam.pt(x, 1250), .7, t, 1, owner='bhishma')
    figure(sil, 'bhishma', *sl['warrior'], .45, 1, pose_at('shoot', t + .3, loop=True), t, bow=pose_at('shoot', t + .3, loop=True).get('bow', 0))
    sil.comp(img, (1, 0), rw=4); label(img, "BHISHMA'S CHARIOT", 'PALM-TREE BANNER', t)
    return img, dict(sil=sil, rays=(L['sun'], .6), emb=.4, mb=True)

def sh_fall_kneel(t, T):
    cam = Cam(540, 1050, 1.05)
    img, L = sets.battlefield(cam, t, 'dusk', (540, 1160, 200))
    sil = Sil()
    figure(sil, 'guard_k', *cam.pt(260, 1250), .55, 1, pose_at('fall', t), t)
    for i in range(4):
        figure(sil, 'guard_p', *cam.pt(560 + i * 140, 1250), .55, -1, pose_at('kneel', t - .9 - i * .15), t + i)
    sil.comp(img, (0, -1), rw=4); label(img, 'FALL · KNEEL', 'A CASCADE, NEVER A SHUFFLE', t)
    return img, dict(sil=sil, rays=(L['sun'], .7), emb=.4)

def sh_conch(t, T):
    cam = Cam(540, 1050, 1.1 + .03 * t)
    img, L = sets.camp_night(cam, t)
    sil = Sil()
    figure(sil, 'krishna', *cam.pt(540, 1262), .75 * cam.k(), -1, idle(pose_at('conch', t), t), t, weapon=None)
    sil.comp(img, (0, -1), rim=(255, 150, 70), rw=5)
    label(img, 'THE CONCH', 'PANCHAJANYA', t)
    return img, dict(sil=sil, emb=.5)

for st, fn, kw in [(0, sh_kau, {}), (3.2, sh_pan, dict(whip=True)), (6.4, sh_shoot, dict(boom=True)), (9.2, sh_mace, {}), (11.4, sh_sword, dict(whip=True)),
                   (13.4, sh_bless, dict(wipe=True)), (15.8, sh_chariot_p, dict(whip=True)), (18.2, sh_chariot_k, dict(whip=True)), (20.4, sh_fall_kneel, {}), (22.6, sh_conch, dict(wipe=True))]:
    S.shot(st, fn, **kw)

def cues(bus, S):
    import sfx
    bus.add(sfx.drone(25) * sfx.env(int(25 * sfx.SR), .5, 2), 0, .8)
    bus.drums(0, 6.4, 92, .5)
    for j in range(3): bus.add(sfx.bowstring(), 6.4 + j / 1.1 + .62 / 1.1, .5); bus.add(sfx.arrow_zip(), 6.45 + j / 1.1 + .62 / 1.1, .3, -.5)
    for k in range(2): bus.add(sfx.mace_thud(), 9.2 + .65 + k * 1.2, .8)
    for k in range(2): bus.add(sfx.sword_clash(), 11.4 + .55 / 1.2 + k / 1.2, .35)
    bus.add(sfx.pad(2.6, sfx.MAJOR), 13.4, 1.2, fade=(.4, .8))
    bus.add(sfx.gallop(4.6), 15.8, .9); bus.add(sfx.chariot_rumble(4.6), 15.8, .6)
    bus.add(sfx.boom(1.6, 70), 20.4 + .25, .6)
    for i in range(4): bus.add(sfx.dhol(85, .4, .2), 20.4 + .9 + i * .15 + .45, .4)
    bus.add(sfx.crickets(2.4), 22.6, .5); bus.add(sfx.fire(2.4), 22.6, .5)
    bus.add(sfx.conch(2.2), 23.1, .9)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        S.stills([1.5, 4.5, 7.3, 9.9, 12.2, 14.5, 17.0, 19.4, 21.8, 24.0], os.path.join(S.dir, 'stills.jpg'))
    else:
        S.render(); S.score(cues); print(S.master('pose-reel.mp4'))
