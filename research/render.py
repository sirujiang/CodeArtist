"""Render a named prototype or a freshly authored scene."""

import argparse
import importlib
import json
from pathlib import Path

from PIL import Image
from planning import analyze
from prototypes import CATALOG, HARBOR, REGISTRY, build, resolve, search
from styles import ordered_styles, style_names

ROOT = Path(__file__).resolve().parent
DEFAULT_STYLE = "sunday"
STYLES = sorted(p.stem for p in (ROOT / "styles").glob("*.json"))


def style_id(label):
    """Resolve a CLI label, keeping exact custom module names authoritative."""
    if label in STYLES:
        return label
    name = label.strip().casefold()
    hits = [
        key
        for key in STYLES
        if any(value.casefold() == name for value in (key, *style_names(key)))
    ]
    if len(hits) != 1:
        raise ValueError(
            f"Choose a style ID for {label!r}: " + ", ".join(hits or STYLES)
        )
    return hits[0]


def select_styles(requested=None, all_styles=False, hue=None):
    """A single style by default. Expand the complete list only on request."""
    if all_styles and (requested or hue is not None):
        raise ValueError("Use --all separately from --style and --hue")
    if all_styles:
        return STYLES.copy()
    labels = requested or ["tonal" if hue is not None else DEFAULT_STYLE]
    selected = list(dict.fromkeys(style_id(label) for label in labels))
    if hue is not None and (selected != ["tonal"] or not 0 <= hue < 360):
        raise ValueError("--hue needs tonal alone and 0 <= hue < 360")
    return selected


def _style(style):
    if style not in STYLES:
        raise ValueError(style)
    cfg = json.loads((ROOT / "styles" / f"{style}.json").read_text(encoding="utf8"))
    return importlib.import_module("styles." + style), cfg


def _prepare(doc, size, module, cfg, hue):
    if hue is not None:
        if "hue" not in cfg or not 0 <= hue < 360:
            raise ValueError("Choose a hue in [0, 360) for a hue-enabled style")
        cfg = {**cfg, "target_hue": hue}
    scene = analyze(doc, size)
    scene["background"] = cfg.get("background") or "ffffff"
    if hasattr(module, "plan"):
        module.plan(scene, cfg)
    return scene


def plan(doc, style=DEFAULT_STYLE, size=768, *, hue=None):
    return _prepare(doc, size, *_style(style), hue)


def adapt(doc, style=DEFAULT_STYLE, size=768, seed=41, *, trace=None, hue=None):
    """Accept an installed ID or a (trusted Python module, configuration) pair."""
    layer, scene = _paint_layer(doc, style, size, seed, hue=hue)
    if trace is not None:
        trace.update(
            scene,
            style=style[0].__name__ if isinstance(style, tuple) else style,
            seed=seed,
        )
    return on_paper(layer, scene["background"])


def _paint_layer(doc, style, size, seed, *, hue=None):
    """Keep a working alpha channel for media that use negative space."""
    module, cfg = style if isinstance(style, tuple) else _style(style)
    ops = doc["operations"]
    layered = any(op.get("fine") for op in ops) and not getattr(
        module, "NATIVE_GLAZES", False
    )
    base = (
        {**doc, "operations": [op for op in ops if not op.get("fine")]}
        if layered
        else doc
    )
    scene = _prepare(base, size, module, cfg, hue)
    active = [op for op in scene["operations"] if not op["omit"]]
    layer = module.apply({**scene, "operations": active}, cfg, size, seed)
    if layered:
        import detail

        options = {**cfg, "target_hue": hue} if hue is not None else cfg
        layer = detail.apply(
            layer, ops, module.__name__.split(".")[-1], options, scene, size, seed
        )
        planned = {op["id"]: op for op in scene["operations"]}
        scene["operations"] = [planned.get(op["id"], op) for op in ops]
    return layer, scene


def on_paper(image, background):
    """Flatten transparent working paint onto an opaque stock at export time."""
    stock = Image.new("RGB", image.size, "#" + background.lstrip("#"))
    stock.paste(image, mask=image.getchannel("A"))
    return stock


