"""Strands as Blender hair curves"""
import numpy as np
def curves(name, P, r0, r1, mat, tint=None):
    """Blender hair curves. Radii in metres, root to tip."""
    import bpy
    n, k, _ = P.shape; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.position_data.foreach_set("vector", P.astype(np.float32).ravel()); t = np.linspace(0, 1, k); a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", np.tile(r0 + (r1 - r0) * t ** 1.5, n).astype(np.float32))
    if tint is not None: c.attributes.new("tint", "FLOAT", "CURVE").data.foreach_set("value", tint.astype(np.float32))
    c.materials.append(mat); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o
