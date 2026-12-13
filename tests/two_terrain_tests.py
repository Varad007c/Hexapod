"""Two-terrain policy and pretrained-model integration tests.

These tests require the terrain, policy, training, server, and example-config
modules from the full robot runtime. Those modules are not yet included in
the current kinematics-only repository.
"""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from hexapod.terrain import LABELS, Classifier
from hexapod.pretrained import FORMAT, Head
from hexapod.policy import TerrainPolicy
from hexapod.server import Runtime
from hexapod.kinematics import load_config
from hexapod.train_pretrained import files_for, evaluate
from hexapod.train import dataset

ROOT = Path(__file__).resolve().parents[1]


class TwoTerrainTests(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(LABELS, ("flat", "rough"))

    def test_removed_slope_stops(self):
        p = TerrainPolicy()
        p.observe("flat", 1, 0)
        p.observe("flat", 1, 2)
        self.assertTrue(p.decision(2)[1])
        p.observe("slope", 1, 2.1)
        self.assertTrue(p.decision(2.1)[1])
        p.observe("slope", 1, 2.5)
        self.assertFalse(p.decision(2.5)[1])

    def test_api_rejects_slope(self):
        r = Runtime(load_config(ROOT / "config/robot.example.json"))
        with self.assertRaises(ValueError):
            r.action("terrain", {"label": "slope"})
        for label in LABELS:
            self.assertEqual(r.action("terrain", {"label": label})["mode"], "demo")

    def test_old_baseline_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "old.npz"
            np.savez(
                p,
                feature_version=2,
                labels=["flat", "rough", "slope"],
                mean=np.zeros(64),
                scale=np.ones(64),
                w=np.zeros((65, 3)),
            )
            with self.assertRaises(ValueError):
                Classifier(p)

    def test_old_head_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "old.npz"
            np.savez(
                p,
                format=FORMAT,
                labels=["flat", "rough", "slope"],
                backbone_sha256="abc",
                trained_head=True,
                mean=np.zeros(576),
                scale=np.ones(576),
                w=np.zeros((577, 3)),
            )
            with self.assertRaises(ValueError):
                Head(p, "abc")

    def test_slope_folder_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "slope").mkdir()
            for loader in (dataset, files_for):
                with self.assertRaises(ValueError):
                    loader(root)

    def test_metrics_two_by_two(self):
        result = evaluate(
            np.zeros((2, 576)),
            np.array([0, 1]),
            np.zeros(576),
            np.ones(576),
            np.zeros((577, 2)),
        )
        self.assertEqual(
            np.array(result["confusion_rows_true_columns_predicted"]).shape,
            (2, 2),
        )

    def test_allowlist_rejects_slope(self):
        with tempfile.TemporaryDirectory() as d:
            c = json.loads((ROOT / "config/robot.example.json").read_text())
            c["validated_terrains"] = ["slope"]
            p = Path(d) / "c.json"
            p.write_text(json.dumps(c))
            with self.assertRaises(ValueError):
                load_config(p)


if __name__ == "__main__":
    unittest.main()