def render(key, size=768, style=DEFAULT_STYLE, seed=41, *, hue=None, **params):
    return adapt(build(key, **params), style, size, seed, hue=hue)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--list-styles", action="store_true", help="Show style IDs and bilingual names"
    )
    p.add_argument("keys", nargs="*", help="Icon ID, Chinese display name or harbor")
    p.add_argument(
        "--list",
        action="store_true",
        help=f"List all {len(REGISTRY)} icon IDs and names",
    )
    p.add_argument("--category", help="Browse a section or subcategory")
    p.add_argument("--search", metavar="WORDS", help="Find icons by name, ID or tags")
    p.add_argument(
        "--style",
        action="append",
        help="ID or full Chinese/English style name. Repeat for several styles",
    )
    p.add_argument("--all", action="store_true", help="Render all installed styles")
    p.add_argument(
        "--scene", type=Path, help="Run a trusted Python drawing (.py) defining draw(d)"
    )
    p.add_argument(
        "--json", action="store_true", help="Emit catalog or rendered paths as JSON"
    )
    p.add_argument("--size", type=int, default=768)
    p.add_argument("--seed", type=int, default=41)
    p.add_argument("--out", type=Path, default=Path("out"))
    p.add_argument(
        "--trace", action="store_true", help="save geometry and paint decisions"
    )
    p.add_argument(
        "--hue", type=float, help="tonal primary hue in degrees (default 30)"
    )
    a = p.parse_args()
    if a.list_styles:
        if a.keys or a.scene or a.search is not None or a.category or a.list:
            p.error("Use --list-styles separately from rendering and icon search")
        entries = [
            {"id": key, "zh": style_names(key)[0], "en": style_names(key)[1]}
            for key in ordered_styles(STYLES)
        ]
        if a.json:
            print(json.dumps(entries, ensure_ascii=False))
        else:
            for item in entries:
                print(item["id"], item["zh"], item["en"], sep="\t")
        raise SystemExit(0)
    if a.list or a.search is not None or a.category:
        if a.keys or a.scene:
            p.error("Choose either catalog browsing or rendering")
        matches = search(a.search or "", category=a.category)
        if a.json:
            print(
                json.dumps(
                    {"styles": STYLES, "icons": [CATALOG[k] for k in matches]},
                    ensure_ascii=False,
                )
            )
        else:
            for key in matches:
                entry = CATALOG[key]
                print(
                    key,
                    entry["name"],
                    entry["category"] + "/" + entry["subcategory"],
                    sep="\t",
                )
            if not matches:
                p.error("No icons matched")
        raise SystemExit(0)
    if not (a.keys or a.scene) or (a.keys and a.scene):
        p.error("Provide icon names, --scene FILE or --search WORDS")
    if a.size < 1:
        p.error("--size must be positive")
    try:
        styles = select_styles(a.style, a.all, a.hue)
    except ValueError as exc:
        p.error(str(exc))
    if a.scene:
        from scene import load_scene

        try:
            scenes = [load_scene(a.scene)]
        except (OSError, ValueError) as exc:
            p.error(str(exc))
    else:
        ids = {}
        for key in a.keys:
            if key == "harbor":
                ids.update(dict.fromkeys(HARBOR))
                continue
            try:
                ids[resolve(key)] = None
            except KeyError as exc:
                suggestions = search(key)[:8]
                hint = " Candidates: " + ", ".join(suggestions) if suggestions else ""
                p.error(exc.args[0] + hint)
        scenes = ((key, build(key)) for key in ids)
    a.out.mkdir(parents=True, exist_ok=True)
    results = []
    for key, doc in scenes:
        for style in styles:
            trace = {} if a.trace else None
            im = adapt(doc, style, a.size, a.seed, trace=trace, hue=a.hue)
            output = a.out / f"{key}-{style}.png"
            im.save(output)
            if a.json:
                results.append(
                    {
                        "id": key,
                        "style": style,
                        "path": str(output.resolve()),
                        "size": a.size,
                        "mode": im.mode,
                        "seed": a.seed,
                    }
                )
            if trace is not None:
                output.with_suffix(".json").write_text(
                    json.dumps(trace, indent=2), encoding="utf8"
                )
    if a.json:
        print(json.dumps(results, ensure_ascii=False))
