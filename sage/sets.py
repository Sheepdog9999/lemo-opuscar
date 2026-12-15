"""Sets: every background a Short needs. Each returns (img, light) where light = dict(sun=(x, y) or None, dir=(dx, dy), rim=colour).
All take a Cam so parallax and push-ins stay consistent."""
import math
from core import *

HY = 1250  # default horizon

def battlefield(cam, t, sky='dusk', sun=(540, 1180, 230), hy=HY, ridges=True, sky2=None, mixv=0.0):
    img = Image.new('RGB', (W, H))
    img.paste(blend_sky(sky, sky2 or sky, mixv, int(cam.pt(0, hy, .15)[1])), (0, 0))
    draw_clouds(img, cam, t, 2, (255, 190, 120), .45, 10, int(cam.pt(0, hy, .2)[1]))
    sp = None
    if sun:
        sp = cam.pt(sun[0], sun[1], .25); draw_sun(img, *sp, sun[2] * cam.k(.25))
    if ridges:
        ridge(5, 70, 120, cam, .35, hy, mix(INK, hx(SKIES[sky][2][1]), .55), img)
        ridge(9, 20, 70, cam, .6, hy, mix(INK, hx(SKIES[sky][2][1]), .3), img, 1.6)
    ground(img, cam, hy, INK, (150, 60, 30))
    return img, dict(sun=sp, rim=(255, 214, 150))

def camp_night(cam, t, hy=HY, fires=(280, 640, 960)):
    img = Image.fromarray(sky_grad('night', int(cam.pt(0, hy, .15)[1]))).copy()
    d = ImageDraw.Draw(img); rng = np.random.default_rng(8)
    for i in range(160):
        x, y = rng.uniform(0, W), rng.uniform(0, hy - 150); b = int(120 + 120 * rng.random() * (.7 + .3 * math.sin(t * 3 + i)))
        d.point((x, y), fill=(b, b, int(b * .9)))
    draw_sun(img, 760, 330, 50, (250, 238, 210), (120, 100, 120), .35)
    ridge(5, 70, 100, cam, .35, hy, (22, 16, 26), img); ground(img, cam, hy, INK, (90, 40, 30))
    sil = Sil()
    for x, w, h in [(120, 300, 260), (430, 380, 330), (800, 280, 230), (1100, 340, 300)]:
        pts = [(x - w / 2, hy + 12), (x - w * .08, hy + 12 - h), (x + w * .08, hy + 12 - h), (x + w / 2, hy + 12)]
        sil.poly([cam.pt(a, b) for a, b in pts])
        pole = cam.pt(x, hy + 12 - h - 60); sil.line([cam.pt(x, hy + 12 - h), pole], 6)
        sil.poly([pole, (pole[0] + 50, pole[1] + 14), (pole[0], pole[1] + 28)])
    sil.comp(img, (0, -1), rim=(255, 140, 60), rw=4, ra=.7)
    for x in fires: campfire(img, cam.pt(x, hy + 12), t + x, 1.0)
    return img, dict(sun=None, dir=(0, -1), rim=(255, 150, 70))

def campfire(img, p, t, s=1.0):
    fx, fy = p; d = ImageDraw.Draw(img)
    q = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(q).ellipse([fx / 4 - 30 * s, fy / 4 - 25 * s, fx / 4 + 30 * s, fy / 4 + 10 * s], fill=255)
    q = q.filter(ImageFilter.GaussianBlur(12)).resize((W, H))
    img.paste(Image.new('RGB', (W, H), (240, 120, 40)), (0, 0), q.point(lambda v: int(v * (.8 + .2 * math.sin(t * 13)))))
    for i, (w, h, c) in enumerate([(18, 46, (255, 150, 60)), (11, 30, (255, 220, 140))]):
        d.polygon([(fx - w * s, fy), (fx + 3 * math.sin(t * 9 + i) * s, fy - (h + 8 * math.sin(t * 15 + i)) * s), (fx + w * s, fy)], fill=c)

def tent(cam, t, floor=1400):
    """Inside a war tent at night: fire-lit cloth wall, figures become shadow play."""
    img = Image.new('RGB', (W, H), (60, 26, 14))
    fl = .9 + .1 * math.sin(t * 16) * math.sin(t * 5.1)
    q = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(q).ellipse([20, 120, 250, 420], fill=255)
    q = q.filter(ImageFilter.GaussianBlur(50)).resize((W, H))
    img.paste(Image.new('RGB', (W, H), (236, 150, 70)), (0, 0), q.point(lambda v: int(v * fl)))
    d = ImageDraw.Draw(img)
    for i in range(9):
        x = 60 + i * 125; d.line([(x, 200), (x + 20, floor)], fill=(120, 55, 25), width=3)
    d.polygon([(0, 0), (W, 0), (W, 260), (W / 2, 140), (0, 260)], fill=(40, 16, 10))
    d.rectangle([0, floor, W, H], fill=INK)
    return img, dict(sun=None, dir=(-1, 0), rim=(255, 170, 90), ink=(30, 14, 10), flicker=fl)

