# Break Step! (Kerala River Bridge)

**Story ID:** `kerala-bridge`  
**Target length:** ~55–62 seconds (~195 words)  
**Setting:** Lush Kerala monsoon-green river valley at golden dawn — terracotta-tiled roofs, *chayakada* tea shop, swaying coconut palms, emerald backwater river, two twin hanging rope-and-timber suspension bridges, glowing brass lanterns.

## Eight-Beat Structure

| Beat | Narration window | Picture & Action | Line |
| --- | --- | --- | --- |
| 1 · Hook (0–3 s) | Crazy-but-smart action | Low wide shot on Kunju's wooden suspension bridge. Kunju blows a brass whistle while villagers hop, lean, and wobble awkwardly across the planks like ducks. | "Every festival morning, bridge-keeper Kunju blows his whistle and forces a whole Kerala village to wobble across the river like ducks." |
| 2 · Stakes | "You see," + stakes | High pullback showing the emerald river splitting the two banks: the steaming tea shop & village on the left, the sunlit terracotta temple gate on the right, and two parallel suspension bridges connecting them. | "You see, whichever troupe reaches the temple first wins the fair, and the river only has two rope bridges." |
| 3 · Doubter | Joke line | Cut to the *chayakada* veranda. Tea-shop uncle pours steaming tea and chuckles with a raised brow beside stacked coconuts. | "The tea-shop uncle laughs: 'Next you'll make the coconuts hop!'" |
| 4 · Rival | Smarter-looking choice | Dramatic reveal of Rajan's twin bridge. Rajan leads a neat row of villagers in crisp cream-and-gold *mundu* outfits, marching in razor-sharp unison. Crowd turns away from Kunju and runs to watch Rajan. | "Then flashy Rajan arrives in spotless white and gold, marching his squad across the twin bridge in crisp lockstep. The crowd immediately ditches Kunju and cheers for Rajan." |
| 5 · Escalation (3 pictures) | Choice feels irreversible | (a) Close-up of sandals slapping the wooden bridge deck in identical rhythm. (b) Hanging ropes vibrate, golden lanterns swing wide sideways, and the bridge dips and rebounds like a hammock. (c) Rajan waves both arms yelling "Louder!" as brass drums hop off the deck. | "Left, right, left, right — every sandal slams the planks at the exact same instant. The ropes shriek. Lanterns whip sideways as the whole deck bounces like a hammock. Rajan shouts, 'Louder!' — and the brass drums start leaping off the boards." |
| 6 · Disaster | Reversal on screen | Fast camera whips to the snapping anchor rope — cable lashes upward with wood splinters and spray! Center span plunges into the emerald river; Rajan's squad splashes down with foam/powder bursts and bobbing brass drums. | "Crack! A cable snaps sky-high, the planks drop into the emerald river, and the squad splashes down drum-first." |
| 7 · Explanation | "Wait, what?" + analogy | Quick cut to a bright, clean Kerala courtyard *oonjal* (wooden rope swing hung from a palm-framed arch): one tiny well-timed push swings it higher each pass; chaotic mistimed pushes halt it dead. Cut to crisp caption badge: `1831 · Broughton Bridge`. | "Wait, what? How did sloppy duck-walking beat perfect marching? Picture pushing a wooden Onam swing: tiny pushes timed to the exact beat launch you sky-high, while messy pushes cancel out. That's resonance — synchronized marching actually collapsed England's Broughton Bridge in 1831, so armies still order 'break step.'" |
| 8 · Callback | Closing laugh | Next golden sunrise on Kunju's bridge. Soaked, humbled Rajan crosses slowly hugging one muddy brass drum, clumsily wobbling out of step past a wooden sign reading `BREAK STEP`. Kunju gives a smug salute. | "Next sunrise, Rajan crosses Kunju's bridge hugging one muddy drum — proudly wobbling like a duck." |

## Cast (`CharacterSpec` colour & rig plan)

All characters use the engine's toon bean rig with `ratio` checked by GPU head-pass, warm rim lighting, and planted-foot checks.

