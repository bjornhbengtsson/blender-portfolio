# References: Mahony Maiden Flight

[Case study](README.md) · [Mood board](moodboard.md) · [Inspirations](inspirations.md)

Technical sources for the tools and data the film uses.

## Source material

- [Mahony-Attitude-Filter-Maiden-Flight](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight): film code, flight log, footage and analysis.
- [SunDevilRocketry/Flight-Computer](https://github.com/SunDevilRocketry/Flight-Computer): the board design. It has no licence file, so ask before reusing it.
- [guidance-navigation-control](https://github.com/bjornhbengtsson/guidance-navigation-control): portable version of the filter.

## Blender

- [`bpy_extras.object_utils`](https://docs.blender.org/api/5.3/bpy_extras.object_utils.html): `world_to_camera_view` gives each chip's screen position for the 2D labels.
- [Color management](https://docs.blender.org/manual/en/4.5/render/color_management.html): view transforms, including AgX.

## CAD and board files

- [cascadio](https://pypi.org/project/cascadio/): STEP to GLB.
- [gerbonara](https://pypi.org/project/gerbonara): reads Gerber files.
- [CairoSVG](https://cairosvg.org/documentation/): SVG to PNG.

## Overlay, type and sound

- [cairocffi](https://pypi.org/project/cairocffi/1.5.0): 2D drawing for the labels and overlay.
- [B612 Mono](https://fonts.google.com/specimen/B612%2BMono/about): the overlay typeface, designed for cockpit screens.
- [Sonniss GDC audio bundle](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/): the series the effects come from. The repo does not say which year.

## The filter

- [Mahony, Hamel and Pflimlin, 2008](https://researchportalplus.anu.edu.au/en/publications/nonlinear-complementary-filters-on-the-special-orthogonal-group/), *Nonlinear Complementary Filters on the Special Orthogonal Group*: the paper behind the filter's name.
