"""Style-free scene authoring; styles enter only when rendering a document."""

import copy
from contextlib import contextmanager
from dataclasses import dataclass

from ..colors.pipeline import SCHEMA, weight
from .painter import SemanticPainter


class Scene(SemanticPainter):
    def __init__(
        self,
        *,
        size=(1440, 810),
        t=0,
        seed=41,
        camera=(1, 0, 0),
        source_theme=None,
        source_palette=None,
        color_weight=1,
    ):
        self.size = tuple(size)
        self.t = t
        self.seed = seed
        self.camera = camera
        self.source_theme = copy.deepcopy(source_theme or {})
        from .primitives import RGB

        self.source_palette = {**RGB, **copy.deepcopy(source_palette or {})}
        self.color_weight = weight(color_weight)
        self.style = None
        self.style_plan = None
        self.source_style = None
        self.profile = {"typography": {}}
        self.text_style_weight = 0.65
        self.text_screen_space = False
        self.ops = []
        self.count = 0
        self.diagnostics = []
        self._initial_options = {}
        self.decorations = []
        self._controls = {}

    def pigment(self, color):
        return "primary"

    def options(self, kind, color, material):
        return {}

    @contextmanager
    def controls(self, **by_kind):
        old = copy.deepcopy(self._controls)
        for kind, options in by_kind.items():
            if set(options) - {"opacity"}:
                raise ValueError(
                    "Scene accepts only opacity; brushes belong to the style engine"
                )
            if "opacity" in options:
                weight(options["opacity"])
            self._controls.setdefault(kind, {}).update(copy.deepcopy(options))
        try:
            yield self
        finally:
            self._controls = old

    def document(self):
        operations = copy.deepcopy(self.ops)
        for op in operations:
            op.pop("pigment", None)
            options = op.pop("options", {})
            if "opacity" in options:
                op["opacity"] = options["opacity"]
        return {
            "schema": SCHEMA,
            "authored_style": "scene",
            "size": list(self.size),
            "operations": operations,
            "source_theme": copy.deepcopy(self.source_theme),
            "color_weight": self.color_weight,
            "diagnostics": list(self.diagnostics),
            "decorations": copy.deepcopy(self.decorations),
        }

    def decorate_surface(self, operation_id, decoration, quad):
        self.decorations.append(
            {
                "operation_id": operation_id,
                "decoration": decoration,
                "quad": self.xy(quad),
            }
        )
        return self

    def compile(self, style):
        from ..colors.pipeline import compile_colors

        return compile_colors(self.document(), style)[0]

    def render(self, style, *, painterly=None):
        from ..api import render_document

        return render_document(self.document(), style, seed=self.seed, painterly=painterly)


@dataclass
class RenderJob:
    document: dict
    style: str
    seed: int = 41
    style_plan: dict | None = None
    painterly: bool | None = None

    def render(self):
        from ..api import render_document
        from ..colors.pipeline import compile_colors

        compiled, _ = compile_colors(
            self.document, self.style, style_plan=self.style_plan
        )
        return render_document(compiled, self.style, seed=self.seed, painterly=self.painterly).image


def prepare_document(document, style):
    """Resolve target-owned semantic surface patterns in their original paint order."""
    import json

    from ..api import ROOT

    doc = copy.deepcopy(document)
    requests = doc.pop("decorations", [])
    path = ROOT / style / "semantic_style.json"
    rules = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    from ..routing.appearance import policy

    explicit = {request["operation_id"] for request in requests}
    for original in doc["operations"]:
        tags = original.get("semantic", {})
        if original["id"] in explicit or original["kind"] != "fill":
            continue
        for route in policy(style).get("surface_patterns", []):
            if tags.get("object") not in route["objects"] or tags.get("part") not in route["parts"]:
                continue
            if tags.get("color_role", "base") != "base":
                continue
            points = original["points"]
            xs, ys = zip(*points)
            if min(max(xs)-min(xs), max(ys)-min(ys)) < .025:
                continue
            # A rectangular UV surface is clipped to the original silhouette.
            quad = [[min(xs),min(ys)],[max(xs),min(ys)],
                    [max(xs),max(ys)],[min(xs),max(ys)]]
            requests.append(dict(route, operation_id=original["id"], quad=quad))
            break
    for request in requests:
        rule = rules.get("decorations", {}).get(request["decoration"])
        if rule is None:
            message = (
                f"{style}: optional decoration {request['decoration']} unavailable"
            )
            if message not in doc.setdefault("diagnostics", []):
                doc["diagnostics"].append(message)
            continue
        original = next(
            o for o in doc["operations"] if o["id"] == request["operation_id"]
        )
        op = copy.deepcopy(original)
        op["id"] += "/decoration/" + request["decoration"]
        op["semantic"]["color_role"] = "pattern"
        route = next((r for r in policy(style).get("surface_patterns", [])
                      if r["decoration"] == request["decoration"]), {})
        op["opacity"] = original.get("opacity", 1) * request.get("opacity", route.get("opacity", 1))
        op["native_options"] = {
            k: rule[k]
            for k in (
                "motif",
                "motif_scale",
                "motif_jitter",
                "motif_coverage",
                "rows",
                "cols",
            )
        }
        op["native_options"].update(
            pattern_surface=request["quad"],
            motif_primary=rules["colors"][rule["primary"]],
            motif_secondary=rules["colors"][rule["secondary"]],
        )
        for key in ("rows", "cols"):
            if key in request:
                op["native_options"][key] = request[key]
        index = doc["operations"].index(original)
        doc["operations"].insert(index + 1, op)
    return doc
