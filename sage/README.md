# Sage World: The Sage Says reusable Mahabharata world (Ember & Ink)

Free, code-only animation for The Sage Says. Python 3 + Pillow + NumPy + SciPy + ffmpeg. There are no AI images.

| File | What it gives you |
|---|---|
| `core.py` | Sky, sun, hills, ground, clouds, god rays, vignette, grain; `Sil` silhouette masks with rim light, a `thin()` layer for arrow shafts, and colour accents; captions and title text |
| `rig.py` | The cast (`CAST`): 12 characters with parametric profile heads (crowns, beards, topknots, feathers, earrings), builds, weapons and accents; `figure()` draws any of them in any pose; `FACTION_FACING` |
| `poses.py` | Pose library (`P`), keyframed clips with easing (`CLIPS`: shoot, kneel, rise, lower_bow, fall, sword, mace, bless, namaste, point, conch), `pose_at()`, `idle()` breathing, `walk()` with planted feet (and run) |
| `props.py` | Galloping `horse()`, `chariot()` with driver/warrior slots, `banner()` with each hero's emblem, `arrow_volley()` |
| `sets.py` | `battlefield`, `camp_night`, `tent` (shadow play), `palace`, `forest`, `river` |
| `sfx.py` | Boom, dhol, gong, thunk, whoosh, arrow zip, riser, conch, gallop, chariot rumble, sword clash, mace thud, crowd roar, bowstring, wind, crickets, fire, drone, pads; `Bus` places sounds, ducks music under the voice, writes the mix |
| `short.py` | The script-to-Short template: ElevenLabs George voice (cached), Scribe check, pause tightening, word-anchored shots, captions, punch-ins, whips, wipes, impact frames, render with 4 processes, −14 LUFS master |
| `BIBLE.md` | Story and continuity bible: screen direction, chariot pairings, banners, character looks, motion rules, hook rules |
| `examples/cast_sheet.py` | Renders the cast sheet; run it after any rig change |
| `examples/pose_reel.py` | Pose test reel; also the reference for writing shots |

## Making a new Short
1. Make a folder with `narration.json`: `[{"id": "L01", "text": "[intense] His enemies asked him how to kill him.", "gap": 0.15}, ...]`.
2. Write `film.py`, starting from `examples/pose_reel.py`:
   - `S = Short(folder, keys=[...gold keywords...])` and `S.voice()`
   - one function per shot, built from `sets.*`, `figure()`, `pose_at()`, `chariot()` and the rest
   - `S.shot('word', fn, boom=/whip=/wipe=)`, where each shot starts on a word
   - `cues(bus, S)` places sound with `S.at('word')`
3. Check with `S.stills([...])`, then `S.render(); S.score(cues); S.master()`.

Rendering takes about 4–5 min for 45 s at 1080x1920 30 fps on 4 cores. The ElevenLabs key is the env var `Eleven_Labs_API`, and the watermark is read from `/mnt/project-files/branding/`.
