"""Small bridges from numpy to Blender: meshes with vertex colour, hair, materials, and instances on points."""
import bpy
import numpy as np


def mesh(name, v, f, color=None, mat=None, smooth=False, link=True, collection=None):
    f = np.asarray(f)
    m = bpy.data.meshes.new(name)
    k = f.shape[1]
    m.vertices.add(len(v)), m.loops.add(f.size), m.polygons.add(len(f))
    m.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    m.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    m.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    m.update(calc_edges=True)
    if color is not None:
        a = m.attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[color, np.ones(len(v))].astype(np.float32).ravel())
    m.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    if mat:
        m.materials.append(mat)
    o = bpy.data.objects.new(name, m)
    if link:
        (collection or bpy.context.scene.collection).objects.link(o)
    return o


def move(o, v):
    o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    o.data.update()


def hair(name, pts, color, radius, mat):
    n, k, _ = pts.shape
    h = bpy.data.hair_curves.new(name)
    h.add_curves([k] * n)
    h.attributes.new("col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[color, np.ones(n)].astype(np.float32).ravel())
    r = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", np.tile(radius * np.linspace(1, .15, k), n).astype(np.float32))
    h.materials.append(mat)
    o = bpy.data.objects.new(name, h)
    bpy.context.scene.collection.objects.link(o)
    comb(o, pts)
    return o


def comb(o, pts):
    o.data.attributes["position"].data.foreach_set("vector", np.asarray(pts, np.float32).ravel())
    o.data.update_tag()


class Nodes:
    """nt = Nodes(tree); a = nt("ShaderNodeMath", op="ADD"); nt.link(a, 0, b, "Fac")"""

    def __init__(self, tree):
        self.t = tree

    def __call__(self, kind, inputs=None, **props):
        n = self.t.nodes.new(kind)
        for k, x in props.items():
            setattr(n, k, x)
        for k, x in (inputs or {}).items():
            if isinstance(x, tuple) and len(x) == 2 and hasattr(x[0], "outputs"):
                self.t.links.new(x[0].outputs[x[1]], n.inputs[k])
            else:
                n.inputs[k].default_value = x
        return n


def instances(name, protos, pos, rot, scale, index):
    """One object that places protos[index] at every point. sway(o, rot) turns them later."""
    col = bpy.data.collections.new(name + " kinds")
    for i, p in enumerate(protos):
        p.name = f"{name} {i:02d}"
        col.objects.link(p)
    m = bpy.data.meshes.new(name)
    m.vertices.add(len(pos))
    m.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel())
    for key, kind, field, val in (("rot", "FLOAT_VECTOR", "vector", rot), ("size", "FLOAT", "value", scale), ("kind", "INT", "value", index)):
        val = np.asarray(val, np.int32 if kind == "INT" else np.float32)
        m.attributes.new(key, kind, "POINT").data.foreach_set(field, val.ravel())
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = Nodes(g)
    inp, out = N("NodeGroupInput"), N("NodeGroupOutput")
    info = N("GeometryNodeCollectionInfo", {"Collection": col, "Separate Children": True, "Reset Children": True})
    att = {k: N("GeometryNodeInputNamedAttribute", {"Name": k}, data_type=t) for k, t in (("rot", "FLOAT_VECTOR"), ("size", "FLOAT"), ("kind", "INT"))}
    e = N("FunctionNodeEulerToRotation", {"Euler": (att["rot"], "Attribute")})
    put = N("GeometryNodeInstanceOnPoints", {"Points": (inp, 0), "Instance": (info, 0), "Pick Instance": True,
            "Instance Index": (att["kind"], "Attribute"), "Rotation": (e, 0), "Scale": (att["size"], "Attribute")})
    g.links.new(put.outputs[0], out.inputs[0])
    o.modifiers.new("put", "NODES").node_group = g
    return o


def sway(o, rot):
    o.data.attributes["rot"].data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
    o.data.update()


def leafy(name, through=.35, rough=.55, vary=.25, grain=0.):
    """Vertex colour, some light passing through, and a little difference from plant to plant."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N = Nodes(t)
    col = N("ShaderNodeAttribute", attribute_name="col")
    rnd = N("ShaderNodeObjectInfo")
    val = N("ShaderNodeMapRange", {"Value": (rnd, "Random"), "To Min": 1 - vary, "To Max": 1 + vary})
    tint = N("ShaderNodeHueSaturation", {"Color": (col, "Color"), "Value": (val, 0)})
    p = N("ShaderNodeBsdfPrincipled", {"Base Color": (tint, 0), "Roughness": rough, "Specular IOR Level": .3})
    tr = N("ShaderNodeBsdfTranslucent", {"Color": (tint, 0)})
    mix = N("ShaderNodeMixShader", {0: through, 1: (p, 0), 2: (tr, 0)})
    if grain:                                            # crystals and pits, for granite and soil seen close
        geo = N("ShaderNodeNewGeometry")
        fine = N("ShaderNodeTexNoise", {"Vector": (geo, "Position"), "Scale": 210., "Detail": 4., "Roughness": .75})
        pits = N("ShaderNodeTexNoise", {"Vector": (geo, "Position"), "Scale": 34., "Detail": 8., "Roughness": .72})
        both = N("ShaderNodeMath", {0: (fine, 0), 1: (pits, 0)}, operation="ADD")
        speck = N("ShaderNodeMapRange", {"Value": (both, 0), "From Min": .72, "From Max": 1.28, "To Min": 1 - .55 * grain, "To Max": 1 + .55 * grain})
        t.links.new(speck.outputs[0], tint.inputs["Value"])
        high = N("ShaderNodeMath", {0: (pits, 0), 1: 2.2, 2: (fine, 0)}, operation="MULTIPLY_ADD")
        bump = N("ShaderNodeBump", {"Height": (high, 0), "Strength": .55 * grain, "Distance": .006})
        t.links.new(bump.outputs[0], p.inputs["Normal"])
    out = N("ShaderNodeOutputMaterial", {0: (mix, 0)})  # noqa: F841
    return m
