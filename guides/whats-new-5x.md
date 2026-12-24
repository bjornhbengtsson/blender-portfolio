# What changed from 4.5 to 5.3, for scripts

Two kinds of evidence are kept apart here.

- **Measured**: we installed `bpy` 4.5.18, 5.0.1, 5.1.2, 5.2.6 and 5.3.1 from PyPI, dumped every type, property, operator and node socket, and compared them. The snippets marked *ran* were executed.
- **Reported**: taken from the linked articles. The official release notes on developer.blender.org block automated reading, so they were not used; open them yourself for the full list: [5.0 Python API](https://developer.blender.org/docs/release_notes/5.0/python_api/), [5.1](https://developer.blender.org/docs/release_notes/5.1/python_api/), [5.2](https://developer.blender.org/docs/release_notes/5.2/python_api/), [5.3 core](https://developer.blender.org/docs/release_notes/5.3/core/).

| Release | First PyPI upload of `bpy` | Python in the wheel |
|---|---|---|
| 4.5.0 LTS | 2025-07-21 | 3.11 |
| 5.0.0 | 2025-11-18 | 3.11 |
| 5.1.0 | 2026-03-17 | 3.13 |
| 5.2.0 LTS | 2026-07-14 | 3.13 |
| 5.3.0 | 2026-11-10 | 3.13 |

Dates and tags come from the [PyPI file list](https://pypi.org/project/bpy/). Compiled add-on dependencies built for 3.11 will not load from 5.1 on.

## Breaks scripts (measured)

| Since | Old | New | Notes |
|---|---|---|---|
| 5.0 | `engine = "BLENDER_EEVEE_NEXT"` | `"BLENDER_EEVEE"` | The 4.5 identifier is gone. |
| 5.0 | `action.fcurves`, `action.groups` | layers, strips, slots, channelbags | Snippet below. *ran* |
| 5.0 | `scene.node_tree` | `scene.compositing_node_group` | You create the group yourself. |
| 5.0 | `CompositorNodeComposite` | `NodeGroupOutput` | The group needs an Image output socket. |
| 5.0 | `CompositorNodeMath`, `MixRGB`, `MapRange`, `ValToRGB`, `SeparateXYZ`... | `ShaderNodeMath`, `ShaderNodeMix`, `ShaderNodeMapRange`... | Compositor-only copies were removed. |
| 5.0 | `glare.threshold`, `blur.size_x`, `mask.x`... | input sockets: `node.inputs["Threshold"]` | Most compositor node settings became sockets, including menus (`inputs["Type"] = "Bloom"`). |
| 5.0 | `CompositorNodeSunBeams` | Glare node, Sun Beams type | Node type gone. |
| 5.0 | Socket named `Fac` on many compositor and texture nodes | `Factor` | On the Brick Texture we checked, the socket `identifier` is still `Fac`; only the name changed. |
| 5.0 | `ShaderNodeCombineRGB`, `SeparateRGB`, `CombineHSV`, `SeparateHSV` | `ShaderNodeCombineColor`, `SeparateColor` | |
| 5.0 | `ShaderNodeTexPointDensity` | none | Use a volume grid instead. |
| 5.0 | `sequence_editor.sequences` | `sequence_editor.strips` | |
| 5.0 | `strips.new_effect(..., frame_end=)` | `length=` | *ran* |
| 5.0 | `wm.collada_import` / `collada_export` | none | Use glTF, USD or FBX. |
| 5.0 | `bpy.data.grease_pencils_v3`, `GPencilStroke` | `bpy.data.grease_pencils`, `bpy.data.annotations` | Old stroke types are now `Annotation*`. |
| 5.1 | Brush flags `use_airbrush`, `use_space`, `use_line`... | brush stroke settings | Properties removed. |
| 5.1 | String to Curves `node.font`, `align_x`, `overflow` | input sockets | |
| **5.2** | **`modifier["Socket_2"] = 5`** | **`modifier.properties.inputs.Socket_2.value = 5`** | Raises `TypeError` from 5.2. *ran on 4.5 to 5.3* |
| 5.2 | `sculpt.use_automasking_*` | `MeshAutomaskingSettings` | Moved to its own struct. |
| 5.3 | `export_scene.gltf(export_image_add_webp=, at_collection_center=)` | removed | Passing `export_image_add_webp` raises `TypeError`. *ran* |
| 5.3 | `object.text_add(radius=)`, sequencer `overlap_shuffle_override=` | removed | |
| 5.3 | `scene.compositing_node_group` | `scene.compositor_effects` | Still works, but warns that it is expected to go in 6.0. *ran* |
| 6.0 (warned) | `material.use_nodes`, `scene.use_nodes` | delete the line | Node trees are on by default. *ran* |

### Replacements that ran on 5.3.1

F-curves:

```python
ad = obj.animation_data
bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
for fc in bag.fcurves:
    print(fc.data_path, fc.array_index, len(fc.keyframe_points))
```

A geometry nodes input, on any version:

```python
def set_input(mod, name, value):
    item = next(i for i in mod.node_group.interface.items_tree
                if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == name)
    if hasattr(mod, "properties"):                       # 5.2 and later
        getattr(mod.properties.inputs, item.identifier).value = value
    else:
        mod[item.identifier] = value
```

A compositor effect:

```python
g = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
for io in ("INPUT", "OUTPUT"):
    g.interface.new_socket("Image", in_out=io, socket_type="NodeSocketColor")
i, glare, o = (g.nodes.new(n) for n in ("NodeGroupInput", "CompositorNodeGlare", "NodeGroupOutput"))
glare.inputs["Type"].default_value = "Bloom"
g.links.new(i.outputs[0], glare.inputs["Image"])
g.links.new(glare.outputs["Image"], o.inputs[0])
scene.compositor_effects.new("bloom").node_group = g     # 5.3
```

## Helps scripts

| Release | New | Why it matters here | Evidence |
|---|---|---|---|
| 5.0 | Bundles, closures, volume grid and SDF nodes | Pass structured data between node groups; build shapes from distance fields | Measured |
| 5.0 | Array, Scatter on Surface, Curve to Tube and other node-based modifiers | Vias, screws, cable runs without a custom tree | [CG Cookie](https://blog.cgcookie.com/posts/everything-new-in-blender-5-0/) |
| 5.0 | ACES views and a choice of working space | Matching footage or a video pipeline | [CG Cookie](https://blog.cgcookie.com/posts/everything-new-in-blender-5-0/) |
| 5.0 | Adaptive subdivision out of experimental | Real displacement on board and terrain close-ups | [CG Cookie](https://blog.cgcookie.com/posts/everything-new-in-blender-5-0/) |
| 5.1 | `ShaderNodeRaycast`, `GeometryNodeBoneInfo`, Mask to SDF | Shader tricks, rig-driven geometry | Measured |
| 5.2 | `GeometryNodeXPBDSolver`, `GeometryNodeMeshBevel`, sound frequency sampling, list nodes | Node-based cloth and hair, procedural bevels | Measured; [Digital Production](https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/) |
| 5.2 | Texture cache | Large texture sets on small machines | [Digital Production](https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/) |
| 5.3 | `scene.compositor_effects` | Stack finishing effects without one big tree (see [example 09](examples/09_compositor_plume.py)) | Ran |
| 5.3 | `GeometryNodeGridSolvePoisson`, `RasterizePoints`, `ConstructCurves` | Building blocks for custom solvers | Measured |
| 5.3 | `wm.spz_import`, Gaussian splats as point clouds | Put a scanned bench or launch site behind a model | Measured; [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/) |
| 5.3 | `wm.otio_import` / `otio_export` | Exchange a cut with other editors | Measured, not exercised |
| 5.3 | Loop tools in core (`mesh.circularize`, `flatten`, `relax_edge_loops`...) | No add-on needed; the first of these appeared in 5.2 | Measured |
| 5.3 | Projects (`bpy.ops.project.*`) | Shared paths and asset libraries per project | Measured |

## Changes in results, not in names

Reported by [CG Cookie for 5.0](https://blog.cgcookie.com/posts/everything-new-in-blender-5-0/): the Sky Texture now defaults to multiple scattering, volumes use a different (unbiased) sampling method, and files from 2.49 or older need a stop in 4.5 to keep their animation. Compare one frame before moving a finished film to a new version.

Reported by [Digital Production for 5.3](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/): Vulkan is the default backend on Linux and on Windows machines that are not ARM.

## Which version to use

- Finish a film on the version it was started in.
- 5.2 is the long-term release; [Digital Production](https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/) gives fixes until July 2028.
- The examples here target 5.3.1. Nine of the eleven also ran on 5.0.1, 5.1.2 and 5.2.6 in a quick test. Examples 05 and 09 need `compositor_effects`, so 5.3.
