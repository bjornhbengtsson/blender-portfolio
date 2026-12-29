"""Hinds' Feet on High Places, Behind the Scenes. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  blender -b -P film.py -- storyboard            (or: python film.py storyboard, with the bpy wheel)
  storyboard --only 3 9 | looks --only 2 5 | stills --only 9 | motion | final --test | final | events | check
"""
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FILM / "tools"))

import bpy  # noqa: E402

from flightkit import scene  # noqa: E402
from flightkit.curves import Keys  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402

# The one timing table. Beats are lengths in seconds: change one and everything after it moves.
take = Take(FILM, beats=[
    Beat("arrive", 3, action="Placeholder: a block drops in", camera="Slow push in"),
    Beat("rest", 1, action="It settles", camera="Still", at=(1.0,)),
], events=[
    Event("block lands", "arrive", 3.0),
], looks=("default",))


@take.scene
def build(look):
    """Make everything once. Change only colours, light and background with look."""
    bpy.ops.mesh.primitive_cube_add()
    block = bpy.context.object
    block.data.materials.append(scene.material("block", (0.5, 0.5, 0.52), 0.35))
    scene.area("key", (-4, -5, 6), (0, 0, 0), 4, 900)
    scene.area("rim", (5, 4, 3), (0, 0, 0), 1, 500, 5)
    push = Keys([(0, -17.0), (take.spans["arrive"][1], -13.0)])

    def pose(t):
        """Place every part, light and the camera from t alone."""
        block.location.z = 4 * (1 - take.progress("arrive", t))
        scene.camera((0, push(t), 2), (0, 0, 0.5), lens=50)

    return pose


if __name__ == "__main__":
    take.main()
