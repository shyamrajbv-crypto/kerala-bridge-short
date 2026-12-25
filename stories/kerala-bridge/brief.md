# Camera test · Bridge collapse (`collapse`)

The hardest shot in `kerala-bridge` runs **10.800 seconds (324 frames @ 30 fps)** without a cut, from `"Rajan shouts"` through `"drum-first."`. It tests dynamic bridge bounce, leaping brass drums, a snapping catenary rope with recoiling physics, collapsing planks, splash spray plumes, fast shutter motion blur, warm Kerala rim lighting, and crisp framing of Rajan's stunned face at the end.

**Start** medium-low on the swaying wooden suspension bridge framing Rajan in crisp white-and-gold leading his drum squad beneath swaying brass lanterns and coconut palms. **Follow** Rajan's yell, drop to the leaping drums, whip up to the snapping pylon cable, race back down with the hinged deck, and **finish** low above the emerald river watching Rajan and the brass drums splash down in a wall of spray. Keep Rajan's gold-trimmed outfit and shocked face readable throughout.

| Cue | Narration | Scene (`audio_start = 35.0`) | Frame (@30 fps) | Picture & Camera Move |
| --- | ---: | ---: | ---: | --- |
| Start | 35.000 s | 0.000 s | 0 | Low 3/4 view down the swaying deck; Rajan centered with 3-person squad, lanterns swinging, coconut palms and tiled roofs flanking the river. |
| `"Louder!"` | 36.270 s | 1.270 s | 38 | Push in tighter and slightly lower as Rajan raises both arms and yells; deck heave increases with subtle Dutch bank (`-3°` → `+3°`). |
| `"leaping"` | 38.343 s | 3.343 s | 100 | Tilt/track slightly down as the brass *chenda* drums visibly hop off the vibrating planks in rhythm. |
| `"Crack!"` | 39.573 s | 4.573 s | 137 | Whip-pan toward the right-front pylon anchor where the hemp cable snaps with flying splinters (`slab`) and a bright glint flash. (`rush` shutter window) |
| `"snaps sky-high"` | 40.556 s | 5.556 s | 167 | Follow the broken rope lashing upward against the golden sky before sweeping back down over the span. (`fast` shutter window) |
| `"drop"` | 42.431 s | 7.431 s | 223 | Drop downward beside the hinged mid-span planks plunging straight toward the emerald water. |
| `"emerald"` | 42.927 s | 7.927 s | 238 | River surface fills lower half; sagging cables overhead frame the falling squad. |
| `"splashes"` | 44.325 s | 9.325 s | 280 | Settle just above river level as massive white spray/powder plumes erupt around bobbing brass drums and Rajan's wide-eyed head. |
| End / Cut | 45.800 s | 10.800 s | 324 | Clean wide-ish comic punchline frame holding soaked Rajan + bobbing drum under the collapsed bridge before cutting to `"Wait, what?"`. |

## One Visible Test for Success
At **39.6–41.8 s** (frames 137–204) the snapping anchor cable is clearly broken and whipping upward with zero clipping through the pylon or camera, and by **44.5–45.8 s** (frames 285–324) both **Rajan's shocked face** and at least **one bobbing brass drum** are clearly readable above the emerald water splash.

## Technical Checks (`python -m engine check`)
- **Head:** bare skull width/height ratio inside each actor's `band` (`Rajan`: `1.03–1.11`).
- **Rim:** warm golden dawn rim edge ≥ 20% brighter than adjacent cheek (critical on warm brown skin tones!).
- **Feet:** planted feet during the marching bridge beat stay `< 2 px` drift against the moving deck surface (or solid anchor stand during static pre-drop frames; we'll verify exact numbers!).
- **Camera:** smooth Gaussian spline (`sd=.18`), zero jerk spikes > 5% of peak and zero rotation steps > 0.1° per frame across all 324 frames.
- **Note on voice clock:** Audio is locked from `make_voice.py` (`en-US-AndrewMultilingualNeural`, `+26%`, 198 words, `0.079s -> 69.365s`). Do not alter `voice.mp3` or `words.json`.
