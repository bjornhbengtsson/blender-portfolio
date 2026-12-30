# Hinds' Feet on High Places, Behind the Scenes

Status: brief approved 29 December 2026; score and finished video approved 30 December 2026.

- **Asked for (Bjorn, 29 December 2026):** a behind the scenes of how the film was made, a 3D view of the world, the inspiration of the Bible verse, and similar music.
- **Story:** A verse became a painting, the painting became a world, and the camera steps back into the painting at the end.
- **Length:** 86 seconds, 30 fps. The approved plan said 60; Bjorn asked for close-up flights through the growing world, which took most of the rest
- **Shape:** upright, 1080 x 1920, a full-screen Short. The painting sits inside it at its own shape, 1080 x 1468, with room for words
- **Reference:** none given
- **Must show:** the verse and why it matters, the real painting, the world from outside the frame, how it was built
- **Ending:** the camera settles where the painter stood, the world becomes the film's last shot, and the verse returns

## The inspiration, from Bjorn, 29 December 2026

> For who is God, except the Lord?
> And who is a rock, except our God?
> It is God who arms me with strength,
> And makes my way perfect.
> He makes my feet like the feet of deer,
> And sets me on my high places.
>
> With Him I have no fear, He leads me
> He will lead me to eternity with Him.

The first six lines are Psalm 18:31-33 (NKJV). The last two are Bjorn's own. On screen the two are kept apart, and only the first carries the reference.

**The painting is by Bjorn Bengtsson**, [bjornbengtsson.com](https://bjornbengtsson.com/). Credit it on screen in beat 2.

## Beats 

| # | Seconds | Picture | Words on screen |
|---|---|---|---|
| 1 | 0 to 8 | Darkness. One hoof is set down on granite. The Hebrew verse appears, and the word for hinds lights up | The verse, then Bjorn's own line on why |
| 2 | 8 to 15 | The real painting, whole, then closer | "It began as a painting" |
| 3 | 15 to 27 | The painting turns into the 3D scene, exactly in line. Then the camera leaves the frame, rises and circles: the whole hillside, open at its edges, like a model on a table | "The world has the shape of the painter's view" | Checked from above: the planted ground is a fan from the painter's eye. A few trees stand just outside the frame, so it does not say "only" |
| Oil on canvas, 30 x 40 in, 2026 | bjornbengtsson.com, 29 December 2026 |
| 4 | 27 to 43 | The world builds itself from bare ground: granite, spires, young firs, thicket, flowers. Lines of sight run from the painter's eye to each tall tree | "The colour on the canvas decides what grows there" |
| 5 | 43 to 51 | The deer: bare form, then coat. He climbs, and each hoof stays planted. Each step sounds one harp note | "Every step is a note" |
| 6 | 51 to 60 | Dawn comes up over the hill. The camera flies back to the painter's eye and the last shot of the film falls into place | The verse |

The storyboard settled these, 29 December 2026: the psalm is spread through the film instead of standing in one block (rock and strength at the opening, feet and high places with the deer, Bjorn's own two lines at the end). Current timing and words are in `scene/film.py` and `scene/words.py`.

Removed by Bjorn at the storyboard, 29 December 2026: the Hebrew, and the two captions over the growing world. That beat has no words. The two lines over the outside view became one, his: "The painting comes to life".

After the first motion test, 29 December 2026, Bjorn asked for: "Watch the painting come to life"; "You enlarged my path under me, / So my feet did not slip." with the bare deer; "The LORD God is my strength; / He makes my feet like the feet of deer, / And sets me on my high places." with his coat; the last two lines removed; and close shots flying around as the rocks form, the trees grow and green, the grass comes up and each flower opens. The credit became "Psalm 18 · Habakkuk 3:19 NKJV", because the strength line is from Habakkuk.

After the second motion test Bjorn asked not to pull back to the whole world after the trees, but to follow the shrubs growing, then go into the grass and flowers. The lines of sight were only seen in that wide view, so they are gone. The whole world shows once after it grows, at the end of the flight.

After the third motion test: with his coat only "The LORD God is my strength" (Habakkuk 3:19). "He makes my feet like the feet of deer, / And sets me on my high places." (Psalm 18) moved to the final scene, above Bjorn's name and website.

Picture approved 29 December 2026, with the last shot's sky behind the whole flight instead of black. The painting's own introduction stays on black.

## Music 

The same players and themes as the film's score: harp on the footsteps, soft low strings, solo violin, the horn call once. Its high point is the world opening up in beat 3, kept gentle. No climax at the end, as Bjorn chose for the film.

## Source data

| What | File | Used for |
|---|---|---|
| The film's own scene | `projects/deer-at-first-light/film/scene/` | World, deer, walk, light. Copied, never changed there |
| The painting | `scene/painting.jpg` in the same film, 1080 x 1468 | Beats 2 to 4 |
| The score's players | `toolkit/sound/players.py` and that film's `sound/score.py` | Music |

## Text on screen

| Text | Source |
|---|---|
| He makes my feet like the feet of deer, And sets me on my high places. | Psalm 18:33, NKJV, as in the film |
| With Him I have no fear, He leads me / He will lead me to eternity with Him. | Bjorn's own words |
| Painted by Bjorn Bengtsson, bjornbengtsson.com | Bjorn |

## Missing or guessed

- The build is shown as an animation of the finished scene. It is not a recording of the work, and will not be presented as one.
- The hillside ends just outside the frame. The outside view shows that openly.

## Rendering

The film took a median 17.7 s a frame on Bjorn's PC. 60 seconds is 1,800 frames, so about 9 hours at that rate, and likely more for the taller picture and the wide views. Time one real frame before deciding.
