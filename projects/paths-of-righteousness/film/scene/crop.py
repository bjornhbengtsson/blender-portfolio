"""Look closely without paying for a whole frame: python crop.py OUT SAMPLES  T,u0,u1,w0,w1 ...   (0 to 1 across and down, 1080 wide)"""
import sys
import film
import bpy
from PIL import Image
sys.path.insert(0, str(film.FILM / "tools"))
from grade import grade  # noqa: E402
out, n = sys.argv[1], int(sys.argv[2])
pose, s = film.take.build("film", "still", "cycles"), bpy.context.scene
import os
s.render.resolution_percentage = int(os.environ.get("PERCENT", 100))
s.cycles.samples, s.render.use_border, s.render.use_crop_to_border = n, True, True
for i, a in enumerate(sys.argv[3:]):
    t, u0, u1, w0, w1 = map(float, a.split(","))
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = u0, u1, 1 - w1, 1 - w0
    pose(t / film.take.seconds)
    s.render.filepath = f"{out}{i}.png"
    bpy.ops.render.render(write_still=True)
    grade(Image.open(f"{out}{i}.png")).save(f"{out}{i}.jpg", quality=92)
