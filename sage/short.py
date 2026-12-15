"""Script-to-Short template. A new Short = narration.json + a list of shots + sound cues.

    from short import *
    S = Short('films/my-short')                     # folder with narration.json
    S.voice()                                       # ElevenLabs George -> voice.wav + timeline.json (cached)
    S.shot('His', my_hook_fn)                       # a shot starts on a word (or a time in seconds)
    S.shot('Bhishma', title_fn, boom=True)          # boom = impact frame + shake + boom sound
    S.shot('ninth', night_fn, wipe=True)            # trident wipe on a chapter turn
    S.shot('arrows', storm_fn, whip=True)           # whip pan into it
    S.render(); S.score(cues_fn); S.master()        # -> out/final.mp4

A shot function is fn(t, T) -> (img, extras): t local time, T shot length.
extras: sil (the Sil, for rays/impact frames), rays=((x, y), strength), emb=embers amount, mb=True (motion blur), freeze=True.
"""
import os, sys, json, math, base64, subprocess, urllib.request, uuid, wave
from multiprocessing import Pool
import numpy as np
from core import *

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_ID = 'JBFqnCBsd6RMkjVDRZzb'   # ElevenLabs "George", the house narrator
WM_PATH = '/mnt/project-files/branding/sage-watermark-white-256.png'
EMB = np.random.default_rng(11).random((200, 5))

def embers(img, t, n=90, col=EMBER, area=(0, 300, W, H), wind=40):
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = area
    for i in range(min(n, 200)):
        a, b, c, e, g = EMB[i]; life = 3 + 4 * c; ph = (t / life + a) % 1
        x = x0 + (b * (x1 - x0) + wind * ph * life + 18 * math.sin(t * (1 + e) + i)) % (x1 - x0)
        y = y1 - ph * (y1 - y0); r = 1.5 + 3.5 * e * e
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix((40, 20, 10), col, math.sin(ph * math.pi) * (.5 + .5 * g)))

