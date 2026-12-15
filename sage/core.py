"""Sage World core: Ember & Ink look for The Sage Says.
Sky, sun, hills, ground, god rays, grain, silhouette masks with rim light and colour accents, captions.
Pillow + NumPy, 1080x1920, all drawing in screen pixels through a Cam."""
import math, functools, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, FPS = 1080, 1920, 30
INK = (18, 12, 10)
CREAM = (241, 230, 208)
RUST = (196, 68, 26)
GOLD = (232, 178, 58)
EMBER = (255, 138, 61)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_CAP = os.path.join(HERE, 'fonts', 'Anton-Regular.ttf')
FONT_TITLE = os.path.join(HERE, 'fonts', 'Cinzel-VF.ttf')

def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def ein(t): t = clamp(t); return t ** 3
def eback(t, k=1.7): t = clamp(t) - 1; return 1 + t * t * ((k + 1) * t + k)
def mix(c1, c2, t): return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))
def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

# ------------------------------------------------------------------ camera
class Cam:
    """Zoom s about world focus (fx,fy) placed at screen centre; parallax depth p (0 = fixed, 1 = full)."""
    def __init__(s, fx=W / 2, fy=H / 2, z=1.0, rot=0.0, shake=(0, 0)):
        s.fx, s.fy, s.z, s.rot, s.sh = fx, fy, z, rot, shake
    def pt(s, x, y, p=1.0):
        z = 1 + (s.z - 1) * p
        fx = W / 2 + (s.fx - W / 2) * p; fy = H / 2 + (s.fy - H / 2) * p
        return ((x - fx) * z + W / 2 + s.sh[0] * p, (y - fy) * z + H / 2 + s.sh[1] * p)
    def k(s, p=1.0): return 1 + (s.z - 1) * p

# ------------------------------------------------------------------ skies
SKIES = {
    'dawn':  [(0, '#2a0c14'), (.45, '#7a1f1c'), (.72, '#d4502a'), (.86, '#f29a4a'), (1, '#ffd58a')],
    'day':   [(0, '#5a2a1a'), (.4, '#b4562a'), (.7, '#e89a48'), (.88, '#f7c877'), (1, '#fff0c4')],
    'dusk':  [(0, '#1b0b12'), (.4, '#5c1a1e'), (.7, '#b33a1f'), (.86, '#e5762e'), (1, '#ffc46e')],
    'blood': [(0, '#12070a'), (.45, '#4a0e12'), (.75, '#9c1f18'), (.9, '#d9481f'), (1, '#ff9a4a')],
    'night': [(0, '#07060d'), (.5, '#151024'), (.8, '#2b1a2c'), (.93, '#4a2228'), (1, '#6e3226')],
}

@functools.lru_cache(maxsize=32)
def sky_grad(name, hy):
    """Vertical gradient; stop 1 at the horizon hy, above it clamps."""
    st = SKIES[name]; ys = np.arange(H, dtype=np.float32)
    u = np.clip(ys / max(hy, 1), 0, 1)
    col = np.zeros((H, 3), np.float32)
    for c in range(3):
        col[:, c] = np.interp(u, [a for a, _ in st], [hx(b)[c] for _, b in st])
    return np.repeat(col[:, None, :], W, 1).astype(np.uint8)

def blend_sky(a, b, t, hy):
    if t <= 0: return Image.fromarray(sky_grad(a, hy))
    if t >= 1: return Image.fromarray(sky_grad(b, hy))
    return Image.blend(Image.fromarray(sky_grad(a, hy)), Image.fromarray(sky_grad(b, hy)), t)

@functools.lru_cache(maxsize=8)
def cloud_tex(seed, warm):
    """Long horizontal cloud streaks, quarter res RGBA, 2x wide for scrolling."""
    rng = np.random.default_rng(seed); w, h = W // 2, H // 4
    im = Image.new('L', (w * 2, h), 0); d = ImageDraw.Draw(im)
    for _ in range(70):
        y = rng.uniform(0, h * .62); x = rng.uniform(0, w * 2); L = rng.uniform(60, 260); th = rng.uniform(2, 9)
        d.ellipse([x, y, x + L, y + th], fill=int(rng.uniform(60, 170)))
        d.ellipse([x - w * 2, y, x - w * 2 + L, y + th], fill=int(rng.uniform(60, 170)))
    im = im.filter(ImageFilter.GaussianBlur(3))
    return im

