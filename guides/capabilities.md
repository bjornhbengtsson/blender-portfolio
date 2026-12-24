# What Blender 5.3 can do

A map, not a manual. Each table says what a tool does, where it could fit work with avionics boards, rockets, robots, product films or painting, and where to begin. Eleven small scripts back it up; see [examples](examples/README.md).

Manual links were found through search and point to the current manual. The manual blocks automated reading, so the pages themselves were not opened while writing this.

Rows marked *(video)* are also shown in "Everything Blender can do in one video" by blendereverything (July 2024, before 5.0): [post](https://blendereverything.com/2024/07/31/everything-blender-can-do/), [video](https://www.youtube.com/watch?v=gHBnw46GvGM). Chapters: [video editing and VFX](https://www.youtube.com/watch?v=gHBnw46GvGM&t=28s), [geometry nodes](https://www.youtube.com/watch?v=gHBnw46GvGM&t=91s), [fluid and smoke](https://www.youtube.com/watch?v=gHBnw46GvGM&t=123s), [cloth and physics](https://www.youtube.com/watch?v=gHBnw46GvGM&t=184s), [particles](https://www.youtube.com/watch?v=gHBnw46GvGM&t=284s), [character animation](https://www.youtube.com/watch?v=gHBnw46GvGM&t=303s), [rigging](https://www.youtube.com/watch?v=gHBnw46GvGM&t=350s). Where 5.x changed something the video shows, the section says so.

## Modelling

5.x: common Loop Tools operators are now built in. In 5.0 a node-based Array modifier joined the old one.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Mesh editing: extrude, bevel, inset, loop tools *(video)* | Housings, brackets, connector shells | [Modeling](https://docs.blender.org/manual/en/latest/modeling/index.html) | [10](examples/10_print_check.py) |
| Modifiers: non-destructive array, bevel, boolean, mirror *(video)* | Pockets and holes that stay editable | [Modifiers](https://docs.blender.org/manual/en/latest/modeling/modifiers/introduction.html) | [02](examples/02_exploded_view.py) |
| Booleans | Cut-outs and gussets; check the result before printing | [Boolean](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/booleans.html) | [10](examples/10_print_check.py) |
| Curves *(video)* | Wire looms, flight paths, dimension lines | [Curves](https://docs.blender.org/manual/en/latest/modeling/curves/introduction.html) | [08](examples/08_quaternion_attitude.py) |
| NURBS surfaces *(video)* | Smooth noses and fairings. For exact engineering shapes use CAD and import the mesh | [Surfaces](https://docs.blender.org/manual/en/latest/modeling/surfaces/structure.html) |  |
| Metaballs *(video)* | Soft merging blobs; a quick base for a sculpt | [Modeling](https://docs.blender.org/manual/en/latest/modeling/index.html) |  |
| Remeshing | Even topology before sculpting or cloth | [Remeshing](https://docs.blender.org/manual/en/latest/modeling/meshes/retopology.html) |  |

## Sculpting

Needs a person and a pointer. `sculpt.mesh_filter` crashed the process in our windowless test.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Brush-based shaping *(video)* | Terrain, figure studies, organic robot shells | [Sculpting](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/index.html) |  |
| Multiresolution | Fine detail over a coarse mesh, then bake it to a normal map | [Multires](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/multiresolution.html) |  |

## Geometry nodes

5.x: this area changed most. Modifier inputs are set differently from 5.2; see [what changed](whats-new-5x.md).

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Build and scatter geometry from rules *(video)* | Antenna arrays, vias, fasteners, crowds | [Introduction](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/introduction.html) | [01](examples/01_gn_phased_array.py) |
| Mesh booleans and bevels in nodes | Parametric parts with sliders | [Mesh Boolean](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/mesh/operations/mesh_boolean.html) |  |
| Drive the inputs from Python | One tree, many variants from a CSV | [Nodes modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/geometry_nodes.html) | [01](examples/01_gn_phased_array.py) |
| Volume grids, SDFs, simulation | Lattices, custom smoke, cloth by the XPBD solver node | [Geometry Nodes](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html) |  |

## Materials and shading

5.x: the Point Density texture is gone; adaptive subdivision left experimental status.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Physically based materials *(video)* | Anodised metal, solder mask, painted airframes | [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) | [03](examples/03_rigid_body_standoffs.py) |
| Procedural patterns from maths | Board copper without image files | [Shader nodes](https://docs.blender.org/manual/en/latest/render/shader_nodes/index.html) | [07](examples/07_pcb_material.py) |
| Displacement *(video)* | Real relief on close-ups; the Bump node is the cheap version | [Displacement](https://docs.blender.org/manual/en/latest/render/materials/components/displacement.html) | [07](examples/07_pcb_material.py) (bump) |
| Attributes as colour | Speed, phase or temperature painted on geometry | [Materials](https://docs.blender.org/manual/en/latest/render/materials/introduction.html) | [04](examples/04_flight_trajectory.py) |

## Texturing

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| UV unwrapping *(video)* | Placing silkscreen, decals and panel lines | [Unwrapping](https://docs.blender.org/manual/en/latest/modeling/meshes/uv/unwrapping/introduction.html) |  |
| Texture painting *(video)* | Hand-painted surfaces; a direct bridge from canvas painting | [Texture paint](https://docs.blender.org/manual/en/latest/sculpt_paint/texture_paint/introduction.html) |  |
| Vertex painting *(video)* | Quick colour or mask per vertex | [Brushes](https://docs.blender.org/manual/en/latest/sculpt_paint/brush/introduction.html) | [04](examples/04_flight_trajectory.py) (written by script) |
| Dynamic paint *(video)* | Trails, footprints and wet maps left by moving objects | [Dynamic Paint](https://docs.blender.org/manual/en/latest/physics/dynamic_paint/index.html) |  |
| Baking *(video)* | Turn shaders and light into textures for glTF or a game engine | [Render baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) |  |

## Lighting

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Area, point, spot and sun lights | Product lighting on a board or enclosure | [Cycles lights](https://docs.blender.org/manual/en/latest/render/cycles/light_settings.html) | [02](examples/02_exploded_view.py) |
| HDRI environment *(video)* | Believable reflections from one image; check the image licence | [Shader nodes](https://docs.blender.org/manual/en/latest/render/shader_nodes/index.html) |  |
| Emissive materials | LEDs, plumes, indicator traces | [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) | [09](examples/09_compositor_plume.py) |

## Cycles

All images here are Cycles on two CPU cores with denoising.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Path tracing on CPU or GPU *(video)* | Final product stills and films | [Render settings](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/index.html) | [01](examples/01_gn_phased_array.py) |
| Volumes and VDB *(video)* | Smoke, exhaust, fog | [Rendering](https://docs.blender.org/manual/en/latest/render/introduction.html) | [11](examples/11_smoke_test_stand.py) |
| Render layers and passes *(video)* | Separate depth, normals or masks for grading | [Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) |  |

## EEVEE

5.x: EEVEE has been rewritten since most tutorials older than 4.2, so old settings such as the Bloom checkbox are not there; use the compositor. The engine name is `BLENDER_EEVEE` again since 5.0.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Real-time renderer *(video)* | Previews and long animations on a GPU | [EEVEE](https://docs.blender.org/manual/en/latest/render/eevee/index.html) |  |
| Shader to RGB and light nodes | Toon looks with live lights | [Supported nodes](https://docs.blender.org/manual/en/latest/render/eevee/limitations/nodes_support.html) |  |

## Cameras

5.x: EEVEE gained panoramic cameras in 5.3 ([Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/)).

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Lens, depth of field, sensor size | Macro shots of small parts | [Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html) | [07](examples/07_pcb_material.py) |
| Orthographic view | Technical sheets | [Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html) | [06](examples/06_blueprint_drone.py) |
| Panoramic and fisheye | Matching an onboard camera; 360 video | [Cycles cameras](https://docs.blender.org/manual/en/latest/render/cycles/object_settings/cameras.html) |  |

## Animation

5.x: actions now have slots and layers. `action.fcurves` was removed in 5.0.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Keyframes and F-curves | Exploded views, camera moves | [Animation](https://docs.blender.org/manual/en/latest/animation/introduction.html) | [02](examples/02_exploded_view.py) |
| Quaternion rotation | Attitude playback without gimbal lock | [Animation](https://docs.blender.org/manual/en/latest/animation/introduction.html) | [08](examples/08_quaternion_attitude.py) |
| Drivers *(video)* | Link one value to another: a gear train, a gauge needle | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |
| Shape keys *(video)* | Morph between two forms; flexing parts | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |
| Nonlinear animation (NLA) *(video)* | Reuse and blend clips, such as robot gaits | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |

## Rigging

Changed since the video: poses are stored as assets in the asset browser; the old pose library converters were removed in 5.0.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Armatures, forward and inverse kinematics *(video)* | Robot legs and arms that follow a foot or tool target | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |
| Constraints *(video)* | Track-to cameras, linkages, limits on joints | [Constraints](https://docs.blender.org/manual/en/latest/animation/constraints/introduction.html) |  |
| Pose editor and pose library *(video)* | Store and blend standard poses | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |
| Rigify (bundled add-on) *(video)* | Ready-made character rigs | [Animation & Rigging](https://docs.blender.org/manual/en/latest/animation/index.html) |  |

## Physics and simulation

These are visual tools, not engineering analysis. The built-in fluid solver aborted in the `bpy` module here, for gas and liquid. We have not tested it in the desktop app.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Rigid bodies *(video)* | Falling hardware, stage separation shots | [Rigid body](https://docs.blender.org/manual/en/latest/physics/rigid_body/introduction.html) | [03](examples/03_rigid_body_standoffs.py) |
| Fracturing *(video)* | Breaking objects; the Cell Fracture tool is not in the bundled add-ons of `bpy` 5.3.1, so it has to be installed | [Rigid body](https://docs.blender.org/manual/en/latest/physics/rigid_body/introduction.html) |  |
| Cloth *(video)* | Parachutes, covers, flags | [Cloth](https://docs.blender.org/manual/en/latest/physics/cloth/index.html) |  |
| Soft body *(video)* | Rubber mounts, jelly, simple flex | [Soft body](https://docs.blender.org/manual/en/latest/physics/soft_body/introduction.html) |  |
| Liquid *(video)* | Splashes and pours | [Fluid](https://docs.blender.org/manual/en/latest/physics/fluid/introduction.html) |  |
| Smoke and fire *(video)* | Exhaust, ignition, dust | [Fluid domain](https://docs.blender.org/manual/en/latest/physics/fluid/type/domain/settings.html) | [11](examples/11_smoke_test_stand.py) (own solver) |
| Particles *(video)* | Sparks, debris, hair | [Particle systems](https://docs.blender.org/manual/en/latest/physics/particles/particle_system_panel.html) |  |
| Boids *(video)* | Flocks and simple swarms | [Physics](https://docs.blender.org/manual/en/latest/physics/index.html) |  |
| Force fields | Wind and turbulence on any of the above | [Force fields](https://docs.blender.org/manual/en/latest/physics/forces/force_fields/introduction.html) |  |

## Grease Pencil

5.x: the 4.x data types were replaced; scripts written for `GPencilStroke` need a rewrite.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| 2D drawing and animation in 3D space *(video)* | Storyboards, annotated diagrams, hand-drawn films | [Grease Pencil](https://docs.blender.org/manual/en/latest/grease_pencil/introduction.html) |  |
| SVG export | Vector figures for a report | [Grease Pencil](https://docs.blender.org/manual/en/latest/grease_pencil/index.html) |  |

## Line art and non-photoreal rendering

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Freestyle *(video)* | Blueprints, patent-style drawings; works without a GPU | [Rendering](https://docs.blender.org/manual/en/latest/render/introduction.html) | [06](examples/06_blueprint_drone.py) |
| Line Art modifier | Live outlines as Grease Pencil strokes, exportable to SVG | [Line Art](https://docs.blender.org/manual/en/latest/grease_pencil/modifiers/generate/line_art.html) |  |
| Toon shading | Flat graphic looks | [Toon BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/toon.html) |  |
| Painterly filtering | Renders that sit next to painted work | [Compositing nodes](https://docs.blender.org/manual/en/latest/compositing/introduction.html) | [05](examples/05_painterly_still_life.py) |

## Compositing

5.x: the Composite output node is gone, most settings became sockets, and 5.3 adds an effect stack.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Node-based finishing *(video)* | Bloom, vignette, fringing, grain | [Compositing](https://docs.blender.org/manual/en/latest/compositing/introduction.html) | [09](examples/09_compositor_plume.py) |
| Glare and glow | LEDs and plumes | [Glare](https://docs.blender.org/manual/en/latest/compositing/types/filter/glare.html) | [09](examples/09_compositor_plume.py) |
| Chroma key *(video)* | Replace a green screen behind a presenter or part | [Using the compositor](https://docs.blender.org/manual/en/latest/compositing/usage.html) |  |
| Colour correction *(video)* | Match renders to footage: balance, curves, exposure | [Using the compositor](https://docs.blender.org/manual/en/latest/compositing/usage.html) |  |

## Video editing

5.x: the sequencer edits its own scene; `sequences` became `strips` in the API; the Transform strip type was removed, use strip transforms.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Cutting, titles, sound, transitions *(video)* | Assemble flight footage with renders | [Video editing](https://docs.blender.org/manual/en/latest/video_editing/index.html) |  |
| Scopes: waveform, vectorscope, histogram *(video)* | Check exposure and skin or paint colours | [Sequencer](https://docs.blender.org/manual/en/latest/editors/video_sequencer/introduction.html) |  |
| Compositor strips | Apply a node effect to an edit | [Compositor strip](https://docs.blender.org/manual/en/latest/video_editing/edit/montage/strips/compositor.html) |  |

## Motion tracking

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Track points and solve the camera *(video)* | Put a rendered board or label into real footage | [Tracking](https://docs.blender.org/manual/en/latest/movie_clip/tracking/introduction.html) |  |
| Follow a single track | Pin a caption to a rocket in the frame | [Follow Track](https://docs.blender.org/manual/en/latest/animation/constraints/motion_tracking/follow_track.html) |  |
| Camera solver constraint | Give a 3D camera the solved move | [Camera Solver](https://docs.blender.org/manual/en/latest/animation/constraints/motion_tracking/camera_solver.html) |  |

## Python and headless automation

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Python API *(video)* | Anything in the interface that repeats: imports, variants, batches | [Tips and tricks](https://docs.blender.org/api/current/info_tips_and_tricks.html) | all |
| Command-line rendering | Overnight frames, continuous integration | [Command line](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html) | all |
| Script safety | Do not auto-run scripts in files from others | [Security](https://docs.blender.org/manual/en/latest/advanced/scripting/security.html) |  |

## Assets and interchange

5.x: Collada was removed in 5.0. STEP is not read natively; convert first.

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Asset browser *(video)* | Reuse materials, parts and node groups across projects | [Library overrides](https://docs.blender.org/manual/en/latest/files/linked_libraries/library_overrides.html) |  |
| glTF | CAD-to-Blender via a mesh; web viewers | [glTF 2.0](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) |  |
| USD | Pipelines, Omniverse, robotics simulators | [USD](https://docs.blender.org/manual/en/latest/files/import_export/usd.html) |  |
| OBJ, STL, PLY, FBX, Alembic | Printing, scans, game engines, baked animation | [Import and export](https://docs.blender.org/manual/en/latest/files/import_export/index.html) | [10](examples/10_print_check.py) (STL) |

## 3D printing

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| Mesh checks: holes, flipped normals, stray faces | Clean files before slicing | [Remeshing](https://docs.blender.org/manual/en/latest/modeling/meshes/retopology.html) | [10](examples/10_print_check.py) |
| Size, volume and overhang report | Material estimate and support planning | [Modeling](https://docs.blender.org/manual/en/latest/modeling/index.html) | [10](examples/10_print_check.py) |

## VR and splats

| What it does | Use it for | Start here | Example |
|---|---|---|---|
| VR scene inspection | Walk around an enclosure at real scale; needs a headset | [VR](https://docs.blender.org/manual/en/latest/addons/vr_scene_inspection.html) |  |
| Gaussian splats (5.3) | Scanned real places behind a model | [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/) |  |

## What ran without a display

Tested with `bpy` 5.3.1 on Linux, two CPU cores, no GPU.

| Feature | Result |
|---|---|
| Cycles, denoiser, Freestyle, compositor, H.264 output | Works |
| Rigid body, cloth, soft body, particles, boids, ocean | Works. Step the frames in order; a render does not play the timeline |
| Inverse kinematics, drivers, shape keys, NLA | Works |
| Ambient occlusion bake, smart UV project, voxel remesh, asset marking | Works |
| Export: USD, Alembic, glTF, STL, OBJ, PLY, FBX | Works |
| Line Art modifier to SVG | Works |
| Workbench | Works through software OpenGL |
| EEVEE | Software only: 20 s for a 320x180 cube with shadows and ray tracing off. Default settings passed 90 s and were stopped |
| Grease Pencil in a final render | The render finished, but no lines were visible in our one test. Not resolved |
| Fluid solver (gas and liquid) | Aborts the process with a Mantaflow error |
| Sculpt mesh filter | Crashes the process |
| OpenTimelineIO export | Needs a sequencer scene in the context; not pursued |
| Sculpting and painting by hand, camera solving, VR | Need a person or a headset; not tested |
