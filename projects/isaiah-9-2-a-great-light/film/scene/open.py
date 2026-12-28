"""Open the film in Blender's window, to look around in. Not used for rendering.

  blender -P scene/open.py            (or double-click LOOK-AROUND.bat in the film folder)

The scene is posed from its time, not from keyframes, so the timeline does nothing here. Use the Film tab in the
sidebar of the 3D view (press N): drag Time, or press Play. Numpad 0 looks through the film's camera.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402

import film  # noqa: E402

pose = film.take.build("film", "storyboard")
state = {"playing": False, "from": 0.0, "clock": 0.0}


def show(self, context):
    pose(min(max(self.film_time / film.take.seconds, 0.0), 1.0))


bpy.types.Scene.film_time = bpy.props.FloatProperty(name="Time", description="Seconds into the film", min=0.0,
                                                    max=film.take.seconds, step=10, precision=2, update=show)


def tick():
    if not state["playing"]:
        return None
    s = bpy.context.scene
    t = state["from"] + time.monotonic() - state["clock"]
    if t >= film.take.seconds:
        state["playing"] = False
        t = film.take.seconds
    s.film_time = t
    return 1 / 12 if state["playing"] else None


class FILM_OT_play(bpy.types.Operator):
    bl_idname, bl_label, bl_description = "film.play", "Play / Stop", "Run the film in real time from the current time"

    def execute(self, context):
        state["playing"] = not state["playing"]
        if state["playing"]:
            s = context.scene
            state["from"] = 0.0 if s.film_time >= film.take.seconds - 0.05 else s.film_time
            state["clock"] = time.monotonic()
            bpy.app.timers.register(tick)
        return {"FINISHED"}


class FILM_OT_goto(bpy.types.Operator):
    bl_idname, bl_label, bl_description = "film.goto", "Go to", "Jump to this moment"
    at: bpy.props.FloatProperty()

    def execute(self, context):
        state["playing"] = False
        context.scene.film_time = self.at
        return {"FINISHED"}


class FILM_PT_panel(bpy.types.Panel):
    bl_label, bl_space_type, bl_region_type, bl_category = "Isaiah 9:2", "VIEW_3D", "UI", "Film"

    def draw(self, context):
        col = self.layout.column()
        col.prop(context.scene, "film_time", slider=True)
        col.operator("film.play", icon="PLAY")
        col.separator()
        for name, (a, _) in film.take.spans.items():
            col.operator("film.goto", text=f"{a:4.1f} s  {name}").at = a
        col.operator("film.goto", text="14.3 s  the family, lit").at = 14.3
        col.separator()
        col.label(text="Numpad 0: the film's camera")
        col.label(text="Z: switch to Rendered to see the light")


for c in (FILM_OT_play, FILM_OT_goto, FILM_PT_panel):
    bpy.utils.register_class(c)


def settle():
    """Once the window exists: start at the end of the film, looking through its camera."""
    for name in ("air", "cloud shadow"):                     # huge helpers that would wall in the view: outlines only
        if name in bpy.data.objects:
            bpy.data.objects[name].display_type = "BOUNDS"
    bpy.context.scene.film_time = 14.3
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.show_region_ui = True
                space.clip_start, space.clip_end = 0.1, 40000
                space.shading.type = "SOLID"
                space.shading.color_type = "MATERIAL"
                space.overlay.show_floor = space.overlay.show_axis_x = space.overlay.show_axis_y = False
                space.region_3d.view_perspective = "CAMERA"
    return None


bpy.app.timers.register(settle, first_interval=1.0)
