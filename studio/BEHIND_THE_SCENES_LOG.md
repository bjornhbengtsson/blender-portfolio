# Behind the scenes log

One entry for each video made with [the behind the scenes workflow](../BEHIND_THE_SCENES_WORKFLOW.md), newest first. Write it as the work goes, and only what happened.

Copy this for a new one:

```
## TITLE

- **Status:**
- **Film:** link
- **Video:** link
- **Length and shape:**
- **Inspiration shown:**
- **Making-of steps shown:**
- **3D view:** camera move, and what had to be fixed to look good from outside
- **Music:**
- **Render:** where, seconds per frame, total
- **Bjorn liked:**
- **Bjorn changed:**
- **Next time:**
```

## Paths of Righteousness, Behind the Scenes

- **Status:** cut, picture and sound approved 30 December 2026 ("Love it"); handed to the PC for the final render
- **Film:** [scene](../projects/paths-of-righteousness/film)
- **Brief:** [BRIEF.md](../projects/paths-of-righteousness-behind-the-scenes/film/BRIEF.md)
- **Length and shape:** 69 seconds, 1080 x 1920
- **Learned so far:** a film whose fog is worked out per surface needs no room lights for the outside view: the island hangs in the film's own white sky, and the mountain still wears its painted fog from any side.
- **Growing trees hung with boughs:** when the ground sinks to bare earth, take the boughs away from the top down. Shrinking them all in place leaves a pole in the sky.
- **Music:** one verse of the hymn tune Resignation (public domain), a Psalm 23 hymn, on a quiet harp behind the film's own nature sounds. At .69 s a beat the verse is as long as the film, and its last line starts with the steps of light. The first version, an invented tune, was too loud for him. Look for an old hymn on the same scripture first. `film/sound/score.py`
- **Bjorn changed:** no red line over the mountain; an ant carrying its leaf crosses the ground; the opening scene from the film cut, so it starts on the painting in the first frame; the fog stays and does not lift and return; no canvas floating in the island shots.
- **Stepping back into the film's own scene:** swap the island for the full world only when the lens is at the painter's eye, and keep one clock for wind, cloud and lights across the swap. A puff of fog to hide it flashed instead, because the painted mountain has its own fog and stayed clear.
- **Rough pass in the cloud:** 288 x 512 at 3 samples still costs about 10 seconds a frame, so 8 frames a second is the saving that counts. Blender and the sound script together run out of memory: do one, then the other.
- **Close-ups in an upright frame:** bare ground fills the lower half unless the lens is within about a metre of the thing that forms.

## Hinds' Feet on High Places, Behind the Scenes

- **Status:** brief approved 29 December 2026, final render and score done, approved 30 December 2026
- **Film:** [YouTube](https://youtube.com/shorts/dNuJKTEq8tg), [scene](../projects/deer-at-first-light/film)
- **Brief:** [BRIEF.md](../projects/hinds-feet-on-high-places-behind-the-scenes/film/BRIEF.md)
- **Video:** [in this repo](../projects/hinds-feet-on-high-places-behind-the-scenes/final.mp4), YouTube link to follow
- **Length and shape:** 86 seconds, 1080 x 1920
- **Inspiration shown:** Psalm 18:31-33 and Bjorn's own two lines; the painting is Bjorn's
- **Learned so far:** two of the first on-screen lines were not quite true when checked against the scene code. "Every tree" was only the tall ones, and the canvas colour picks which plant grows, not its shade.
- **3D view:** the hill looked like a brown sheet from outside. Cutting it down to the planted ground made a floating model in the shape of the painter's view, which became the video's best picture. It needed two extra soft lights, or the treetops vanished into the dark.
- **How it is built:** the film's scene script is imported unchanged, and a second script adds the camera, the cut-down hill and the growth. The painting is laid over in 2D afterwards, because Blender's colour view would have changed its colours.
- **Words:** YouTube covers the bottom fifth of a Short, so words sit above that, or at the top.
- **Bjorn changed:** no Hebrew, and no captions explaining the lines of sight or the meadow. The pictures carry the making-of; words are for the psalm.
- **Bjorn asked for close-ups after the motion test:** a world growing from far away was liked but not enough; people want to be down in it. Plan close shots of each thing forming from the start.
- **Growing up close:** scaling a finished plant looks fake near the lens. `scene/grow.py` runs the film's own plant recipes again and remembers where each leaf is attached, so stems rise, leaves unfold and petals open. Rocks show the real steps: a ball, cut by planes, then weathered.
- **Flying between small things:** glide one way past them. Circling each one made the camera whip back in between. Keep other plants away from the lens and from each flower until the camera has gone by.
- **On this PC:** two rough renders at once fit the graphics card; three ran out of memory.
- **Stay in it:** a wide view in the middle of the close flight broke the spell, so it went, and the lines of sight with it. Save the wide view for the end, as the payoff.
- **Black or sky:** Bjorn chose the film's own sky over a black room once the two were shown side by side. Try the backdrop at the look test, before the motion tests.
- **Music:** built from the deer film's score with the same players, horn call and harp line. Each flower has its own voice on the same three notes. First version made while the picture rendered, since music needs no graphics card; Bjorn approved the first version as it was.
- **Final render:** 2,340 frames in about 10 hours on the PC. The USB drive dropped off for a moment at 22:54 and Windows lost some writes; rendering in short runs that can be resumed, then opening every frame afterwards, showed nothing was damaged. Keep a second copy off that drive.