- **Kunju (Bridge-Keeper, hero):** `style="knit"` (modified turban/bandana feel via wrapped teal cloth cap), warm brown skin `#b8764f`, dark teal shirt `#1f6f6a`, cream *mundu* clothes `#fff3d6`, cap `#d97724`, dark hair `#1c1418`, cheek `#d96b62`, `ratio=1.06`, `band=(1.02, 1.10)`, expression `determined` / `smile`.
- **Rajan (Rival Leader):** `style="swept"`, warm tan skin `#c6855c`, crisp cream-white kurta `#faf5ea`, Kasavu gold border clothes `#e4b434`, neat dark hair `#18121a`, cheek `#de7166`, `ratio=1.07`, `band=(1.03, 1.11)`, expression `smile` / `surprised` / `sad`.
- **Tea-Shop Uncle (Doubter):** `style="curl"`, deep brown skin `#a96741`, saffron-check lungi/body `#d96b27`, cream vest/clothes `#fff0ca`, dark hair `#1f171b`, `ratio=1.08`, `band=(1.04, 1.12)`, expression `smile` / `squint`.
- **Marching Troupe / Villagers (4–5 reused extras with unique IDs):** `style="plain"` & `style="swept"` in Kerala festival palettes — cream `#faf5ea`, Kasavu gold `#e6b83a`, emerald `#1d7a4c`, maroon `#8f2535`, peacock blue `#1e628c`, warm browns `#b5744d`–`#9d5e3a`, `ratio=1.06`, `band=(1.02, 1.10)`.

## World (Kerala River Valley, built procedurally in `scene.py`)

- **River & Terrain:** Lush emerald-green hills + curved red-laterite riverbanks via `terrain()` with custom GLSL `paint()` shader hook so hills are tropical green, paths are warm Kerala laterite earth, and water (`k=49`) shimmers deep teal-emerald with animated ripples.
- **Coconut Palms:** Custom procedural palm builder (`lathe` curved ringed trunk + radiating arched frond ribbons + cluster of green coconuts at the crown).
- **Kerala Architecture:** Steep-pitched terracotta Mangalore-tile roofs (`house()` restyled/custom via `paint()` shader or custom builder with overhanging eaves, cream lime-washed walls, dark teak pillars, brass hanging lanterns, and `CHAYAKADA` / `TEMPLE` / `BREAK STEP` painted signs via `signs=(...)`).
- **Twin Suspension Bridges:** Built from `bridge()` + custom tall timber/stone pylons, parabolic catenary rope cables, vertical hangers, wooden deck planks that animate dynamically with sinusoidal resonance bounce in `animate(m, t)`, and a snapping/collapsing hinge on the rival bridge at the exact word `"Crack!"`.
- **Recurring Prop:** The **brass *chenda* / festival drum** — proudly carried into battle, bouncing off the deck in escalation, splashing into the river in Beat 6, and hugged muddy in Beat 8.
- **Lighting:** Warm tropical golden `dawn` / `noon` / `dusk` presets so rim edges pop >20% brighter than cheeks on warm brown skin tones (verified quantitatively by `python -m engine check`).
- **Atmosphere & SFX:** Steaming tea wisps (`smoke`), river splash bursts (`powder` + droplets via `Air.emit`), wooden planks/splinters (`slab`), rhythmic drum/step thumps (`thump`, `step`), rope groan/snap (`crack`, `rumble`), brass whistle/victory (`chime`).

## Fact vs. Fiction Check

### Verified Real Facts
- **1831 Broughton Suspension Bridge collapse (England):** On 12 April 1831, marching soldiers of the 60th Rifle Corps walked in step across the bridge, inducing resonant oscillation that helped snap an anchor bolt and collapse the bridge into the River Irwell.
- **Military "break step" / "route step" order:** Following the collapse, British (and later global) armies adopted the standing order to break step when crossing suspension bridges.
- **Physics of mechanical resonance:** Periodic footfalls matching a bridge's natural frequency reinforce its sway amplitude cycle by cycle; out-of-step footfalls spread energy across random phases and cancel out.

### Invented Comedy Details
- The Kerala river village, twin festival bridges, Kunju, Rajan, the tea-shop uncle, the coconut joke, the bouncing brass drums, and the Onam fair race are original fictional comedy framing around the real physics and history.
- The Onam wooden swing (*oonjal*) is used as an everyday visual analogy for mechanical resonance.