def draw_clouds(img, cam, t, seed=1, col=(255, 200, 140), alpha=0.55, speed=6, hy=1100):
    a = cloud_tex(seed, 0); w2 = a.width // 2
    off = int((t * speed) % w2)
    crop = a.crop((off, 0, off + w2, a.height)).resize((W, int(H * .5)), Image.BILINEAR)
    m = crop.point(lambda v: int(v * alpha))
    top = int(hy - H * .5 + 40)
    layer = Image.new('RGB', (W, crop.height), col)
    img.paste(layer, (0, top), m)

def draw_sun(img, x, y, r, col=(255, 236, 190), glow=(255, 150, 70), ga=0.9):
    """Sun disc + glow (quarter res glow)."""
    q = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(q)
    d.ellipse([x / 4 - r * .9, y / 4 - r * .9, x / 4 + r * .9, y / 4 + r * .9], fill=255)
    q = q.filter(ImageFilter.GaussianBlur(r * .55)).resize((W, H), Image.BILINEAR)
    img.paste(Image.new('RGB', (W, H), glow), (0, 0), q.point(lambda v: int(v * ga)))
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def ridge(seed, base, amp, cam, p, hy, col, img, rough=1.0):
    """Distant hill silhouette."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 4); fr = np.array([.0021, .0047, .011, .023]) * rough; am = np.array([1, .45, .2, .08]) * amp
    pts = []
    for sx in range(-40, W + 41, 12):
        wx = (sx - W / 2) / cam.k(p) + (cam.fx - W / 2) * p + W / 2
        yy = hy - base - float(np.sum(am * (0.5 + 0.5 * np.sin(fr * wx * 1.0 + ph))))
        _, sy = cam.pt(wx, yy, p)
        pts.append((sx, sy))
    pts += [(W + 40, H + 10), (-40, H + 10)]
    ImageDraw.Draw(img).polygon(pts, fill=col)

def ground(img, cam, hy, col=INK, haze=(120, 50, 30), p=1.0):
    _, sy = cam.pt(0, hy, p)
    d = ImageDraw.Draw(img); d.rectangle([0, sy, W, H], fill=col)
    # horizon haze band
    band = Image.new('L', (1, 64), 0)
    for i in range(64): band.putpixel((0, i), int(150 * (1 - abs(i - 22) / 42) ** 2 if abs(i - 22) < 42 else 0))
    band = band.resize((W, 160), Image.BILINEAR)
    img.paste(Image.new('RGB', (W, 160), haze), (0, int(sy - 60)), band)

# ------------------------------------------------------------------ post
def god_rays(img, mask_occ, sx, sy, strength=0.55, col=(255, 170, 90), steps=7):
    """Radial blur of the bright sky toward the sun, occluded by silhouettes (quarter res)."""
    q = img.resize((W // 4, H // 4), Image.BILINEAR).convert('L')
    q = q.point(lambda v: max(0, v - 150) * 2)
    if mask_occ is not None:
        mo = mask_occ.resize((W // 4, H // 4), Image.BILINEAR)
        q = ImageChops.multiply(q, ImageChops.invert(mo))
    acc = np.asarray(q, np.float32); cur = q; cx, cy = sx / 4, sy / 4
    tot = acc.copy()
    for i in range(1, steps + 1):
        sc = 1 + 0.07 * i
        w2, h2 = int(W / 4 * sc), int(H / 4 * sc)
        z = q.resize((w2, h2), Image.BILINEAR)
        ox, oy = int(cx * sc - cx), int(cy * sc - cy)
        z = z.crop((ox, oy, ox + W // 4, oy + H // 4))
        tot += np.asarray(z, np.float32) * (1 - i / (steps + 2))
    tot = np.clip(tot / steps * strength * 1.6, 0, 255).astype(np.uint8)
    m = Image.fromarray(tot).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR)
    return ImageChops.add(img, ImageChops.multiply(Image.new('RGB', (W, H), col), Image.merge('RGB', (m, m, m))))

@functools.lru_cache(maxsize=1)
def _vig():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * .75)) ** 2 + ((y - H / 2) / (H * .7)) ** 2)
    return Image.fromarray((np.clip(1 - 0.55 * np.clip(r - .45, 0, 1) ** 1.5, 0, 1) * 255).astype(np.uint8))

_grain = [None]
def _init_grain():
    rng = np.random.default_rng(3)
    _grain[0] = [np.asarray(Image.fromarray((rng.normal(128, 5, (H // 2, W // 2))).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.int16) - 128 for _ in range(6)]

def grain_add(img, fi):
    if _grain[0] is None: _init_grain()
    a = np.asarray(img, np.int16) + _grain[0][fi % 6][..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def vignette(img):
    v = _vig(); return ImageChops.multiply(img, Image.merge('RGB', (v, v, v)))

# ------------------------------------------------------------------ silhouettes
class Sil:
    """A silhouette layer: draw shapes into a mask, then composite with rim light."""
    def __init__(s, sub=False):
        s.m = Image.new('L', (W, H), 0); s.d = ImageDraw.Draw(s.m); s._thin = None if not sub else False; s.acc = []
    def thin(s):
        """Second mask for thin parts (arrow shafts): ink only, no rim."""
        if s._thin is None: s._thin = Sil(sub=True)
        return s._thin
    def poly(s, pts, v=255): s.d.polygon([tuple(p) for p in pts], fill=v)
    def line(s, pts, w, v=255):
        s.d.line([tuple(p) for p in pts], fill=v, width=max(1, int(w)), joint='curve')
        r = w / 2
        for p in (pts[0], pts[-1]): s.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=v)
    def circ(s, c, r, v=255): s.d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=v)
    def comp(s, img, light=(1, 0), rim=(255, 214, 150), rw=5, ra=1.0, ink=INK, halo=None):
        """Ink fill + rim light on the edge that faces the light direction (dx,dy unit)."""
        m = s.m
        img.paste(Image.new('RGB', (W, H), ink), (0, 0), m)
        if s._thin: img.paste(Image.new('RGB', (W, H), ink), (0, 0), s._thin.m)
        if s.acc:  # character colour accents with a soft glow: ('line', pts, w, col) / ('poly', pts, 0, col) / ('dot', (c, r), 0, col)
            d = ImageDraw.Draw(img)
            for col in set(a[3] for a in s.acc):
                gm = Image.new('L', (W // 4, H // 4), 0); gd = ImageDraw.Draw(gm)
                for kind, pts, w, c in s.acc:
                    if c != col: continue
                    if kind == 'line': gd.line([(x / 4, y / 4) for x, y in pts], fill=255, width=max(2, int(w / 2)))
                    elif kind == 'poly': gd.polygon([(x / 4, y / 4) for x, y in pts], fill=255)
                    else: (cx, cy), r = pts; gd.ellipse([cx / 4 - r / 2, cy / 4 - r / 2, cx / 4 + r / 2, cy / 4 + r / 2], fill=255)
                gm = gm.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
                img.paste(Image.new('RGB', (W, H), col), (0, 0), gm.point(lambda v: int(v * .45)))
            for kind, pts, w, c in s.acc:
                if kind == 'line': d.line(pts, fill=c, width=max(2, int(w)), joint='curve')
                elif kind == 'poly': d.polygon(pts, fill=c)
                else: (cx, cy), r = pts; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        if ra > 0:
            lx, ly = light[0], max(-1.0, min(.35, light[1])); n = math.hypot(lx, ly) or 1
            dx, dy = int(round(lx / n * rw)), int(round(ly / n * rw))
            sh = ImageChops.offset(m, -dx, -dy)
            r = ImageChops.subtract(m, sh).filter(ImageFilter.GaussianBlur(1.6))
            if ra != 1: r = r.point(lambda v: int(v * ra))
            img.paste(Image.new('RGB', (W, H), rim), (0, 0), r)
        return img

def chaikin(pts, n=2, closed=True):
    P = np.array(pts, np.float32)
    for _ in range(n):
        Q = []
        L = len(P)
        for i in range(L if closed else L - 1):
            a, b = P[i], P[(i + 1) % L]
            Q += [a * .75 + b * .25, a * .25 + b * .75]
        P = np.array(Q)
    return P

def rot2(p, a):
    c, s_ = math.cos(a), math.sin(a); return (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c)

def taper(sil, p1, p2, r1, r2):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]; L = math.hypot(dx, dy) or 1e-3
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    sil.poly([(p1[0] + nx * r1, p1[1] + ny * r1), (p2[0] + nx * r2, p2[1] + ny * r2), (p2[0] - nx * r2, p2[1] - ny * r2), (p1[0] - nx * r1, p1[1] - ny * r1)])
    sil.circ(p1, r1); sil.circ(p2, r2)

def arrow(sil, a, b, w=4, head=True, fletch=True):
    sil.line([a, b], w)
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    hl = w * 6
    if head:
        sil.poly([(b[0] + ux * hl, b[1] + uy * hl), (b[0] - uy * w * 2.2, b[1] + ux * w * 2.2), (b[0] + uy * w * 2.2, b[1] - ux * w * 2.2)])
    if fletch:
        for sg in (-1, 1):
            sil.poly([(a[0] + ux * w * 6, a[1] + uy * w * 6), (a[0] - uy * w * 2.6 * sg - ux * w, a[1] + ux * w * 2.6 * sg - uy * w), (a[0], a[1])])

# ------------------------------------------------------------------ captions
@functools.lru_cache(maxsize=16)
def font(path, size): return ImageFont.truetype(path, size)

def text_layer(txt, size, fill=CREAM, stroke=INK, sw=8, path=FONT_CAP, track=0, gold_idx=(), gold=GOLD):
    """Render a line to RGBA; gold_idx = word indexes in gold."""
    f = font(path, int(size)); words = txt.split(' ')
    sp = f.getlength(' ')
    widths = [f.getlength(w) + track * len(w) for w in words]
    tw = int(sum(widths) + sp * (len(words) - 1)) + sw * 2 + 8
    asc, desc = f.getmetrics(); th = asc + desc + sw * 2 + 8
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = sw + 4
    for i, w in enumerate(words):
        c = gold if i in gold_idx else fill
        if track:
            for ch in w:
                d.text((x, sw + 4), ch, font=f, fill=c, stroke_width=sw, stroke_fill=stroke); x += f.getlength(ch) + track
        else:
            d.text((x, sw + 4), w, font=f, fill=c, stroke_width=sw, stroke_fill=stroke); x += f.getlength(w)
        x += sp
    return im

def paste_center(img, layer, cx, cy, scale=1.0, alpha=1.0, rot=0):
    L = layer
    if scale != 1.0: L = L.resize((max(1, int(L.width * scale)), max(1, int(L.height * scale))), Image.BICUBIC)
    if rot: L = L.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: a = L.split()[3].point(lambda v: int(v * alpha)); L = L.copy(); L.putalpha(a)
    img.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)

def caption_chunks(timeline, keys):
    """2-3 word chunks; break on punctuation / gaps / 3 words."""
    chunks = []
    for ln in timeline['lines']:
        cur = []
        for i, w in enumerate(ln['words']):
            cur.append(w)
            nxt = ln['words'][i + 1] if i + 1 < len(ln['words']) else None
            punct = w['w'][-1] in ',.!?:"।'
            gap = nxt is not None and nxt['s'] - w['e'] > 0.28
            if punct or gap or len(cur) >= 3 or nxt is None:
                txt = ' '.join(x['w'].strip('",.!?:।').upper() for x in cur)
                gi = tuple(j for j, x in enumerate(cur) if x['w'].strip('",.!?:।').lower() in keys)
                chunks.append(dict(t0=cur[0]['s'], t1=(nxt['s'] if nxt is not None else cur[-1]['e'] + 0.5), txt=txt, gold=gi))
                cur = []
    for a, b in zip(chunks, chunks[1:]):  # hold until the next chunk, max 0.6 s after speech
        a['t1'] = min(b['t0'], a['t1'] + 0.0)
    return chunks
