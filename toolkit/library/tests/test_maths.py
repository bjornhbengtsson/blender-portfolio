"""Pure maths: these run without Blender."""
import math
import random

import pytest
from flightkit import attitude as att
from flightkit.curves import Keys, ease, lerp, ramp

S = math.sqrt(0.5)


def same_attitude(a, b):
    return abs(sum(p * q for p, q in zip(a, b))) == pytest.approx(1, abs=1e-9)


def random_quat(rng):
    return att.normalize([rng.gauss(0, 1) for _ in range(4)])


def test_ease_ends_and_symmetry():
    assert [ease(x) for x in (-1, 0, 0.5, 1, 2)] == [0, 0, 0.5, 1, 1]
    assert ease(0.2) + ease(0.8) == pytest.approx(1)


def test_ramp_and_lerp():
    assert ramp(2, 2, 4) == 0 and ramp(4, 2, 4) == 1
    assert ramp(1.9, 2, 2) == 0 and ramp(2, 2, 2) == 1
    assert lerp((0, 10), (10, 0), 0.25) == (2.5, 7.5)
    with pytest.raises(ValueError):
        lerp((0, 1), (0, 1, 2), 0.5)


def test_keys_hit_keys_and_hold_outside():
    k = Keys([(1, (0, 5)), (2, (3, 5)), (4, (1, 9))])
    assert k(0) == (0, 5) and k(9) == (1, 9)
    assert k(2) == pytest.approx((3, 5))
    assert Keys([(0, 7)])(3) == 7


def test_keys_never_overshoot():
    rng = random.Random(1)
    for _ in range(200):
        t, pts = 0.0, []
        for _ in range(6):
            t += rng.uniform(0.01, 5)
            pts.append((t, rng.uniform(-10, 10)))
        k = Keys(pts)
        for (t0, a), (t1, b) in zip(pts, pts[1:]):
            vals = [k(t0 + (t1 - t0) * i / 50) for i in range(51)]
            if a > b:
                vals.reverse()
            assert all(q >= p - 1e-9 for p, q in zip(vals, vals[1:]))


def test_keys_velocity_is_continuous():
    k, e = Keys([(0, 0), (1, 1), (4, 9), (5, 10)]), 1e-6
    for t in (1, 4):
        assert (k(t) - k(t - e)) / e == pytest.approx((k(t + e) - k(t)) / e, rel=1e-3)


@pytest.mark.parametrize("bad", [[], [(0, 1), (0, 2)], [(1, 1), (0, 2)], [(0, (1, 2)), (1, (1, 2, 3))]])
def test_keys_reject_bad_input(bad):
    with pytest.raises(ValueError):
        Keys(bad)


def test_rotate_and_multiply():
    z90, x90 = (S, 0, 0, S), (S, S, 0, 0)
    assert att.rotate(z90, (1, 0, 0)) == pytest.approx((0, 1, 0))
    v = (0.3, -2, 1)
    assert att.rotate(att.multiply(z90, x90), v) == pytest.approx(att.rotate(z90, att.rotate(x90, v)))


def test_slerp_short_way_and_constant_rate():
    a, b = (1, 0, 0, 0), (S, 0, 0, S)
    mid = (math.cos(math.pi / 8), 0, 0, math.sin(math.pi / 8))
    assert att.slerp(a, b, 0.5) == pytest.approx(mid)
    assert same_attitude(att.slerp(a, tuple(-c for c in b), 0.5), mid)
    assert att.slerp(a, (1, 0, 0, 1e-5), 1) == pytest.approx(att.normalize((1, 0, 0, 1e-5)))


def test_frames_level_flight():
    # Level and facing north. NED/FRD calls that identity; ENU/FLU has X (east) turned to Y (north).
    q = att.to_blender((1, 0, 0, 0), world="NED", body="FRD")
    assert att.rotate(q, (1, 0, 0)) == pytest.approx((0, 1, 0))   # nose north
    assert att.rotate(q, (0, 0, 1)) == pytest.approx((0, 0, 1))   # top up


def test_frames_nose_up_and_inverse():
    pitch_up = (S, 0, S, 0)    # +90 deg about FRD Y (right wing) lifts the nose
    q = att.to_blender(pitch_up, world="NED", body="FRD")
    assert att.rotate(q, (1, 0, 0)) == pytest.approx((0, 0, 1))
    inv = att.to_blender(att.conjugate(pitch_up), world="NED", body="FRD", world_to_body=True)
    assert same_attitude(q, inv)


def test_track_ignores_sign_flips():
    rng = random.Random(2)
    q = random_quat(rng)
    track = att.AttitudeTrack([0, 1, 2], [q, tuple(-c for c in q), q])
    assert all(same_attitude(track(t / 10), q) for t in range(-5, 25))


@pytest.mark.parametrize("times, quats", [
    ([], []), ([0, 0], [(1, 0, 0, 0)] * 2), ([0], [(0, 0, 0, 0)]),
    ([0], [(math.nan, 0, 0, 0)]), ([0, math.nan], [(1, 0, 0, 0)] * 2),
])
def test_track_rejects_bad_input(times, quats):
    with pytest.raises(ValueError):
        att.AttitudeTrack(times, quats)


def test_csv(tmp_path):
    p = tmp_path / "log.csv"
    p.write_text("\ufeffTime_ms, Q0,Q1,Q2,Q3,alt\n0,1,0,0,0,5\n500,2,0,0,0,6\n\n", encoding="utf-8")
    track = att.load_csv(p, ("time_ms", "q0", "q1", "q2", "q3"), time_scale=0.001)
    assert track.duration == 0.5 and track.q[1] == (1, 0, 0, 0)
    with pytest.raises(ValueError, match="no column t, qw"):
        att.load_csv(p)
    p.write_text("t,qw,qx,qy,qz\n0,1,0,0,0\n1,1,0,oops,0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        att.load_csv(p)
