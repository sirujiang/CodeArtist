"""Scaffold a palette and editable procedural medium in an editable checkout."""
import argparse
import json
import keyword
from pathlib import Path
import re
from artstyle.colors.fitting import fit_palette

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("style_id")
    parser.add_argument("reference", type=Path)
    parser.add_argument("--name")
    args = parser.parse_args()
    key = args.style_id
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key) or keyword.iskeyword(key):
        parser.error("Use a lowercase Python identifier starting with a letter")
    here = Path(__file__).resolve().parent
    src = here.parents[2] / "engine/src/artstyle"
    profiles = src / "profiles"
    target = profiles / key
    medium = src / "media/gallery" / (key + ".py")
    if target.exists() or medium.exists():
        parser.error("Choose an unused style ID")
    model = fit_palette(args.reference, count=32)
    rgb = model["rgb"]
    if len(set(map(tuple, rgb))) < 4:
        parser.error("Use a more varied reference with at least four distinct pigments")
    def load(name):
        return json.loads((profiles / "starry_night" / name).read_text(encoding="utf8"))
    profile = load("profile.json")
    policy = load("appearance_policy.json")
    palette = {f"p{i}": c for i, c in enumerate(rgb)}
    light = [v[0] for v in model["lab"]]
    accent = max(range(len(rgb)), key=lambda i: max(rgb[i]) - min(rgb[i]))
    profile.update(id=key, display_name=args.name or key.replace("_", " ").title(),
                   native_style={"version":"1.0", "palette":palette},
                   aliases={"primary":"p0", "secondary":"p1", "accent":f"p{accent}",
                            "paper":f"p{light.index(max(light))}",
                            "ink":f"p{light.index(min(light))}"})
    policy["groups"] = {g:list(palette) for g in policy["groups"]}
    body = (here / "medium.py").read_text(encoding="utf8")
    target.mkdir()
    for name, data in [("profile",profile), ("appearance_policy",policy),
                       ("reference_color_model",model)]:
        (target / (name + ".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf8")
    with medium.open("x", encoding="utf8") as stream:
        stream.write(body)
    print("Customize the brush in", medium)

if __name__ == "__main__":
    main()
