"""Gripper configuration validation hook.

The project's actual gripper validation implementation was not present in
this GitHub repository at the time this file was added. This minimal hook
checks only that the configuration contains a gripper object. It does NOT
validate gripper geometry, servo calibration, joint limits, or hardware safety.
Replace/merge this function with the project's tested gripper validation code.
"""


def validate(config):
    """Perform basic structural validation of the gripper configuration."""
    if not isinstance(config, dict):
        raise ValueError("Robot configuration must be a dictionary")
    if "gripper" not in config or not isinstance(config["gripper"], dict):
        raise ValueError("Missing or invalid gripper configuration")
    return True
