# Hexapod Robot – Inverse & Forward Kinematics

Python kinematics software for a six-legged, 18-degree-of-freedom (18-DOF) hexapod robot. This repository contains the inverse kinematics (IK), forward kinematics (FK), body-frame coordinate transformations, and calibrated servo pulse conversion logic.

## Features

- Three-joint inverse kinematics for an individual leg (yaw, hip, knee).
- Forward kinematics to calculate a foot position from joint angles.
- Six-leg body-frame coordinate transformations.
- Neutral foot-position calculation.
- Servo angle-to-pulse conversion for 18 joints.
- Optional measured angle-to-pulse calibration curves.
- Validation of leg order, servo channels, joint limits, pulse limits, link lengths, and calibration data.
- JSON-based robot configuration.

## Repository structure

```text
Hexapod/
├── .github/
│   └── workflows/
│       └── tests.yml
├── config/
│   └── robot_config.template.json
├── examples/
│   └── kinematics_demo.py
├── hexapod_ik/
│   ├── __init__.py
│   ├── gripper.py
│   └── kinematics.py
├── tests/
│   └── test_kinematics.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.9+
- NumPy
- pytest (for tests)

## Installation

Clone the repository:

```bash
git clone https://github.com/Varad007c/Hexapod.git
cd Hexapod
```

Create and activate a virtual environment.

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the kinematics example

```bash
python examples/kinematics_demo.py
```

The demonstration uses illustrative link dimensions and a mathematical test target. It does not connect to a PCA9685 board or move physical servos.

## Run tests

From the repository root:

```bash
python -m pytest -q
```

## Additional integration test suites\n\nTwo test suites have also been added from the supplied test code:\n\n- `tests/manual_control_tests.py` covers manual wave/ripple/tripod gait operation, draft-configuration locks, demo-mode pulse blocking, speed limits, command timeout, serial faults, and emergency stop behavior.\n- `tests/two_terrain_tests.py` covers the flat/rough terrain allowlist, slope rejection, policy behavior, legacy model rejection, and two-class evaluation metrics.\n\n**Current limitation:** these are integration tests for a larger runtime. The current repository contains the `hexapod_ik` kinematics package, but does not yet contain the imported `hexapod.control`, `hexapod.protocol`, `hexapod.server`, terrain/policy/training modules, or the referenced `robot.user-draft.json` and `robot.example.json` files. Therefore these two suites are stored as supplied test sources and are not included in the default pytest discovery pattern; they cannot run until those runtime modules and configuration files are added. The runnable baseline remains `python -m pytest -q`.\n\n## Main Python API

```python
from hexapod_ik.kinematics import (
    ik, fk, rotation, neutral_feet, solve_body, pulses, load_config
)
```

| Function | Purpose |
|---|---|
| `ik(point, links)` | Calculates yaw, hip, and knee angles for one leg. |
| `fk(q, links)` | Calculates a leg's foot position from its joint angles. |
| `rotation(yaw)` | Returns a rotation matrix about the vertical axis. |
| `neutral_feet(config)` | Calculates neutral foot positions in the body frame. |
| `solve_body(feet, config)` | Solves joint angles for six body-frame foot targets. |
| `pulses(q, config)` | Converts 18 joint angles to servo pulse widths in microseconds. |
| `load_config(path)` | Loads and validates the robot JSON configuration. |

**Units:** joint angles are radians, distances are metres, and servo pulse widths are microseconds.

## Robot configuration and calibration

1. Copy `config/robot_config.template.json` to `config/robot_config.json`.
2. Replace the example link lengths and leg mount positions with measured robot dimensions.
3. Enter the actual PCA9685 board/channel mapping for all 18 servos.
4. Measure each servo's neutral pulse, direction, scale, and safe joint/pulse limits.
5. Enter measured angle/pulse calibration curves if you use them.
6. Set the PCA9685 oscillator calibration values based on measurement.
7. Set `calibrated` to `true` only after the physical calibration has been completed and checked.

The committed JSON is deliberately a **template**, not a verified calibration file. Do not use its placeholder values to drive the physical robot.

## Gripper validation status

The original kinematics module imports `validate()` from `hexapod_ik.gripper`. The gripper module included here is a minimal configuration-structure hook because the project's actual gripper validation source was not present in the GitHub repository when it was inspected. Replace or merge it with your tested front two-jaw and bottom three-jaw gripper validation code before claiming gripper validation is complete.

## Hardware safety

- Validate one servo at a time with the robot mechanically supported.
- Begin with conservative joint limits and low-risk test positions.
- Verify servo direction, neutral position, pulse limits, power supply, and PCA9685 channel mapping before multi-joint operation.
- Keep an accessible hardware power disconnect.
- Software checks do not replace physical calibration, mechanical inspection, or supervised testing.

## Project scope

This repository currently covers the kinematics and servo-pulse calculation layer. It does not claim to include a complete gait planner, balance controller, ROS 2 integration, navigation stack, or live PCA9685 hardware driver unless those components are added and tested separately.

## Author

**Varad Chavan**  
Automation and Robotics Engineering  
JSPM's Rajarshi Shahu College of Engineering, Pune

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
