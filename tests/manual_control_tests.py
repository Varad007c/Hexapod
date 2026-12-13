"""Manual-control integration tests.

These tests target the full runtime/control implementation. They are kept
separate from the currently runnable kinematics unit tests because the
corresponding hexapod.control, hexapod.kinematics, hexapod.protocol, and
hexapod.server modules are not yet present in this repository.
"""

import unittest
from pathlib import Path

from hexapod.control import Controller
from hexapod.kinematics import load_config
from hexapod.protocol import TARGET, DISARM
from hexapod.server import Runtime

ROOT = Path(__file__).resolve().parents[1]


class Link:
    def __init__(self):
        self.frames = []
        self.ok = True

    def arm(self, p):
        self.initial = p

    def healthy(self):
        return self.ok

    def send(self, k, p=None):
        self.frames.append((k, p))


class ManualTests(unittest.TestCase):
    def setUp(self):
        self.c = load_config(ROOT / "config/robot.user-draft.json")
        self.c.update(calibrated=True, geometry_confirmed=True)
        self.link = Link()

    def command(self, c, t, i, v=(.004, 0, 0)):
        c.command(
            dict(
                owner="manualtest",
                generation=c.generation,
                seq=i,
                ticket=int(t * 10),
                velocity=v,
            ),
            t,
        )

    def test_draft_locked(self):
        c = load_config(ROOT / "config/robot.user-draft.json")
        with self.assertRaises(ValueError):
            Controller(c, "manual", self.link)
        c["calibrated"] = True
        with self.assertRaises(ValueError):
            Controller(c, "manual", self.link)

    def test_demo_cannot_send_pulses(self):
        with self.assertRaises(ValueError):
            Controller(self.c, "demo", self.link)

    def test_all_three_manual_gaits(self):
        for gait in ("wave", "ripple", "tripod"):
            c = Controller(self.c, "manual", self.link)
            c.select_gait(gait)
            c.arm("manualtest", 10)
            for i in range(1, 501):
                t = 10 + i * .02
                self.command(c, t, i)
                c.tick(.02, t)
                self.assertFalse(c.fault, c.fault)
            self.assertEqual(c.gait.name, gait)
            self.assertEqual(c.policy.selected, "unknown")
            self.assertEqual(self.link.frames[-1][0], TARGET)

    def test_change_disarmed_only(self):
        c = Controller(self.c, "manual", self.link)
        c.arm("manualtest", 10)
        with self.assertRaises(ValueError):
            c.select_gait("tripod")

    def test_speed(self):
        c = Controller(self.c, "manual", self.link)
        c.arm("manualtest", 10)
        self.command(c, 10, 1, (.010, 0, 0))
        with self.assertRaises(ValueError):
            self.command(c, 10.02, 2, (.061, 0, 0))

    def test_timeout(self):
        c = Controller(self.c, "manual", self.link)
        c.arm("manualtest", 10)
        self.command(c, 10, 1)
        for i in range(1, 100):
            c.tick(.02, 10 + i * .02)
        self.assertFalse(c.armed)
        self.assertTrue(any(k == DISARM for k, _ in self.link.frames))

    def test_serial_fault(self):
        c = Controller(self.c, "manual", self.link)
        c.arm("manualtest", 10)
        self.link.ok = False
        c.tick(.02, 10.02)
        self.assertTrue(c.fault)
        self.assertFalse(c.armed)

    def test_api_estop(self):
        r = Runtime(self.c, "manual", self.link)
        r.action("gait", {"gait": "ripple"})
        r.controller.arm("manualtest", 10)
        r.action("estop", {})
        self.assertTrue(r.controller.fault)
        self.assertFalse(r.controller.armed)

    def test_automatic_uses_wave_without_sensors(self):
        c = Controller(self.c, "hardware", self.link)
        c.arm("manualtest", 10)
        self.command(c, 10, 1)
        c.tick(.02, 10.02)
        self.assertEqual(c.reason, "")
        self.assertTrue(c.gait.active)
        self.assertEqual(c.gait.name, "wave")


if __name__ == "__main__":
    unittest.main()
