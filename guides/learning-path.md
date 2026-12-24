# Learning path

This starts after a scripted Cycles film with glTF import, camera moves and an exploded assembly. It skips the basics. Each step ends in a file you can show. Do them in order; stop at any stage and you still have something finished.

## Stage 1: make the film pipeline stronger

| # | Exercise | Output | Start from |
|---|---|---|---|
| 1 | Move the exploded view into data: direction and order as custom properties on each part | One function that explodes any imported assembly; a 3 s clip | [02](examples/02_exploded_view.py) |
| 2 | Finish a finished shot: bloom, vignette, fringing on the effect stack | Before and after stills | [09](examples/09_compositor_plume.py) |
| 3 | Write depth and object masks as passes, then grade only the board | One EXR and a graded still | [Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) |
| 4 | Replace flat board colour with a layered material: mask, copper relief, silkscreen | A macro still with shallow focus | [07](examples/07_pcb_material.py) |

## Stage 2: data becomes geometry

| # | Exercise | Output | Start from |
|---|---|---|---|
| 5 | Swap the synthetic trajectory for a CSV reader | A still of a real or simulated flight, labelled as which | [04](examples/04_flight_trajectory.py) |
| 6 | Play attitude quaternions on a vehicle, filter estimate beside reference | A 10 s side-by-side clip | [08](examples/08_quaternion_attitude.py) |
| 7 | Add an error trace that grows with time | The same clip with a live plot in 3D | [08](examples/08_quaternion_attitude.py) |

## Stage 3: geometry nodes

| # | Exercise | Output | Start from |
|---|---|---|---|
| 8 | Change the array rule: taper amplitude, add a second beam | Three stills from one tree | [01](examples/01_gn_phased_array.py) |
| 9 | A connector generator with pin count, pitch and height as inputs | A sheet of nine variants made by a loop | [Nodes modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/geometry_nodes.html) |
| 10 | A wire loom that follows curves between two connectors | A close-up still | [Curves](https://docs.blender.org/manual/en/latest/modeling/curves/introduction.html) |

## Stage 4: simulation and robots

| # | Exercise | Output | Start from |
|---|---|---|---|
| 11 | Pour a kit of parts, then play it backwards into an ordered layout | A 5 s loop | [03](examples/03_rigid_body_standoffs.py) |
| 12 | A cloth parachute opening under a force field | A short clip and the settings that made it stable | [Cloth](https://docs.blender.org/manual/en/latest/physics/cloth/index.html) |
| 13 | Rig one robot leg with inverse kinematics, then drive four from a gait table | A walk cycle | [Constraints](https://docs.blender.org/manual/en/latest/animation/constraints/introduction.html) |
| 14 | Exhaust smoke hitting a pad: change nozzle height and compare | Three stills in a row | [11](examples/11_smoke_test_stand.py) |

## Stage 5: footage and paint

| # | Exercise | Output | Start from |
|---|---|---|---|
| 15 | Solve the camera of a phone clip and place a board on the desk in it | A 5 s composite | [Tracking](https://docs.blender.org/manual/en/latest/movie_clip/tracking/introduction.html) |
| 16 | Model a still life, render it painterly, then paint the same setup by hand | Two images side by side | [05](examples/05_painterly_still_life.py) |
| 17 | A technical sheet of a real board or airframe with measured dimensions | A printable sheet | [06](examples/06_blueprint_drone.py) |

## Stage 6: tools for others

| # | Exercise | Output | Start from |
|---|---|---|---|
| 18 | Check every printable part in a folder and write one report | A script that fails when a mesh is broken | [10](examples/10_print_check.py) |
| 19 | Package one of these scripts as an extension with a panel | An installable zip | [Scripting for Artists](https://studio.blender.org/training/scripting-for-artists/) |
| 20 | One film shot that uses a node rig, real data, simulation and a composite | The next portfolio piece | everything above |

## Courses

All links came up in search on 2026-12-24. The course pages were not opened, so check the content, version, access and price yourself.

**Blender Studio and channel lists** (chosen as free options, but the price was not confirmed)

| Course or channel | Why |
|---|---|
| [Geometry Nodes from Scratch](https://studio.blender.org/training/geometry-nodes-from-scratch), Blender Studio | From the team that makes Blender; suits stage 3 |
| [Scripting for Artists](https://studio.blender.org/training/scripting-for-artists/), Blender Studio | Python and add-ons; suits stage 6. Older than 5.x, so keep [what changed](whats-new-5x.md) open |
| [Six Blender tutorial channels](https://www.digitalproduction.com/2021/08/19/blender-tutorials/), Digital Production | A list of YouTube channels, from 2021 |
| [Best YouTube channels with Blender tutorials](https://80.lv/articles/80-level-ratings-best-youtube-channels-with-blender-tutorials), 80 Level | A second list to compare |

Blender Studio also sells a subscription. We did not check which lessons sit behind it.

**Paid options** named with the source video in [capabilities](capabilities.md). Listed for reference, not a recommendation; nothing was bought or tried.

| Course | Where |
|---|---|
| Advanced Effects in Blender | [Udemy](https://www.udemy.com/course/advanced-effects-in-blender/) |
| Mastering Geometry Nodes in Blender | [Udemy](https://www.udemy.com/course/mastering-geometry-nodes-in-blender/) |
| Houdini for Every Artist (Houdini, not Blender) | [Udemy](https://www.udemy.com/course/houdini-for-every-artist/) |
| Blender 4 Visual Effects | GameDev.tv; no course page confirmed, so no link |
