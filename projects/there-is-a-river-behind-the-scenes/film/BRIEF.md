# There Is a River, Behind the Scenes

Status: storyboard approved 30 December 2026, no changes asked. Motion test made the same day, waiting for Bjorn. `scene/motion.py` draws it, `scene/assemble.py` lays the painting and words over it.

- **Asked for (Bjorn, 30 December 2026):** a behind the scenes of how the film was made, inspired by the Psalm 18 one in this repo
- **Story:** A dry stream bed waits. The painting opens into its world, the world goes back to bare earth, and the river makes it glad again.
- **Length:** 105 seconds (88 at the storyboard), 24 fps like the film (proposed)
- **Shape:** upright, 1080 x 1920, a full-screen Short
- **Kept from the Psalm 18 one:** the painting on black with its credit, the hanging canvas, the world cut to the painter's view, close shots of things forming, the verse shared out through the film, few words and no captions
- **Its own:** the first flood down dry stones; the raw simulation in the dark, coloured by speed; the plants come up after the water, as the verse says
- **Ending:** the film's own last shot with the end of the verse

The frames, times, cameras and notes are in `storyboard/index.html`.

## Claims checked

| Shown | Checked against |
|---|---|
| The first flood is the film's own simulation from an empty bed | `scene/flood.py` is the solver of `sim.py` in the film, saved as it runs |
| Hundreds of thousands of drops | 425,155 in frame 200 of the film |
| Stones: a ball, cut by planes, then weathered | `rock()` in the film's `plants3.py` |
| Painting: oil on canvas, 30 x 48 in, 2025, Psalm 46 | `data.js` of Bjorn's site |

## Missing or guessed

- **The inspiration in Bjorn's own words.** Not written for him; asked 30 December 2026.
- "Watch the painting come to life" is his line from the Psalm 18 one, reused as a proposal. No Hebrew, as he chose there.
- The building of the world is an animation of the finished scene, not a recording of the work.
- In the storyboard the young plants are only scaled down. In the film each must unfold (`grow.py` in the Psalm 18 one).
- `scene/board.py` and `load.py` still point at the cloud folder. Fix before any handoff.

## Changed by Bjorn

- 31 December 2026, after the motion test:
  - no words over the opening; "There is a river" comes with the clear water instead, just before "whose streams shall make glad the city of God,"
  - the painting's card carries its full title, "There is a river whose streams shall make glad the city of God, The holy place of the tabernacle of the Most High", Psalm 46, and bjornbengtsson.com
  - at the end the lens pulls back to the original film's last shot, with its Hebrew, and it sits
  - sound: the stream and nature first, then a quiet instrument. First mix: a soft piano. `sound/score.py`
- Length is now 105 seconds. The painting waits two seconds longer so its title can be read.
- The film's lettering is lifted 215 pixels at the end, clear of YouTube's buttons.
- 31 December 2026, second round: the painting's credit sits below it; the first water really moves; the painting stops near the end with "Get a print at bjornbengtsson.com"; no verse over the shot after it.
