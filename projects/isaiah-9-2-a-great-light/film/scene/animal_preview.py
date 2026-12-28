"""Each animal on its own, close up, in plain light with no paint pass. Not part of the film.

  blender -b -P scene/animal_preview.py           -> stills/animals/*.png in their colours
  blender -b -P scene/animal_preview.py -- clay   -> stills/animals/clay/*.png in one plain clay
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402

from flightkit import fauna, scene  # noqa: E402

CLAY = "clay" in sys.argv
out = HERE.parent / "stills" / "animals" / ("clay" if CLAY else "")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "GPU" if scene.use_gpu() else "CPU"
s.cycles.samples, s.cycles.use_denoising = 96, True
s.render.resolution_x, s.render.resolution_y = 1200, 800
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (.50, .54, .60, 1)
bpy.ops.mesh.primitive_plane_add(size=80)
floor = bpy.context.view_layer.objects.active
floor.data.materials.append(scene.material("ground", (.30, .28, .24), 0.9))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 3.5, math.radians(6)
sun.rotation_euler = (math.radians(52), 0, math.radians(115))
s.collection.objects.link(sun)


def coat():
    mat = bpy.data.materials.new("coat")
    mat.use_nodes = True
    n = mat.node_tree.nodes
    b = n["Principled BSDF"]
    col = n.new("ShaderNodeAttribute")
    col.attribute_name = "col"
    mat.node_tree.links.new(col.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return mat


mat = scene.material("clay", (.52, .47, .42), 0.75) if CLAY else coat()


def show(name, v, animal, size, look_at, where=(2.0, 1.3, 0.6), ground=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], animal.faces.tolist())
    me.shade_smooth()
    me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[animal.color, np.ones(len(v))].ravel())
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    s.collection.objects.link(o)
    floor.hide_render = not ground
    s.camera = scene.camera(tuple(a * size + b for a, b in zip(where, look_at)), look_at, 60)
    s.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    o.hide_render = True


sheep, ibex = fauna.Quadruped("sheep"), fauna.Quadruped("ibex")
show("awassi sheep, standing", sheep.pose(look=0.5), sheep, 0.95, (0, 0.05, 0.45))
show("awassi sheep, grazing", sheep.pose(neck=sheep.rig["graze"], head=0.35), sheep, 0.95, (0, 0.1, 0.38))
show("awassi sheep, walking", sheep.pose(neck=-0.35, walk=0.2, tail=0.3), sheep, 0.95, (0, 0.05, 0.45))
show("awassi sheep, face", sheep.pose(), sheep, 0.33, (0, 0.6, 0.80))
show("nubian ibex, standing", ibex.pose(look=-0.5), ibex, 1.25, (0, 0.0, 0.72))
show("nubian ibex, walking", ibex.pose(neck=-0.3, walk=0.2), ibex, 1.25, (0, 0.0, 0.72))
show("nubian ibex, head", ibex.pose(), ibex, 0.5, (0, 0.42, 1.08))
for kind, title in (("dove", "rock dove"), ("vulture", "griffon vulture"), ("bulbul", "white-spectacled bulbul")):
    b = fauna.Bird(kind)
    z = b.span
    lift = np.array([0, 0, z])
    show(f"{title}, wings up", b.pose(0.55, 0.85) + lift, b, b.span * 0.62, (0, 0, z), ground=False)
    show(f"{title}, gliding from above", b.pose(0.08, 0.16, spread=0.8) + lift, b, b.span * 0.62, (0, 0, z), (0.9, 1.2, 1.7), ground=False)
    show(f"{title}, perched", b.pose(fold=1.0, spread=0.0, legs=1.0) + [0, 0, 0.207 * b.length], b, b.length * 1.0, (0, 0, 0.2 * b.length))
