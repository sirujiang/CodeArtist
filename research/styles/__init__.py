"""Display names for bundled styles. Module names remain the public IDs."""

STYLE_NAMES = {
    "sunday": ("童趣卡通", "Playful Cartoon"),
    "muji": ("酒红墨绘", "Burgundy Ink"),
    "tonal": ("单色套印", "Monochrome Print"),
    "pencil": ("浓色彩铅", "Bold Pencil"),
    "linen": ("雾感彩铅", "Misty Pencil"),
    "crayon": ("油性粉彩", "Oil Pastel"),
    "wash": ("颗粒水彩", "Grainy Watercolor"),
    "liquid": ("流光玻璃", "Liquid Glass"),
}


def style_names(key):
    """Return Chinese and English labels, falling back to an unregistered ID."""
    return STYLE_NAMES.get(key, (key, key))


def ordered_styles(keys):
    """Show related media together, then append custom styles in input order."""
    keys = list(dict.fromkeys(keys))
    return [key for key in STYLE_NAMES if key in keys] + [
        key for key in keys if key not in STYLE_NAMES
    ]
