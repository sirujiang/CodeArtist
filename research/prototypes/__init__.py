"""CodeArtist Research icon library. Keep browsing taxonomy independent of painting categories."""

from inspect import signature

from . import (
    business,
    critters,
    digital,
    harbor,
    office,
    people,
    robots,
    school,
    science,
    space,
)
from .core import Drawing
from .harbor import cat, laptop, robot

__all__ = [
    "CATALOG",
    "COLORS",
    "HARBOR",
    "NATIVE",
    "REGISTRY",
    "SECTIONS",
    "TOPICS",
    "Drawing",
    "build",
    "build_drawing",
    "cat",
    "laptop",
    "list_icons",
    "resolve",
    "robot",
    "search",
]

HARBOR = ("robot", "cat", "laptop")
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
    "patch": "273145",
}
SECTIONS = {
    "animals": (
        "动物",
        {
            "pets": "宠物",
            "forest": "森林",
            "farm": "农场",
            "safari": "野生动物",
            "birds": "鸟类",
            "aquatic": "水生动物",
        },
    ),
    "robots": (
        "机器人",
        {"bots_service": "工作助手", "bots_play": "趣味伙伴", "bots_retro": "复古机械"},
    ),
    "school": (
        "校园与文具",
        {"campus": "校园", "study": "学习", "tools": "文具", "art": "美术"},
    ),
    "science": (
        "科学与太空",
        {"space": "天文", "lab": "实验室", "physics": "物理", "biology": "生命科学"},
    ),
    "technology": (
        "数字科技",
        {"devices": "数码设备", "software": "软件开发", "cloud": "网络与通信"},
    ),
    "business": (
        "办公与商业",
        {"office": "办公", "finance": "金融", "growth": "经营与增长"},
    ),
    "people": ("人物与创意", {"people": "人物与动作", "ideas": "灵感与思考"}),
}
TOPICS = {
    topic: (section, title)
    for section, (_, topics) in SECTIONS.items()
    for topic, title in topics.items()
}
CATALOG = {}
REGISTRY = {}
NATIVE = {}
_NAMES = {}


def _register(module, entries):
    for key, (name, topic, tags, palette) in entries.items():
        if key in REGISTRY or key == "harbor" or name in _NAMES:
            raise ValueError(f"Duplicate icon id or display name: {key}, {name}")
        fn = getattr(module, key)
        section, _ = TOPICS[topic]
        args = {n: p.default for n, p in signature(fn).parameters.items() if n != "d"}
        REGISTRY[key] = fn
        _NAMES[name] = key
        NATIVE[fn] = dict(palette)
        CATALOG[key] = {
            "id": key,
            "name": name,
            "category": section,
            "subcategory": topic,
            "tags": tags.split(),
            "params": args,
        }


_register(
    harbor,
    {
        "robot": (
            "挥手机器人",
            "bots_play",
            "机器人 waving robot harbor",
            {"base": "92c4d8", "patch": "7c4227"},
        ),
        "cat": (
            "铃铛猫",
            "pets",
            "猫 猫咪 kitten bell harbor",
            {"base": "f3a24c", "patch": "7c4227"},
        ),
        "laptop": (
            "笔记本电脑",
            "devices",
            "电脑 编程 computer programming harbor",
            {"base": "bdc7d0", "patch": "7c4227"},
        ),
    },
)
for _module in (
    robots,
    critters,
    school,
    space,
    science,
    digital,
    office,
    business,
    people,
):
    _register(_module, _module.CATALOG)


def _normalize(value):
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def resolve(key):
    """Resolve an exact display name or a normalized id without fuzzy guessing."""
    result = _NAMES.get(key.strip(), _normalize(key).replace(" ", "_"))
    if result not in REGISTRY:
        raise KeyError(f"Unknown icon {key!r}. Use search() or render.py --search.")
    return result


def list_icons(category=None):
    """Return IDs in library order, optionally filtered by a section or topic."""
    if not category:
        return list(CATALOG)
    term = category.strip().casefold()
    return [
        k
        for k, m in CATALOG.items()
        if term
        in (
            m["category"],
            m["subcategory"],
            SECTIONS[m["category"]][0],
            TOPICS[m["subcategory"]][1],
        )
    ]


def search(query="", category=None):
    """Find ids by Chinese, English or tags. Multi-word queries match all terms."""
    terms = _normalize(query).split()
    found = []
    for k in list_icons(category):
        m = CATALOG[k]
        words = _normalize(
            " ".join(
                [
                    k,
                    m["name"],
                    m["category"],
                    SECTIONS[m["category"]][0],
                    m["subcategory"],
                    TOPICS[m["subcategory"]][1],
                    *m["tags"],
                ]
            )
        )
        if all(
            any(w.startswith(t) for w in words.split()) if t.isascii() else t in words
            for t in terms
        ):
            found.append(k)
    if query:
        found.sort(
            key=lambda k: _normalize(query) not in (_normalize(k), CATALOG[k]["name"])
        )
    return found


def build_drawing(key, draw, colors=None, **params):
    """Use the same drawing contract for library and project functions."""
    d = Drawing(key, {**COLORS, **(colors or {})})
    draw(d, **params)
    if not d.scene["operations"]:
        raise ValueError(f"{key}: draw(d) did not draw any parts")
    return d.scene


def build(key, colors=None, **params):
    fn = REGISTRY[resolve(key)]
    return build_drawing(fn.__name__, fn, {**NATIVE[fn], **(colors or {})}, **params)
