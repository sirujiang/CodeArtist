"""Reference-weighted native pigment choice with shot-stable colour locks."""

import copy
import json
from functools import lru_cache

import numpy as np

from ..core.cv import rgb_to_lab
from .pipeline import representative
from .rules import colour_distances, selection_rules


@lru_cache(maxsize=32)
def palette(style):
    from ..api import describe

    p = describe(style)
    raw = p["native_style"]["palette"]
    keys = [k for k in raw if not k.startswith("noct_")]
    values = [representative(raw[k]) for k in keys]
    labs = rgb_to_lab(np.asarray(values, np.float32)[None] / 255)[0]
    return p, keys, values, labs


def family(cfg, group, role, tags):
    """Resolve exactly one family. Lower-priority tags cannot undo the choice."""
    from ..routing.appearance import light_colors

    if role in ("contour", "eye", "text"):
        return cfg["groups"]["graphic"], "graphic"
    kind = tags.get("light_kind")
    variants = cfg.get("light_variants", {}).get(kind)
    variant = tags.get("light_variant")
    if variants and isinstance(variant, int):
        return [variants[variant % len(variants)]], "light_variant"
    if group == "light":
        return light_colors(cfg, kind) or cfg["groups"]["light"], "light"
    if role in cfg.get("role_colors", {}):
        return cfg["role_colors"][role], "role"
    obj = tags.get("object")
    pair = cfg.get("object_material_colors", {}).get(obj, {}).get(tags.get("material"))
    if pair:
        return pair, "material"
    if obj in cfg.get("objects", {}) and group not in ("sky", "water", "graphic"):
        return cfg["objects"][obj], "object"
    return cfg["groups"][group], "surface"


def select(style, hint, tags):
    from ..routing.appearance import policy, resolve_role
    from .harmony import prior

    cfg = policy(style)
    _, keys, values, labs = palette(style)
    group, role = resolve_role(cfg, tags)
    candidates, origin = family(cfg, group, role, tags)
    rules, limits = selection_rules(cfg, group, role, tags.get("light_kind"))
    full = rules["mode"] == "full_palette" and origin not in (
        "light",
        "light_variant",
        "graphic",
    )
    # A material is a prior, not an invariant hue. Resolve conflicts solely
    # from source colour and the style palette, never IDs or visible area.
    adaptive = (
        rules["mode"] == "adaptive_palette"
        and origin in ("surface", "object", "material")
        and role not in ("eye", "text", "contour", "shadow", "highlight")
        and bool(hint)
        and hint.get("rgb") is not None
        and not limits
    )
    if adaptive:
        # A name cannot restrict a supplied base colour. Keep the group
        # and ignore legacy object defaults only for eligible roles.
        candidates, origin = cfg["groups"][group], "surface"
    idx = (
        np.arange(len(keys)) if full else np.array([keys.index(k) for k in candidates])
    )
    lum = labs[idx, 0]
    for bound, compare in [
        ("max_quantile", np.less_equal),
        ("min_quantile", np.greater_equal),
    ]:
        if bound in limits:
            valid = compare(labs[idx, 0], np.quantile(lum, limits[bound]))
            if valid.any():
                idx = idx[valid]
    reason = f"{origin}/{group}/{role}"
    if len(idx) == 1 and not adaptive:
        return keys[idx[0]], reason
    hint = hint or {}
    name = hint.get("name")
    rgb = hint.get("rgb")
    # Named choices remain exact for open palettes and name-only calls.
    # A source-style name like "sky" is otherwise just a colour hint.
    if (
        rules["native_name_first"]
        and name in keys
        and keys.index(name) in idx
        and (full or rgb is None)
    ):
        return name, reason + "/named"
    rarity, curve, dominant = prior(style)
    field = (
        group in ("sky", "water", "ground")
        or role == "background"
        or tags.get("depth") == "background"
    )
    accent = role in ("highlight", "accent", "flower") or group in (
        "food",
        "light",
        "graphic",
    )
    if rgb is None:
        target = dominant.copy()
        if role in ("eye", "contour", "shadow"):
            target[0] = curve[5]
        if role in ("highlight", "light") or group == "light":
            target[0] = curve[96]
    else:
        from .pipeline import rgb as validate_rgb

        rgb = validate_rgb(rgb)
        if full:
            exact = [i for i in idx if values[i] == rgb]
            if exact:
                return keys[exact[0]], reason + "/sample"
        target = rgb_to_lab(np.float32([[rgb]]) / 255)[0, 0]
    # Fixed, reference-derived value curve. No frame-by-frame normalization.
    chroma = float(np.linalg.norm(target[1:]))
    vivid = np.clip((chroma - 20.0) / 27.0, 0.0, 1.0) if not field else 0.0
    amount = 0.0 if accent else (0.50 if field else 0.24) * (1 - vivid)
    original = target.copy()
    target[0] += amount * (curve[round(target[0])] - target[0])
    target[1:] += amount * (dominant[1:] - target[1:])
    if adaptive:
        # Stay with the original family unless the mismatch is perceptible.
        # Only borrow pigments, never their material, emission or brush settings.
        error = colour_distances(labs, original, rules)
        margin = rules["semantic_penalty"]
        if float(error[idx].min() - error.min()) > margin:
            idx = np.arange(len(keys))
            full = True
    score = colour_distances(labs[idx], target, rules)
    score += rarity[idx] * (0.25 if accent else 5.2 if field else 1.65) * (1 - vivid)
    if vivid > 0:
        # Soft angular affinity favours a suitable chromatic note over a
        # closer neutral. It cannot add a pigment outside the selected family.
        ab = labs[idx, 1:]
        alignment = (ab @ original[1:]) / (
            np.maximum(14.0, np.linalg.norm(ab, axis=1)) * chroma
        )
        score += vivid * 28 * (1 - alignment)
    if name in keys and rules["native_name_first"]:
        score -= np.array([16 if keys[k] == name else 0 for k in idx])
    if full:
        score += np.asarray(
            [0 if keys[i] in candidates else rules["semantic_penalty"] for i in idx]
        )
    # Stable tie-breaking even when profile dictionaries are reordered.
    pick = min(range(len(idx)), key=lambda k: (float(score[k]), keys[idx[k]]))
    if adaptive and keys[idx[pick]] not in candidates:
        reason += "/palette-rescue"
    return keys[idx[pick]], reason + "/reference"


