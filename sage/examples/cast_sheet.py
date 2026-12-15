"""Cast sheet: one tile per character with name, faction, accent and notes."""
import sys, os, textwrap; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from rig import *
from poses import P, idle
from props import BANNERS, emblem
POSES = {'bhishma': ('aim', 'bow', 0), 'drona': ('bless', None, 0), 'karna': ('aim', 'bow', 0), 'duryodhana': ('guard', None, 0),
         'yudhishthira': ('namaste', None, 0), 'bhima': ('guard', None, 0), 'arjuna': ('draw', 'bow', 1), 'krishna': ('bless', None, 0),
         'abhimanyu': ('guard', None, 0), 'shikhandi': ('guard', None, 0), 'guard_k': ('guard', None, 0), 'guard_p': ('guard', None, 0)}
keys = ['bhishma', 'drona', 'karna', 'duryodhana', 'guard_k', 'arjuna', 'krishna', 'yudhishthira', 'bhima', 'abhimanyu', 'shikhandi', 'guard_p']
TW, TH = 540, 960
sheet = Image.new('RGB', (TW * 6, TH * 2), INK)
for i, k in enumerate(keys):
    ch = CAST[k]; f = FACTION_FACING[ch.faction]
    img = Image.fromarray(sky_grad('dusk' if ch.faction == 'kaurava' else 'day', 1500)).copy()
    draw_sun(img, 540, 1250, 360); ground(img, Cam(), 1500)
    sil = Sil(); pn, wp, bw = POSES[k]
    pose = dict(P[pn]); pose.pop('bow', None)
    if k == 'krishna': pose['chakra'] = 1
    figure(sil, k, 540, 1500, .95, f, pose, .4, bow=bw if wp == 'bow' else None, weapon='default' if pn not in ('bless', 'namaste') or k == 'krishna' else None)
    sil.comp(img, (-f, -.1), rw=5)
    tile = img.crop((160, 640, 920, 1600)).resize((TW, 682))
    t2 = Image.new('RGB', (TW, TH), (16, 11, 9)); t2.paste(tile, (0, 0))
    paste_center(t2, text_layer(ch.name.upper(), 52, ch.accent or CREAM, INK, 4, FONT_CAP), TW / 2, 735)
    side = 'KAURAVA · FACES RIGHT' if ch.faction == 'kaurava' else 'PANDAVA · FACES LEFT'
    paste_center(t2, text_layer(side, 24, (200, 180, 150), INK, 2, FONT_CAP), TW / 2, 785)
    d = ImageDraw.Draw(t2); fnt = font(FONT_CAP, 24)
    for j, line in enumerate(textwrap.wrap(ch.note, 40)): d.text((30, 815 + j * 30), line, font=fnt, fill=(170, 150, 125))
    sheet.paste(t2, ((i % 6) * TW, (i // 6) * TH))
out = sys.argv[1] if len(sys.argv) > 1 else 'cast-sheet.jpg'
sheet.save(out, quality=90); print(out)
