"""Math-only IK/FK example. This script does not control physical servos."""

import numpy as np

from hexapod_ik.kinematics import fk, ik

# Illustrative dimensions in metres; replace with measured dimensions.
links = [0.085, 0.100, 0.187]
target = np.array([0.20, 0.02, 0.05])

joint_angles = ik(target, links)
reconstructed_position = fk(joint_angles, links)

print("Target foot position (m):", target)
print("Joint angles (degrees):", np.degrees(joint_angles))
print("FK reconstructed position (m):", reconstructed_position)
print("Position error (m):", np.linalg.norm(target - reconstructed_position))
