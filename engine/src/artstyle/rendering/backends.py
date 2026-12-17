"""Native backends keep their own canvas, pigment state and compositing laws.

No post-paint silhouette mask, bitmap recoloring, shared grain overlay or universal shader.
"""

import copy
import inspect
import random

import numpy as np
from PIL import Image, ImageColor

from ..core.contracts import check, seed_for
from ..core.geometry import ellipse_points, footprint


class NativeBase:
    def __init__(self, profile, size, seed):
        self.profile = profile
        self.output_size = tuple(size)
        self.seed = seed
        from ..media.registry import resolve, stroke_seed

        implementation = resolve(profile.get("implementation", profile["id"]))
        self.brush = implementation.marks
        self.color = implementation.pigments
        self.layout = implementation.geometry
        self.node_seed = stroke_seed
        self.style = copy.deepcopy(profile["native_style"])
        self.size = tuple(size)

    def pigment(self, name):
        value = self.profile["aliases"].get(name, name)
        palette = self.style.get("palette", {})
        if isinstance(palette, list):
            check(
                isinstance(value, int) and 0 <= value < len(palette),
                "Unknown native pigment",
            )
            return value
        check(value in palette, "Unknown native pigment " + str(value))
        return value

    def rgb(self, name):
        c = self.style["palette"][self.pigment(name)]
        return ImageColor.getrgb(c) if isinstance(c, str) else tuple(c)

    def snapshot(self):
        return self.image.copy()

    def inspect_state(self):
        return {"state_model": self.profile["state_model"]}


class NodeBackend(NativeBase):
    def __init__(self, profile, size, seed):
        super().__init__(profile, size, seed)
        # Preserve source supersampling on the whole shared canvas, not per-element tiles.
        self.factor = profile.get("native_scale", 1)
        self.size = tuple(v * self.factor for v in size)
        # Construct the native substrate at the working resolution exactly once.
        # Calling the original orchestrator here would double its own supersampling.
        role = self.pigment("paper")
        if hasattr(self.color, "shade_field"):
            parameters = list(inspect.signature(self.color.shade_field).parameters)
            value = (
                role
                if parameters[1] == "role"
                else self.color.resolve_color(role, self.style)
            )
            self.image = Image.fromarray(
                self.color.shade_field(self.size, value, self.style, seed)
            )
        else:
            self.image = Image.new("RGB", self.size, self.rgb("paper"))
        self.state = None
        if profile["state_model"] == "pigment_overlap":
            w, h = self.size
            self.state = {
                "coverage": np.zeros((h, w)),
                "pigment": np.zeros((h, w, 3)),
                "labels": np.zeros((h, w), np.uint16),
                "roles": list(self.style["palette"]),
            }

    def apply(self, op):
        kind = op["kind"]
        n = {
            "id": op["id"],
            "role": self.pigment(op.get("pigment", "primary")),
            **self.profile.get("defaults", {}),
            **copy.deepcopy(op.get("options", {})),
        }
        if kind == "stroke":
            width = op.get("width", 20) * self.size[0] / 1000
            if self.profile["stroke_mode"] == "footprint":
                n.update(
                    kind="polygon",
                    points=footprint(
                        op["points"],
                        self.size,
                        width,
                        op.get("pressure", [0.25, 1, 0.7, 0.08]),
                    ),
                )
            else:
                n.update(kind="path", points=op["points"], width=width / min(self.size))
            if "flow_spine" in self.profile["option_keys"]["stroke"]:
                n.setdefault("flow_spine", op["points"])
            if n.get("surface") == "leaf":
                n.setdefault("spine", op["points"])
        elif kind == "ellipse":
            n.update(kind="ellipse", box=op["box"])
        else:
            n.update(kind="polygon", points=op["points"])
        if "appearance" in op:
            n["_semantic_routed"] = True
            look = op['appearance']
            if getattr(self, "painterly", False) and self.profile["id"] == "kitagishi":
                n["_gouache"] = look
            # Lay the darker support down before painting foreground silhouettes.
            if ("_gouache" in n and kind == "fill" and look.get("material") == "stone"
                    and look.get("color_role") == "base" and n["role"] == "cream"
                    and np.ptp(np.asarray(op["points"])[:, 0]) > 0.6):
                n["role"] = "blue"
                n["_gouache"] = dict(look, indigo_support=True)
            n['_edge_detail'] = (kind == 'stroke' or 'glyph_weight' in op
                                 or look.get('surface') == 'graphic'
                                 or look.get('material') == 'keratin'
                                 or look.get('color_role') in ('eye','text','contour'))
        args = inspect.signature(self.layout.build_layout).parameters
        scene = {"schema": "art.scene.v2", "nodes": [n]}
        nodes = (
            self.layout.build_layout(scene, self.size, self.style)
            if len(args) >= 3
            else self.layout.build_layout(scene, self.size)
        )
        for node in nodes:
            call = [self.image, node, self.style, seed_for(self.seed, op["id"])]
            if self.state is not None:
                call.append(self.state)
            self.brush.paint_node(*call)

    def snapshot(self):
        return (
            self.image.resize(self.output_size, Image.Resampling.LANCZOS)
            if self.factor != 1
            else self.image.copy()
        )

    def inspect_state(self):
        state = super().inspect_state()
        if self.state is not None:
            state.update(
                covered_pixels=int(np.count_nonzero(self.state["coverage"])),
                pigment_sum=float(self.state["pigment"].sum()),
            )
        return state


