"""Public authoring facade: source palette + semantic tags + one colour weight.

Legacy Painter remains available. This facade retains authored metadata and
exposes compilation independently of raster rendering.
"""

import copy
from contextlib import contextmanager
from .primitives import Painter, RGB
from ..colors.pipeline import SCHEMA, representative, weight, style_color, compile_colors


class SemanticPainter(Painter):
    def __init__(
        self,
        style,
        *,
        source_palette=None,
        color_weight=0.4,
        unsupported_controls="error",
        source_style=None,
        source_theme=None,
        **kwargs,
    ):
        if unsupported_controls not in ("error", "warn"):
            raise ValueError("unsupported_controls must be error or warn")
        self.source_theme = copy.deepcopy(source_theme or {})
        self.style_plan = None
        self.source_style = source_style
        self.color_weight = weight(color_weight)
        self.source_palette = {**RGB, **(source_palette or {})}
        self.unsupported_controls = unsupported_controls
        self.diagnostics = []
        self._initial_options = {}
        super().__init__(style, **kwargs)

    def source_color(self, color):
        if color is None:
            from ..colors.source import source_color

            return source_color(
                getattr(self, "_semantic", None) or {}, self.source_theme
            )[0]
        value = (
            self.source_palette.get(color, color) if isinstance(color, str) else color
        )
        try:
            return representative(value)
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "Unknown source colour: " + str(color) + "; add it to source_palette"
            ) from exc

    def pigment(self, color):
        tags = getattr(self, "_semantic", None) or {}
        return style_color(self.style, self.source_color(color), tags)[0]

    def add(self, kind, color, material="paint", id=None, **kw):
        if id is None:
            self.count += 1
        tags = copy.deepcopy(getattr(self, "_semantic", None) or {})
        tags.setdefault("material", material)
        tags.setdefault("color_role", "text" if material == "lettering" else "base")
        options = self.options(kind, color, tags["material"])
        options.update(getattr(self, "_controls", {}).get(kind, {}))
        self.ops.append(
            dict(
                id=id or f"paint{self.count:05d}",
                kind=kind,
                source_color=self.source_color(color),
                semantic=tags,
                pigment=self.pigment(color),
                options=options,
                **kw,
            )
        )
        self.ops[-1]["material"] = material
        if color is not None:
            self.ops[-1]["color_hint"] = {
                "name": color if isinstance(color, str) else None,
                "rgb": self.source_color(color),
            }
        if color is None:
            self.ops[-1].pop("source_color")
        self._initial_options[self.ops[-1]["id"]] = copy.deepcopy(options)

    @contextmanager
    def object(
        self,
        category,
        object,
        material,
        part="body",
        appearance=None,
        *,
        object_id=None,
        color_role="base",
        color_weight=None,
        contrast_against=None,
        surface=None,
        light_kind=None,
        emission_strength=None,
    ):
        tags = dict(
            category=category,
            object=object,
            material=material,
            part=part,
            color_role=color_role,
        )
        if surface is not None:
            from ..routing.appearance import SURFACES
            if surface not in SURFACES:
                raise ValueError(f"Unknown semantic surface {surface!r}")
            tags["surface"] = surface
        if light_kind is not None:
            tags["light_kind"] = light_kind
        if emission_strength is not None:
            tags["emission_strength"] = weight(emission_strength)
        if contrast_against is not None:
            tags["contrast_against"] = contrast_against
        if object_id is not None:
            tags["object_id"] = object_id
        if color_weight is not None:
            tags["color_weight"] = weight(color_weight)
        # Legacy appearance names are retained as provenance, not pigment bindings.
        if appearance is not None:
            tags["appearance"] = appearance
        old = getattr(self, "_semantic", None)
        self._semantic = tags
        try:
            yield self
        finally:
            self._semantic = old

    @contextmanager
    def controls(self, **by_kind):
        kept = {}
        for kind, values in by_kind.items():
            if kind not in self.profile["operations"] or not isinstance(values, dict):
                raise ValueError("Unsupported operation/control mapping: " + kind)
            allowed = set(self.profile["option_keys"].get(kind, []))
            if self.source_style and self.source_style != self.style:
                allowed &= {
                    "opacity"
                }  # Only this control has a shared numeric contract.
            unknown = sorted(set(values) - allowed)
            if unknown:
                message = f"{self.style}/{kind}: unsupported controls {unknown}"
                if self.unsupported_controls == "error":
                    raise ValueError(message)
                if message not in self.diagnostics:
                    self.diagnostics.append(message)
            kept[kind] = {k: v for k, v in values.items() if k not in unknown}
        with super().controls(**kept):
            yield self

    def document(self):
        doc = copy.deepcopy(
            dict(
                schema=SCHEMA,
                authored_style=self.style,
                source_theme=self.source_theme,
                size=list(self.size),
                operations=self.ops,
                color_weight=self.color_weight,
                diagnostics=self.diagnostics,
            )
        )
        for op in doc["operations"]:
            allowed = set(self.profile["option_keys"].get(op["kind"], []))
            initial = self._initial_options.get(op["id"], {})
            rejected = []
            for key in list(op["options"]):
                foreign = (
                    self.source_style
                    and self.source_style != self.style
                    and key != "opacity"
                    and op["id"] in self._initial_options
                    and op["options"][key] != initial.get(key)
                )
                if key not in allowed or foreign:
                    rejected.append(key)
                    if key in initial:
                        op["options"][key] = copy.deepcopy(initial[key])
                    else:
                        del op["options"][key]
            if rejected:
                message = f"{self.style}/{op['kind']}: incompatible legacy edits {sorted(rejected)}"
                if self.unsupported_controls == "error":
                    raise ValueError(message)
                if message not in doc["diagnostics"]:
                    doc["diagnostics"].append(message)
        return doc

    def compile(self):
        return compile_colors(self.document(), self.style, style_plan=self.style_plan)[
            0
        ]

    def render_result(self):
        from ..api import render_document

        return render_document(self.compile(), self.style, seed=self.seed)

    def render(self):
        return self.render_result().image

    def tag(self, operation_id, **semantic):
        """Late tagging; no original colours or geometry are changed."""
        op = next((o for o in self.ops if o["id"] == operation_id), None)
        if op is None:
            raise KeyError(operation_id)
        op["semantic"].update(copy.deepcopy(semantic))
        return self

    def decorate_surface(self, operation_id, decoration, quad):
        """Optional native decoration; unsupported requests remain visible in diagnostics."""
        import json
        from ..api import ROOT

        path = ROOT / self.style / "semantic_style.json"
        rules = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
        rule = rules.get("decorations", {}).get(decoration)
        if not rule:
            message = f"{self.style}: decoration {decoration} is unavailable"
            if self.unsupported_controls == "error":
                raise ValueError(message)
            if message not in self.diagnostics:
                self.diagnostics.append(message)
            return self
        original = next(o for o in self.ops if o["id"] == operation_id)
        op = copy.deepcopy(original)
        op["id"] += "/decoration/" + decoration
        op["options"] = {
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
        op["options"].update(
            pattern_surface=self.xy(quad),
            motif_primary=rules["colors"][rule["primary"]],
            motif_secondary=rules["colors"][rule["secondary"]],
        )
        self.ops.append(op)
        return self

    def rect(self, x, y, w, h, c=None, mat="paint", id=None):
        return super().rect(x, y, w, h, c, mat, id)

    def poly(self, pts, c=None, mat="paint", id=None):
        return super().poly(pts, c, mat, id)

    def ell(self, x, y, rx, ry, c=None, angle=0, mat="paint", id=None):
        return super().ell(x, y, rx, ry, c, angle, mat, id)

    def line(self, pts, width, c=None, mat="detail", id=None):
        return super().line(pts, width, c, mat, id)