def palace(cam, t, floor=1400, lamps=True):
    """Hastinapura court: arches and pillars against a warm glow."""
    img = Image.fromarray(sky_grad('dusk', 1500)).copy()
    sil = Sil()
    wall = cam.pt(0, 520, .7)[1]
    sil.d.rectangle([0, 0, W, wall], fill=255)
    for i in range(-1, 7):
        x = i * 200 + 40
        l, r_ = cam.pt(x + 30, 520, .7), cam.pt(x + 170, 520, .7)
        rr = (r_[0] - l[0]) / 2
        sil.d.pieslice([l[0], wall - rr * 1.3, r_[0], wall + rr * 1.3], 180, 360, fill=0)
        a_, b_ = cam.pt(x - 30, 520, .7), cam.pt(x + 30, floor, .7)
        sil.d.rectangle([a_[0], wall - 10, b_[0], b_[1]], fill=255)
        sil.d.rectangle([a_[0] - 14, b_[1] - 40, b_[0] + 14, b_[1]], fill=255)
        sil.d.rectangle([a_[0] - 14, wall - 10, b_[0] + 14, wall + 30], fill=255)
    sil.d.rectangle([0, cam.pt(0, floor, .7)[1], W, H], fill=255)
    sil.comp(img, (0, -1), rim=(255, 190, 110), rw=3, ra=.6)
    if lamps:
        for i in range(0, 6):
            x = i * 200 + 140; p = cam.pt(x, 700, .7)
            campfire(img, p, t + i, .45)
    return img, dict(sun=None, dir=(0, -1), rim=(255, 190, 110))

def forest(cam, t, sky='dawn', hy=HY):
    img, L = battlefield(cam, t, sky, (540, 900, 180), hy)
    sil = Sil(); rng = np.random.default_rng(12)
    for layer, (p, n, sc) in enumerate([(.5, 9, .6), (.8, 6, .9), (1.2, 3, 1.4)]):
        for i in range(n):
            x = rng.uniform(-100, W + 100); hgt = rng.uniform(500, 800) * sc
            b = cam.pt(x, hy + 10, p); tp = cam.pt(x, hy + 10 - hgt, p)
            sil.line([b, tp], 26 * sc * cam.k(p))
            for j in range(3):  # branches
                u = .55 + j * .12; c = (lerp(b[0], tp[0], u), lerp(b[1], tp[1], u)); sg = 1 if j % 2 else -1
                sil.line([c, (c[0] + sg * 120 * sc * cam.k(p), c[1] - 90 * sc * cam.k(p))], 10 * sc * cam.k(p))
            for j in range(9):  # canopy cluster
                ang = rng.uniform(0, 6.28); rr = rng.uniform(0, 150) * sc
                c = (tp[0] + math.cos(ang) * rr * 1.3 * cam.k(p), tp[1] + 60 * sc + math.sin(ang) * rr * .6 * cam.k(p) + 3 * math.sin(t * .8 + i + j))
                sil.circ(c, rng.uniform(60, 110) * sc * cam.k(p))
    sil.comp(img, (0, -1), rw=3, ra=.5)
    return img, L

def river(cam, t, sky='dawn', sun=(540, 1050, 200), hy=1150):
    """The Ganga at dawn: sky reflected with ripples."""
    img, L = battlefield(cam, t, sky, sun, hy, ridges=True)
    sy = int(cam.pt(0, hy, 1)[1])
    top = img.crop((0, max(0, 2 * sy - H), W, sy)).transpose(Image.FLIP_TOP_BOTTOM)
    a = np.asarray(top.resize((W, H - sy)), np.float32)
    rows = np.arange(H - sy)
    shift = (np.sin(rows * .08 + t * 3) * (2 + rows * .02)).astype(int)
    for r in range(0, H - sy, 2): a[r:r + 2] = np.roll(a[r:r + 2], shift[r], axis=1)
    a *= np.linspace(.75, .35, H - sy)[:, None, None]
    img.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (0, sy))
    return img, L

SETS = {'battlefield': battlefield, 'camp_night': camp_night, 'tent': tent, 'palace': palace, 'forest': forest, 'river': river}
