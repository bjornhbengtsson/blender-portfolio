# There Is a River, Behind the Scenes

Status: storyboard approved 30 December 2026, no changes asked. Motion test made the same day, waiting for Bjorn. `scene/motion.py` draws it, `scene/assemble.py` lays the painting and words over it.

- **Asked for (Bjorn, 30 December 2026):** a behind the scenes of how the film was made, inspired by the Psalm 18 one in this repo
- **Story:** A dry stream bed waits. The painting opens into its world, the world goes back to bare earth, and the river makes it glad again.
- **Length:** 88 seconds, 24 fps like the film (proposed)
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
- Sound: not started. The film's own stream, with quiet music if Bjorn wants it.
- `scene/board.py` and `load.py` still point at the cloud folder. Fix before any handoff.

## Changed by Bjorn

- 31 December 2026, after the motion test: no words over the opening. The painting's title at 8 s now says "There Is a River" first.
