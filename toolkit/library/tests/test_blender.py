"""Smoke tests that need bpy."""
import math

import pytest

bpy = pytest.importorskip("bpy")
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import demo  # noqa: E402
import flightkit  # noqa: E402
from flightkit import attitude, explode, playback, scene  # noqa: E402
from flightkit.film import Film, script_args  # noqa: E402


@pytest.fixture
def empty():
    return scene.new_scene("grey")


@pytest.fixture
def ui(empty):
    flightkit.register()
    yield bpy.ops.flightkit
    flightkit.unregister()


def cube(loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    return bpy.context.object


def test_look_at():
    m = scene.look_at((0, -5, 0), (0, 0, 0))
    assert (m.to_3x3() @ Vector((0, 0, -1)) - Vector((0, 1, 0))).length < 1e-6
    assert (m.to_3x3() @ Vector((0, 1, 0)) - Vector((0, 0, 1))).length < 1e-6
    down = scene.look_at((0, 0, 5), (0, 0, 0))    # along up: must still be a rotation
    assert down.to_3x3().determinant() == pytest.approx(1)
    rolled = scene.look_at((0, -5, 0), (0, 0, 0), roll=math.pi / 2)
    assert abs((rolled.to_3x3() @ Vector((0, 1, 0))).z) < 1e-6
    with pytest.raises(ValueError):
        scene.look_at((1, 1, 1), (1, 1, 1))


def test_material_is_reused(empty):
    a = scene.material("m", (1, 0, 0))
    assert scene.material("m", (0, 1, 0)) == a


def test_tier_switches_clay(empty):
    layer = empty.view_layers[0]
    assert layer.material_override
    scene.apply_tier("still", empty)
    assert layer.material_override is None and empty.render.resolution_x == 1920
    mine = scene.material("mine", (1, 1, 1))
    layer.material_override = mine
    scene.apply_tier("motion", empty)
    assert layer.material_override == mine    # only our own override is removed


def test_explode_follows_its_frame(empty):
    root = bpy.data.objects.new("root", None)
    empty.collection.objects.link(root)
    parts = [cube((x, 0, 0)) for x in (-1, 1)]
    for p in parts:
        p.parent = root
    rig = explode.Exploded(parts, lift=2, frame=root)
    root.matrix_world = Matrix.Rotation(math.pi / 2, 4, "X")    # frame Z is now world -Y
    rig.pose(1)
    assert (parts[1].matrix_world.translation - Vector((1, -2, 0))).length < 1e-5
    rig.pose(0)
    assert (parts[1].matrix_world.translation - Vector((1, 0, 0))).length < 1e-5
    with pytest.raises(ValueError, match="also a part"):
        explode.Exploded([root, *parts])


def test_bake_attitude_plays_back(empty):
    o = cube()
    track = attitude.load_csv(demo.CSV)
    empty.render.fps = 24
    last = playback.bake_attitude(o, track, frame_start=10)
    assert last == 10 + 5 * 24
    assert playback.bake_attitude(o, track, frame_start=10, speed=2) == 10 + 60    # replaces the old keys
    empty.frame_set(10 + 24)    # 1 s at double speed = 2 s of log
    q = o.matrix_world.to_quaternion()
    assert abs(q.dot(Quaternion(track(2)))) == pytest.approx(1, abs=1e-6)    # q and -q are one attitude


@pytest.mark.parametrize("shot", list(demo.film.shots))
def test_demo_shots_depend_only_on_u(shot):
    assert demo.film.check(shot) == []


def test_check_finds_state():
    film = Film()

    @film.shot(seconds=1)
    def drifts():
        o = cube()

        def pose(u):
            o.location.x += u
        return pose

    assert film.check("drifts") == ["Cube"]


def test_frames_resume_and_refuse_a_mix(tmp_path, monkeypatch):
    film, done = Film(fps=4), []

    @film.shot(seconds=1)
    def s():
        return done.append

    monkeypatch.setattr(Film, "_render", staticmethod(lambda pose, u, path: (pose(u), open(path, "w").close())))
    film.frames("s", tmp_path, 0, 1)
    assert done == [0, pytest.approx(1 / 3)]
    film.frames("s", tmp_path)
    assert len(done) == 4 and done[-1] == 1
    with pytest.raises(ValueError, match="different render"):
        film.frames("s", tmp_path, tier="motion")
    with pytest.raises(ValueError, match="frames 0 to 3"):
        film.frames("s", tmp_path / "x", 0, 9)


def test_render_one_still(tmp_path):
    (path,) = demo.film.stills("attitude", [0.5], tmp_path)
    img = bpy.data.images.load(path)
    assert tuple(img.size) == (480, 270)
    assert max(img.pixels[:]) > min(img.pixels[:])
    assert [p.name for p in tmp_path.iterdir()] == ["attitude_grey_u0.500.png"]


def test_script_args():
    assert script_args(["blender", "-b", "-P", "x.py", "--", "--check"]) == ["--check"]


def test_operators(ui, empty):
    a, b = cube((-1, 0, 0)), cube((1, 0, 0))
    a.select_set(True)
    assert ui.apply_tier(tier="still") == {"FINISHED"}
    assert ui.add_area(power=50) == {"FINISHED"}
    assert empty.collection.all_objects["Area"].data.energy == 50
    scene.camera((0, -9, 0), (5, 0, 0))
    assert ui.aim_camera() == {"FINISHED"}
    assert empty.camera.data.dof.focus_distance == pytest.approx(9, abs=1e-4)
    empty.frame_set(1)
    assert ui.bake_explode(lift=3, seconds=1) == {"FINISHED"}
    assert b.location.z == pytest.approx(3)
    empty.frame_set(1 + empty.render.fps)
    assert (a.location.z, b.location.z) == pytest.approx((0, 0))
    bpy.context.view_layer.objects.active = a
    assert ui.import_attitude(filepath=str(demo.CSV)) == {"FINISHED"}
    assert a.rotation_mode == "QUATERNION"
    with pytest.raises(RuntimeError, match="no column"):
        ui.import_attitude(filepath=str(demo.CSV), columns="a,b,c,d,e")


@pytest.fixture
def take(tmp_path):
    from flightkit.take import Beat, Event, Take
    t = Take(tmp_path, [Beat("in", 1, "Cube slides in", "Still", at=(0.5,)), Beat("hold", 0.5)],
             [Event("lands", "in", 0.9)], looks=("day", "night"), fps=10)

    @t.scene
    def build(look):
        from flightkit import scene
        o = cube()
        o.data.materials.append(scene.material(look, (0.8, 0.2, 0.1) if look == "day" else (0.1, 0.1, 0.8)))
        scene.area("key", (3, -4, 5), (0, 0, 0), 3, 500)
        scene.camera((0, -8, 2), (0, 0, 0))

        def pose(sec):
            o.location.x = 3 * t.progress("in", sec) - 3
        return pose
    return t


def test_take_timing(take):
    assert take.seconds == 1.5 and take.spans["hold"] == (1, 1.5)
    assert [(n, round(t, 2), b.name) for n, t, b in take.board()] == [(1, 0.5, "in"), (2, 1.25, "hold"), (3, 1.5, "hold")]
    assert take.frame_count("film") == 15 and take._u(9, 15, 10) * 1.5 == pytest.approx(0.9)
    assert take.export_events().read_text().splitlines()[1:] == [
        "0.000,0,in,beat", "0.900,9,lands,event in in", "1.000,10,hold,beat"]
    assert take.check("film") == []
    with pytest.raises(ValueError, match="1 to 3"):
        take.storyboard([4])
    with pytest.raises(ValueError, match="missing"):
        take.video("final")


def test_take_pages(take, monkeypatch, tmp_path):
    from flightkit import tiers
    monkeypatch.setitem(tiers.TIERS, "storyboard", tiers.TIERS["storyboard"]._replace(width=96, height=54, samples=1))
    (tmp_path / "storyboard").mkdir()
    (tmp_path / "storyboard" / "09.jpg").touch()                 # left over from a longer board
    page = take.storyboard().read_text(encoding="utf-8")
    assert "Cube slides in" in page
    assert sorted(p.name for p in (tmp_path / "storyboard").glob("*.jpg")) == ["01.jpg", "02.jpg", "03.jpg"]
    take.look_test([1])
    assert (tmp_path / "looks" / "01_day.jpg").read_bytes() != (tmp_path / "looks" / "01_night.jpg").read_bytes()


def test_take_runs_one_beat(take, monkeypatch):
    done = []
    monkeypatch.setattr(Film, "_render", staticmethod(lambda pose, u, path: (done.append(u), open(path, "w").close())))
    take.run("final", beat="hold")
    assert [round(u * 1.5, 3) for u in done] == [1.0, 1.1, 1.2, 1.3, 1.4]
    take.run("final")
    assert len(done) == 15
