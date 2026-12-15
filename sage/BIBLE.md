# Sage World: story and continuity bible (Mahabharata)

The rules every Sage Says Short follows. Check every cut against them before rendering.

## 1. Screen direction (never broken)
- **Kauravas face right (f = +1). Pandavas face left (f = -1).** An attack from the Pandava side comes in from the right of the frame, and the Kaurava side fires to the right.
- A character keeps their side for the whole video. To show both sides at once, put them on opposite halves of the frame, facing each other.
- Neutral figures (Drona teaching both sides, a sage, Ganga) still face the way their faction does; Drona fights for the Kauravas.
- Bhishma on the bed of arrows always has his **head to the left** and his face up.
- Rare exception: a deliberate reverse (a retreat, a betrayal) is called out in the script with "REVERSE" so it reads as a choice.

## 2. Who can share a frame and a chariot
| Chariot | Warrior (back) | Driver (front) | Banner |
|---|---|---|---|
| Arjuna | Arjuna | Krishna | gold monkey (Kapidhvaja) |
| Bhishma | Bhishma | his charioteer (generic soldier) | white palm tree (Talaketu) |
| Karna | Karna | Shalya (from day 17) | gold elephant rope |
| Duryodhana | Duryodhana | generic soldier | red cobra |
| Yudhishthira | Yudhishthira | generic soldier | silver moon |
| Bhima | Bhima | Vishoka | orange lion |
| Drona | Drona | generic soldier | saffron water-pot (kamandalu) |

- One chariot per hero. Two named warriors are never on the same chariot. **Exception:** Shikhandi rides at the front of Arjuna's chariot on day 10 of the Bhishma story (so it's Krishna driving, Shikhandi in front and Arjuna behind).
- Bhishma is never on a Pandava chariot, and no Pandava rides with a Kaurava.
- Krishna never fights. He drives, advises, blesses, blows the conch, and once raises the chakra.

## 3. Character identity (one look, every video)
Each character is one ink silhouette with one colour accent. Never change their colour, crown or weapon between videos.

| Character | Silhouette | Accent | Weapon |
|---|---|---|---|
| Bhishma | three-point crown, long beard, long hair, tall | cream beard | bow |
| Drona | brahmin topknot, long beard | saffron sacred thread | bow |
| Karna | crown, mustache, earrings, strong | gold chest armour + earrings | bow |
| Duryodhana | tall crown, trimmed beard, strong | red crown band | mace (gold head) |
| Yudhishthira | crown, short beard | silver crown band | spear |
| Bhima | head band, curly hair, huge build | orange mace head | mace |
| Arjuna | crown, clean-shaven, young | glowing gold bow (Gandiva) | bow |
| Krishna | crown with a peacock feather, long hair | teal feather eye; gold chakra | chakra (rarely shown) |
| Abhimanyu | head band, smaller, no beard | gold sword | sword |
| Shikhandi | topknot, long hair | red sash | sword |
| Soldiers | helmet with a spike | none | spear |

- Name tags (Anton, the accent colour) appear the first time two named characters share a frame.
- Keep a scarf or sash hanging down the back. A horizontal streamer reads as an arrow pointing backward.

## 4. Motion rules (what "clean" means here)
- Arms: + is forward, - is backward. An aimed bow arm is +90. Run `examples/cast_sheet.py` after any rig change.
- Bows: belly toward the target, string toward the archer, arrows fly out the front.
- Walks use `poses.walk()`: the stance foot stays planted. Never slide a figure across the ground without a walk.
- Every standing character breathes (`poses.idle`). Nobody is a frozen statue.
- Moves go through keyframed clips with easing: anticipation → action (snap) → settle. Crowds kneel in a cascade, never all at once and never as a shuffle.
- Fast moves (sword, mace, chariots, storms) get motion blur (`mb=True`).

## 5. World rules
- The sky tells the time of the story: `day` (gold), `blood` (battle), `dusk` (endings and death), `night` (camp, secrets), `dawn` (new beginnings). Within one scene the sun stays where it is.
- Kurukshetra is open plain with low hills. Hastinapura is the palace set. The Pandavas' exile is the forest set. The Ganga is the river set.
- Count days on screen in Cinzel (DAY 10), never in captions alone.

## 6. Hook and structure (every Short)
1. Frame 0 is the most iconic image, already moving. No title, date or "Part 1".
2. Line 1 is a 6–9-word contradiction, starting by 0.15 s. A turn and a boom land by 2.5 s.
3. Name the hero on a title slam after the hook.
4. Cut every 1.5–2.5 s, with a punch-in on every gold keyword, whip pans on action cuts, and a trident wipe on chapter turns only.
5. Plan one dead silence right before the key line.
6. The last line answers the hook, and the last frame equals frame 0.

## 7. Facts
- Check every claim against the critical edition (or a well-known translation) before voicing. Put sources in the film's FACTS.md.
- If the epic is ambiguous, say "the epic says" or "according to legend".