class CezanneBackend(NodeBackend):
    def __init__(self, profile, size, seed):
        NativeBase.__init__(self, profile, size, seed)
        self.factor = 1
        self.size = tuple(v * self.factor for v in size)
        self.state = None
        self.style["_fast_video"] = True
        self.image = Image.new("RGB", self.size, tuple(self.style["ground"]))
        field = Image.fromarray(
            self.color.shade_field(self.size, "paper", self.style, seed)
        )
        self.brush.paint_strokes(
            self.image,
            field,
            Image.new("L", self.size, 255),
            (0, 0),
            {"role": "paper", "brush_size": 22},
            self.style,
            random.Random(seed),
        )


class LoadedDabsBackend(NativeBase):
    """Native art.dabs.v1 adapter. Daylight changes pigments before paint deposition."""

    def __init__(self, profile, size, seed):
        super().__init__(profile, size, seed)
        self.style["_fast_video"] = True
        self.image = Image.new("RGB", size, self.rgb("paper"))

    def apply(self, op):
        opts = copy.deepcopy(op.get("options", {}))
        u = opts.pop("daytime", None)
        style = self.style
        if u is not None:
            from ..profiles.gordonhunt.daylight import palette_at

            style = copy.deepcopy(style)
            style["palette"] = palette_at(style["palette"], u)
        kind = "path" if op["kind"] == "stroke" else "region"
        if opts.pop("sparkles", False):
            kind = "sparkles"
        points = ellipse_points(op["box"]) if op["kind"] == "ellipse" else op["points"]
        node = dict(
            id=op["id"],
            kind=kind,
            points=points,
            role=self.pigment(op.get("pigment", "primary")),
            **opts,
        )
        if kind == "path":
            node["width"] = op.get("width", 3) * 1.44
        for n in self.layout.build_layout(
            {"schema": "art.dabs.v1", "nodes": [node]}, self.size
        ):
            self.brush.paint_node(
                self.image, n, style, random.Random(self.node_seed(self.seed, op["id"]))
            )
            reflection = op.get("appearance", {}).get("reflection")
            if reflection and kind == "region":
                from ..media.gordonhunt.marks import paint_reflections

                paint_reflections(self.image, n, style, reflection,
                                  random.Random(self.node_seed(self.seed, op["id"] + "/reflection")))


BACKENDS = {
    "loaded_dabs": LoadedDabsBackend,
    "cezanne": CezanneBackend,
    "node": NodeBackend,
}

from .extensions import ExtensionBackend

BACKENDS["native_extension"] = ExtensionBackend


from .reference_oil import ReferenceOilBackend

BACKENDS["reference_oil"] = ReferenceOilBackend

from .homely_oil import HomelyOilBackend

BACKENDS["homely_oil"] = HomelyOilBackend

from .migrated_native import MigratedNativeBackend

BACKENDS["migrated_native"] = MigratedNativeBackend

from ..media.gallery.backend import Gallery
BACKENDS["gallery"] = Gallery
