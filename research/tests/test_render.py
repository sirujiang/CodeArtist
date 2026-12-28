"""Fast regression tests for the shared planner. Only Harbor and drawing primitives."""

import copy
import json
import unittest
from io import BytesIO

import numpy as np
from PIL import Image

from check_harbor import MARKS, measure
from planning import analyze
from prototypes import COLORS, HARBOR, build
from prototypes.core import Drawing
from render import STYLES, _paint_layer, adapt, on_paper, plan


class PlannerTests(unittest.TestCase):
    def test_visibility(self):
        d = Drawing("layers", COLORS)
        d.box("outer", "base", 10, 10, 80, 80, 4)
        d.box("inner", "cream", 20, 20, 60, 60, 4)
        a, b = analyze(d.scene, 64)["operations"]
        self.assertEqual(b["under"], a["id"])
        self.assertEqual(a["neighbors"], [b["id"]])
        self.assertEqual(a["area"], a["visible"] + b["visible"])
        self.assertNotIn("outside", b)

    def test_group_and_pen(self):
        d = Drawing("scale", COLORS)
        with d.group(scale=2, key="unit"):
            for fixed in [True, False]:
                d.line("arm", [(0, 0), (10, 0)], 1, scale_width=not fixed)
        a, b = d.scene["operations"]
        self.assertEqual(b["width"], 2 * a["width"])
        self.assertEqual(a["group"], ["unit"])
        self.assertNotEqual(a["id"], b["id"])
        self.assertEqual(d.groups, ())

    def test_symbol_on_light_and_dark(self):
        d = Drawing("contrast", COLORS)
        for x, role in [(10, "accent"), (60, "shade")]:
            d.box("badge", role, x, 20, 30, 30, 4)
            d.line("logo", [(x + 8, 35), (x + 22, 35)], 2, "cream", purpose="symbol")
        ops = plan(d.scene, "muji", 96)["operations"]
        self.assertEqual(
            [op["mode"] for op in ops], ["outline", "line", "solid", "reserve"]
        )
        a = np.asarray(_paint_layer(d.scene, "muji", 96, 41)[0])[:, :, 3]
        row = int(35 * 96 / 100)
        self.assertGreater(a[row, 24], 150)
        self.assertLess(a[row, 72], 90)

    def test_size_rules(self):
        for size in [32, 768]:
            ops = plan(build("cat"), "muji", size)["operations"]
            for op in ops:
                if op["feature"] == "toe":
                    self.assertEqual(op["omit"], size == 32)
                if op["purpose"] == "symbol":
                    self.assertFalse(op["omit"])

    def test_harbor_wash(self):
        self.assertEqual(set(HARBOR), set(MARKS))
        palettes = set()
        for key in HARBOR:
            with self.subTest(scene=key):
                trace = {}
                image = adapt(build(key), "wash", 64, trace=trace)
                result = measure(image, trace, MARKS[key])
                self.assertTrue(result["pass"], result)
                palettes.add(trace["palette"])
                if key == "laptop":
                    lights = [
                        o["pigment"]
                        for o in trace["operations"]
                        if o["feature"] == "light"
                    ]
                    self.assertEqual(len(set(lights)), 3)
        self.assertGreater(len(palettes), 1)

    def test_legacy_scene(self):
        original = build("cat")
        for i, op in enumerate(original["operations"]):
            for k in ("group", "purpose", "feature", "material"):
                op.pop(k, None)
            op["id"] = f"paint{i + 1:05d}"
        for style in STYLES:
            scene = plan(original, style, 64)
            self.assertEqual(
                len({o["id"] for o in scene["operations"]}), len(original["operations"])
            )

    def test_wash_seed(self):
        d = Drawing("brush", COLORS)
        d.oval("seed", "base", 50, 50, 24)
        a = adapt(d.scene, "wash", 96, seed=1)
        b = adapt(d.scene, "wash", 96, seed=2)
        self.assertNotEqual(a.tobytes(), b.tobytes())
        self.assertEqual(a.tobytes(), adapt(d.scene, "wash", 96, seed=1).tobytes())

    def test_tonal_value_structure(self):
        for key in HARBOR:
            d = build(key)
            default = plan(d, "tonal", 128)
            blue = plan(d, "tonal", 128, hue=211)
            self.assertNotEqual(default["palette"], blue["palette"])
            plates = [o["plate"] for o in default["operations"]]
            self.assertGreaterEqual(len(set(plates)), 6)
            self.assertEqual(plates, [o["plate"] for o in blue["operations"]])
            for name, rgb in default["palette"].items():
                delta = np.array(rgb) - blue["palette"][name]
                self.assertLess(abs(delta @ [0.299, 0.587, 0.114]), 0.6)
            for op in default["operations"]:
                if op.get("outside", 0) > 6 and op["purpose"] != "ornament":
                    self.assertNotEqual(op["plate"], "paper")

    def test_tonal_hue(self):
        d = build("robot")
        a, _ = _paint_layer(d, "tonal", 64, 41)
        b, _ = _paint_layer(d, "tonal", 64, 41, hue=211)
        self.assertEqual(a.getchannel("A").tobytes(), b.getchannel("A").tobytes())
        self.assertNotEqual(a.tobytes(), b.tobytes())
        for hue in (-1, 360, float("nan")):
            with self.assertRaises(ValueError):
                plan(d, "tonal", 64, hue=hue)

    def test_partial_alpha_on_stock(self):
        layer = Image.new("RGBA", (3, 1))
        layer.putdata([(255, 0, 0, 0), (0, 0, 0, 128), (16, 32, 64, 255)])
        sticker = on_paper(layer, "ffffff")
        self.assertEqual(
            [sticker.getpixel((i, 0)) for i in range(3)],
            [(255, 255, 255), (127, 127, 127), (16, 32, 64)],
        )

    def test_edit_stability(self):
        for style in STYLES:
            with self.subTest(style=style):
                d = build("robot")
                original = copy.deepcopy(d)
                trace = {}
                a = adapt(d, style, 64, trace=trace)
                self.assertEqual(d, original)
                json.dumps(trace)
                buf = BytesIO()
                a.save(buf, format="PNG")
                buf.seek(0)
                with Image.open(buf) as sticker:
                    self.assertEqual(sticker.mode, "RGB")
                    self.assertNotIn("transparency", sticker.info)
                    for corner in [(0, 0), (63, 0), (0, 63), (63, 63)]:
                        self.assertEqual(sticker.getpixel(corner), (255, 255, 255))
                    self.assertLess(np.asarray(sticker).min(), 200)
                self.assertEqual(a.size, (64, 64))
                hidden = copy.deepcopy(d["operations"][0])
                hidden["id"] = "unused"
                hidden["points"] = [[x - 1024, y] for x, y in hidden["points"]]
                d["operations"].insert(0, hidden)
                self.assertEqual(a.tobytes(), adapt(d, style, 64).tobytes())


if __name__ == "__main__":
    unittest.main()
