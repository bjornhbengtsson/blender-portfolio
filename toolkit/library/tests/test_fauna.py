"""The animals: these run without Blender, from the stored sculpts."""
import numpy as np
import pytest
from flightkit import fauna


@pytest.mark.parametrize("kind", ["sheep", "ibex"])
@pytest.mark.parametrize("detail", ["close", "far"])
def test_walkers_pose_without_changing_shape(kind, detail):
    a = fauna.Quadruped(kind, detail)
    still = a.pose()
    assert still.shape == a.v.shape == a.color.shape and len(a.part) == len(still)
    assert a.faces.max() == len(still) - 1 and a.faces.min() == 0
    assert np.allclose(still, a.v)                                   # no arguments: as sculpted
    moved = a.pose(neck=a.rig["graze"], head=0.3, look=0.4, walk=0.3, tail=0.5)
    assert np.isfinite(moved).all() and not np.allclose(moved, still)
    assert abs(still[:, 2].min()) < 0.02                             # hooves on the ground
    assert np.abs(still[:, 0].mean()) < 0.01                         # symmetrical


def test_grazing_puts_the_muzzle_near_the_grass():
    sheep = fauna.Quadruped("sheep", "far")
    head = sheep.sets[fauna.HEAD]
    assert sheep.pose()[head, 2].min() > 0.6
    assert sheep.pose(neck=sheep.rig["graze"], head=0.35)[head, 2].min() < 0.2


def test_a_walk_cycle_comes_back_to_where_it_began():
    ibex = fauna.Quadruped("ibex", "far")
    assert np.allclose(ibex.pose(walk=0.0), ibex.pose(walk=1.0), atol=1e-5)


@pytest.mark.parametrize("kind", list(fauna.SPEC))
def test_birds_keep_their_count_and_span(kind):
    b = fauna.Bird(kind, "far")
    open_, tucked = b.pose(), b.pose(fold=1.0, legs=1.0)
    assert open_.shape == tucked.shape == (b.n, 3) == b.color.shape
    assert b.faces.max() < b.n and np.isfinite(open_).all() and np.isfinite(tucked).all()
    assert np.ptp(open_[:, 0]) == pytest.approx(b.span, rel=0.12)    # wingtip to wingtip
    assert np.ptp(tucked[:, 0]) < 0.6 * b.span                       # folded against the body
    assert np.allclose(open_[:, 0].max(), -open_[:, 0].min(), atol=1e-6)
