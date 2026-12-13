import numpy as np
import pytest

from hexapod_ik.kinematics import fk, ik, rotation

LINKS = [0.085, 0.100, 0.187]


def test_rotation_identity():
    assert np.allclose(rotation(0.0), np.eye(3))


def test_fk_ik_round_trip_reachable_target():
    target = np.array([0.20, 0.02, 0.05])
    angles = ik(target, LINKS)
    recovered = fk(angles, LINKS)
    assert np.allclose(recovered, target, atol=1e-8)


def test_ik_rejects_unreachable_target():
    with pytest.raises(ValueError):
        ik([1.0, 0.0, 0.0], LINKS)


def test_ik_returns_three_finite_joint_angles():
    angles = ik([0.20, 0.02, 0.05], LINKS)
    assert angles.shape == (3,)
    assert np.isfinite(angles).all()
