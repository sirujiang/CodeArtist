from .core import Drawing
from .harbor import cat, laptop, robot

HARBOR = ("robot", "cat", "laptop")
REGISTRY = {fn.__name__: fn for fn in (robot, cat, laptop)}
COLORS = {
    "ink": "192740",
    "glint": "ffffff",
    "cream": "f4f8ff",
    "base": "a2d7ff",
    "secondary": "407fe8",
    "shade": "214087",
    "accent": "6d65ef",
    "gold": "ffbe38",
    "skin": "ffdbbb",
    "blush": "ff9e91",
    "leaf": "26ab84",
    "water": "53cefa",
}
NATIVE = {
    robot: {"base": "92c4d8", "patch": "7c4227"},
    cat: {"base": "f3a24c", "patch": "7c4227"},
    laptop: {"base": "bdc7d0", "patch": "7c4227"},
}


def build(key, colors=None, **params):
    fn = REGISTRY[key]
    d = Drawing(fn.__name__, {**COLORS, **NATIVE.get(fn, {}), **(colors or {})})
    fn(d, **params)
    return d.scene