def matches(previous, signature):
    """Hold small RGB noise against the original lock; never accumulate drift."""
    if previous == signature:
        return True
    if not previous:
        return False
    old, new = json.loads(previous), json.loads(signature)
    if old.get("tags") != new.get("tags"):
        return False
    a, b = old.get("hint") or {}, new.get("hint") or {}
    if a.get("name") != b.get("name") or a.get("rgb") is None or b.get("rgb") is None:
        return False
    from .pipeline import rgb

    lab = rgb_to_lab(np.float32([[rgb(a["rgb"]), rgb(b["rgb"])]]) / 255)[0]
    return float(np.linalg.norm(lab[0] - lab[1])) <= 3.0


def plan(document, style, locked_plan=None):
    from .palette import style_color_model, palette_id

    p, _, _, _ = palette(style)
    if locked_plan and locked_plan.get("style") != style:
        raise ValueError("Palette plan style mismatch")
    from ..routing.appearance import policy

    cfg = policy(style)
    model = style_color_model(style)
    policy_snapshot = {
        "planner": "reference-v2",
        "palette_id": palette_id(model),
        "rules": copy.deepcopy(cfg),
        "palette": copy.deepcopy(p["native_style"]["palette"]),
    }
    trusted = (
        locked_plan
        if locked_plan and locked_plan.get("selection_policy") == policy_snapshot
        else {}
    )
    fixed = copy.deepcopy(trusted.get("selected", {}))
    values = {}
    memo = {}
    warnings = []
    reused = 0
    if locked_plan and not trusted:
        warnings.append("Palette policy or reference changed. Rebuilt the colour plan.")
    for op in document["operations"]:
        hint = op.get("color_hint")
        tags = op.get("semantic", {})
        if "material" not in tags and op.get("material"):
            tags = {**tags, "material": op["material"]}
        signature = json.dumps(
            {
                "hint": hint,
                "tags": {k: v for k, v in tags.items() if k != "color_weight"},
            },
            sort_keys=True,
        )
        if op["id"] in fixed and matches(fixed[op["id"]].get("signature"), signature):
            reused += 1
            item = fixed[op["id"]]
            if item["native_pigment"] not in p["native_style"]["palette"]:
                raise ValueError("Unknown locked pigment")
        else:
            # IDs remain part of the lock signature but do not select paint.
            sample = json.dumps(
                [
                    hint,
                    {
                        k: v
                        for k, v in tags.items()
                        if k not in ("object_id", "color_weight")
                    },
                ],
                sort_keys=True,
            )
            if sample not in memo:
                memo[sample] = select(style, hint, tags)
            key, reason = memo[sample]
            item = {
                "signature": signature,
                "native_pigment": key,
                "rgb": representative(p["native_style"]["palette"][key]),
                "reason": reason,
            }
            fixed[op["id"]] = item
        values[op["id"]] = copy.deepcopy(item)
    from .composition import allocate

    changes = allocate(document, values, fixed, trusted.get("selected", {}), p, cfg)
    report = {
        "mode": "reference_harmony",
        "palette_id": policy_snapshot["palette_id"],
        "source_rgb_used": False,
        "reused_locks": reused,
        "lock_delta_e76": 3.0,
        "color_hint_used": True,
        "warnings": warnings,
        "composition_changes": changes,
        "note": "Reference distribution and frozen hints select native pigments; source RGB is only blended below weight 1.",
    }
    return (
        values,
        report,
        {"style": style, "selected": fixed, "selection_policy": policy_snapshot},
    )
