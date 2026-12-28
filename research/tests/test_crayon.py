"""Colour fidelity checks for oil pastel fur and foliage."""

import unittest

import numpy as np

from planning import operation_mask
from prototypes import build
from render import adapt, plan


class CrayonTests(unittest.TestCase):
    def test_neutral_coat_and_coloured_leaves(self):
        trace = {}
        pixels = np.asarray(adapt(build("panda"), "crayon", 512, trace=trace))
        # Check the actual visible wax after all overlapping parts have been applied.
        roles = np.zeros(pixels.shape[:2], np.uint8)
        targets = {"patch": 1, "cream": 2, "leaf": 3}
        for op in trace["operations"]:
            if not op["omit"]:
                roles[operation_mask(op, 512) != 0] = targets.get(op["color_role"], 0)
        dark, white, leaf = [np.median(pixels[roles == i], axis=0) for i in (1, 2, 3)]
        self.assertLess(max(dark), 75)
        self.assertLess(np.ptp(dark), 16)
        self.assertGreater(min(white), 225)
        self.assertLess(np.ptp(white), 20)
        self.assertGreater(leaf[1], leaf[0] + 20)
        self.assertGreater(leaf[1], leaf[2] + 55)

    def test_green_source_variation(self):
        colours = set()
        for key in ("frog", "turtle", "dinosaur"):
            ops = plan(build(key), "crayon", 128)["operations"]
            base = max(
                (o for o in ops if o["color_role"] == "base"),
                key=lambda o: o["visible"],
            )
            r, g, b = base["rgb"]
            self.assertGreater(g, max(r, b))
            colours.add((r, g, b))
        self.assertEqual(len(colours), 3)
