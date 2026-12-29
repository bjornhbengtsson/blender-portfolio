# Hinds' Feet on High Places

The painting's title, given by Bjorn, 28 December 2026. The folder and branch keep the working name, `deer-at-first-light`.

- **Verse (Bjorn, 28 December 2026):** the painting is inspired by Psalm 18:33, "He makes my feet like the feet of deer, And sets me on my high places." (NKJV)
- **Story:** In the dark, sure feet climb over rock; light comes, and he is set on the high place. Beats approved by Bjorn, 28 December 2026.
- **Length:** 20 seconds, one unbroken take, 30 fps. The approved beats ran 18; two seconds were added to the end so the verse can be read
- **Shape:** the painting's own, 1652 x 2245, so 1080 x 1468. The painting is upright, so the film is too (proposed)
- **Reference:** none given. Proposed: the single-take camera of Bamidbar (`studio/studies/bamidbar.md`)
- **Must show:** the buck in velvet looking back over his body, the red and russet meadow, the wall of green, the spires, the granite, the amber to lavender sky
- **Ending:** the painting's layout from the painter's viewpoint, held for about three and a half seconds with only the wind moving, and the verse

A full 3D world, not the canvas pulled into layers. The painting sets the layout, the light and the planting.

## Source data

| What | File and revision | Used for |
|---|---|---|
| Painting | `IMG_2354.jpeg`, a photo of the canvas; reduced copy in `scene/painting.jpg` | Layout, plant colours, sky, comparison |

- The viewpoint, tree tops, rocks and the buck's feet are measured on the photo (`where()` and `ray()` in `scene/film.py`).
- Each plant in the meadow is chosen from the colour of the canvas at that spot.

## Text on screen

Over the held last frame, drawn by `tools/verse.py`. Hebrew with English beneath was approved 28 December 2026:

| Text | Source |
|---|---|
| He makes my feet like the feet of deer, And sets me on my high places. | Psalm 18:33, NKJV, from Bjorn's screenshot |
| מְשַׁוֶּה רַגְלַי כָּאַיָּלוֹת וְעַל בָּמֹתַי יַעֲמִידֵנִי | Psalm 18:34 in Hebrew numbering. Checked against Sefaria (Miqra according to the Masorah) and the Westminster Leningrad Codex; accents left out |

## Missing or guessed

- Species read from the painting: mule deer, subalpine fir, Indian paintbrush, lupine, huckleberry.
- The photo is darker at the edges and warmer on the left than the canvas may be. A straight, evenly lit photo would settle the colours.
- The climb, the stepping stones and the valley behind the painter are invented; the painting does not show them.

## Known faults at the second storyboard

- His face is simple up close: eyelids, muzzle and whiskers come at the stills stage.
- Leaves close to the lens in the opening are plain diamonds and need a real leaf shape.
- The ground in frames 5 and 6 still reads a little like a lawn.
- The meadow is more even than the painted one, which has deeper pockets of dark.