def trident(img, x):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 6, 0, x + 6, H], fill=GOLD)
    q = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(q).rectangle([x / 4 - 3, 0, x / 4 + 3, H // 4], fill=255)
    img.paste(Image.new('RGB', (W, H), (255, 170, 70)), (0, 0), q.filter(ImageFilter.GaussianBlur(8)).resize((W, H)))
    cy = 520
    for dx in (-60, 0, 60):
        top = cy - (110 if dx == 0 else 80)
        d.line([(x + dx, cy), (x + dx, top)], fill=GOLD, width=12)
        d.polygon([(x + dx - 16, top + 6), (x + dx + 16, top + 6), (x + dx, top - 34)], fill=GOLD)
    d.line([(x - 60, cy), (x + 60, cy)], fill=GOLD, width=12)
    d.arc([x - 60, cy - 50, x + 60, cy + 40], 0, 180, fill=GOLD, width=10)

def kick(tg, times, d=.18):
    v = 0
    for p in times:
        dt = tg - p
        if 0 <= dt < 1: v = max(v, dt / .05 if dt < .05 else math.exp(-(dt - .05) / d))
    return v

class Short:
    def __init__(s, folder, dur=None, keys=(), cap_y=1430, lang=None, cap_font=None, voice_id=VOICE_ID, stability=.5):
        s.dir = os.path.abspath(folder); s.shots = []; s.booms = []; s.whips = []; s.wipes = set()
        s.keys = set(k.lower() for k in keys); s.cap_y = cap_y; s.dur = dur; s.tl = None
        s.stability = stability; s.lang = lang; s.cap_font = cap_font or FONT_CAP; s.voice_id = voice_id
        os.makedirs(os.path.join(s.dir, 'voice'), exist_ok=True)
        if os.path.exists(s.p('timeline.json')): s._load()
    def p(s, *a): return os.path.join(s.dir, *a)

    # ---------------- voice
    def voice(s, max_gap=.7, keep=.5, keep_ids=None):
        """Generate every narration line once (cached), check it with Scribe, assemble voice.wav + timeline.json."""
        lines = json.load(open(s.p('narration.json'))); K = os.environ['Eleven_Labs_API']
        for L in lines:
            mp3 = s.p('voice', L['id'] + '.mp3')
            if not os.path.exists(mp3):
                req = {"text": L['text'], "model_id": "eleven_v3", "voice_settings": {"stability": s.stability, "similarity_boost": .75}}
                if s.lang: req['language_code'] = s.lang
                body = json.dumps(req).encode()
                r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{s.voice_id}?output_format=mp3_44100_128', data=body,
                                           headers={'xi-api-key': K, 'Content-Type': 'application/json'})
                open(mp3, 'wb').write(urllib.request.urlopen(r, timeout=120).read())
            wj = mp3.replace('.mp3', '.words.json')
            if not os.path.exists(wj):
                b = uuid.uuid4().hex
                body = (f'--{b}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() + open(mp3, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
                r = json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=body,
                                                     headers={'xi-api-key': K, 'Content-Type': f'multipart/form-data; boundary={b}'}), timeout=120))
                json.dump([x for x in r['words'] if x['type'] == 'word'], open(wj, 'w'))
                print(L['id'], 'heard:', r['text'])
        SR = 48000; t = .08; out = []; track = np.zeros(SR * 600, np.float32)
        for L in lines:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', s.p('voice', L['id'] + '.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
            a = np.frombuffer(raw, np.float32).copy(); w = json.load(open(s.p('voice', L['id'] + '.words.json')))
            pieces = [[w[0]]]
            for p_, q in zip(w, w[1:]):
                (pieces.append([q]) if q['start'] - p_['end'] > max_gap else pieces[-1].append(q))
            words = []; cur = t
            for i, pc in enumerate(pieces):
                s0 = max(0, pc[0]['start'] - .06); s1 = pc[-1]['end'] + (.12 if i == len(pieces) - 1 else .08)
                seg = a[int(s0 * SR):int(s1 * SR)].copy(); n = len(seg); f = int(.015 * SR)
                seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
                track[int(cur * SR):int(cur * SR) + n] += seg
                words += [{'w': x['text'], 's': round(x['start'] - s0 + cur, 3), 'e': round(x['end'] - s0 + cur, 3)} for x in pc]
                cur += n / SR
                if i < len(pieces) - 1: cur += (keep_ids or {}).get(L['id'], keep)
            out.append({'id': L['id'], 'at': round(t, 3), 'end': round(cur, 3), 'words': words})
            t = cur + L.get('gap', .3)
        track = track[:int((t + .1) * SR)]
        with wave.open(s.p('voice.wav'), 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(track, -1, 1) * 32767).astype('<i2').tobytes())
        json.dump({'dur': round(t, 3), 'lines': out}, open(s.p('timeline.json'), 'w'), indent=1)
        s._load()
    def _load(s):
        s.tl = json.load(open(s.p('timeline.json')))
        if s.dur is None: s.dur = round(s.tl['dur'] + 1.2, 2)
    def at(s, word, n=0):
        """Time a word starts (n-th occurrence). Shots and sound cues anchor to words, not seconds."""
        if isinstance(word, (int, float)): return float(word)
        hits = [w['s'] for L in s.tl['lines'] for w in L['words'] if w['w'].strip('",.!?:;।…').lower() == word.lower()]
        return hits[n]

    # ---------------- shots
    def shot(s, start, fn, boom=False, whip=False, wipe=False, n=0):
        t0 = 0.0 if not s.shots else s.at(start, n)
        s.shots.append((t0, fn))
        if boom: s.booms.append(t0)
        if whip: s.whips.append(t0)
        if wipe: s.wipes.add(len(s.shots) - 1)
    def _idx(s, tg):
        for i in range(len(s.shots) - 1, -1, -1):
            if tg >= s.shots[i][0]: return i
        return 0
    def _render(s, i, tg):
        st = s.shots[i][0]; en = s.shots[i + 1][0] if i + 1 < len(s.shots) else s.dur
        return s.shots[i][1](tg - st, en - st)
    def frame(s, fi):
        tg = fi / FPS; i = s._idx(tg)
        if not hasattr(s, 'chunks'):
            s.chunks = caption_chunks(s.tl, s.keys) if s.tl else []
            s.punch = sorted(set([c['t0'] for c in s.chunks if c['gold']] + s.booms))
            wm = Image.open(WM_PATH).convert('RGBA').resize((120, 120), Image.LANCZOS); wm.putalpha(wm.split()[3].point(lambda v: int(v * .78))); s.wm = wm
        img, ex = s._render(i, tg)
        if ex.get('mb'):
            img2, _ = s._render(i, max(s.shots[i][0], tg - .5 / FPS)); img = Image.blend(img, img2, .5)
        sil = ex.get('sil')
        if ex.get('rays') and ex['rays'][0] and ex['rays'][1] > .02:
            occ = None if not sil else (sil.m if not sil._thin else ImageChops.lighter(sil.m, sil._thin.m))
            img = god_rays(img, occ, ex['rays'][0][0], ex['rays'][0][1], ex['rays'][1])
        if ex.get('emb'): embers(img, tg if not ex.get('freeze') else s.shots[i][0], int(90 * ex['emb']), area=ex.get('emb_area', (0, 300, W, H)))
        if i in s.wipes and tg - s.shots[i][0] < .3:
            prev, _ = s._render(i - 1, s.shots[i][0] - 1 / FPS)
            x = int(lerp(-80, W + 80, eout((tg - s.shots[i][0]) / .3)))
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([min(max(x, 0), W), 0, W, H], fill=255)
            img = Image.composite(prev, img, m); trident(img, x)
        for b in s.booms:
            if 0 <= tg - b < 2 / FPS and sil:
                imp = Image.new('RGB', (W, H), CREAM); imp.paste(Image.new('RGB', (W, H), INK), (0, 0), sil.m)
                if sil._thin: imp.paste(Image.new('RGB', (W, H), INK), (0, 0), sil._thin.m)
                img = imp
        z = 1 + .055 * kick(tg, s.punch); sh = 22 * kick(tg, s.booms, .12)
        if z > 1.001 or sh > .5:
            cw, ch = W / z, H / z; x0 = (W - cw) / 2 + math.sin(tg * 91) * sh; y0 = (H - ch) / 2 + math.cos(tg * 77) * sh
            img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        for c in s.whips:
            if c - .1 <= tg < c + .1:
                u = (tg - (c - .1)) / .2; amt = 1 - abs(u - .5) * 2
                img = ImageChops.offset(img, int((u - .5) * -900), 0)
                img = Image.blend(img, img.resize((W // 24, H), Image.BILINEAR).resize((W, H), Image.BILINEAR), .25 + .7 * amt)
        img = vignette(img)
        act = [c for c in s.chunks if c['t0'] - .03 <= tg < c['t1']][-1:]
        for c in act:
            L = text_layer(c['txt'], (118 if c['t0'] < 3.6 else 96) * (.9 if s.cap_font != FONT_CAP else 1), CREAM, INK, 9, s.cap_font, gold_idx=c['gold'])
            paste_center(img, L, W / 2, s.cap_y, .82 + .18 * eback((tg - c['t0'] + .03) / .14, 2.0))
        img.paste(s.wm, (W - 150, 150), s.wm)
        return grain_add(img, fi)

    # ---------------- output
    def _work(s, args):
        a, b, step = args; os.makedirs(s.p('frames'), exist_ok=True)
        for fi in range(a, b, step):
            f = s.p('frames', f'{fi:05d}.jpg')
            if not os.path.exists(f): s.frame(fi).save(f, quality=92)
    def render(s, procs=4, frames=None):
        global _S
        n = frames or int(s.dur * FPS); _S = s
        import multiprocessing as mp
        with mp.get_context('fork').Pool(procs) as pool: pool.map(_work, [(w, n, procs) for w in range(procs)])
    def stills(s, times, path):
        ims = [s.frame(int(t * FPS)).resize((270, 480)) for t in times]; cols = min(8, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (270 * cols, 480 * rows))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(path, quality=85)
    def score(s, cues):
        """cues(bus, S) places sound with S.at('word'); the voice is ducked under automatically."""
        import sfx
        bus = sfx.Bus(s.dur); bus.add(sfx.wind(s.dur) * .10, 0)
        for c in s.whips + [x for x, _ in s.shots[1:]]: bus.add(sfx.whoosh(.4), c - .22, .14)
        for b in s.booms: bus.add(sfx.boom(), b, 1.0)
        cues(bus, s)
        bus.write(s.p('mix.wav'), s.p('voice.wav') if os.path.exists(s.p('voice.wav')) else None)
    def master(s, name='final.mp4'):
        os.makedirs(s.p('out'), exist_ok=True)
        J = subprocess.run(['ffmpeg', '-hide_banner', '-i', s.p('mix.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        d = json.loads(J[J.rindex('{'):J.rindex('}') + 1])
        af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', s.p('frames', '%05d.jpg'), '-i', s.p('mix.wav'), '-af', af, '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(s.dur),
                        '-movflags', '+faststart', s.p('out', name)], check=True)
        return s.p('out', name)

_S = None
def _work(args): _S._work(args)
