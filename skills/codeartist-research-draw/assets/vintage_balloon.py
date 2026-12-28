ID = "vintage_balloon"
COLORS = {
    "base": "498f94",
    "secondary": "eaaa5f",
    "accent": "c3483f",
    "shade": "79432c",
    "cream": "fff0cd",
    "patch": "1e474d",
    "gold": "ea9132",
    "ink": "412928",
}


def draw(d):
    d.scene["category"] = "object"
    with d.group(key="rigging"):
        d.line("left cable", "37 65 42 82", 1.8, "shade", purpose="structure")
        d.line("right cable", "63 65 58 82", 1.8, "shade", purpose="structure")
    with d.group(key="canopy"):
        d.draw(
            "silk",
            "base",
            "50 6 C27 6 13 17 13 34 C13 51 31 60 39 69 Q50 73 61 69 C69 60 87 51 87 34 C87 17 73 6 50 6",
        )
        d.draw(
            "warm panels",
            "cream",
            "50 6 C35 6 25 18 25 34 C25 50 36 59 42 69 Q50 72 58 69 C64 59 75 50 75 34 C75 18 65 6 50 6",
            material="mark",
        )
        d.draw(
            "centre panel",
            "accent",
            "50 6 C43 6 40 18 40 34 C40 50 45 62 47 70 53 70 C55 62 60 50 60 34 C60 18 57 6 50 6",
            material="mark",
        )
        d.draw(
            "band",
            "cream",
            "13 29 Q50 46 87 29 Q88 38 82 47 Q50 61 18 47 Q12 38 13 29",
            material="mark",
        )
        d.line("gold braid", "14 29 Q50 46 86 29", 1.3, "secondary", purpose="ornament")
        d.draw(
            "skirt",
            "patch",
            "36 66 Q50 70 64 66 61 73 Q50 76 39 73",
            purpose="structure",
        )
        d.line("skirt piping", "38 67 Q50 70 62 67", 1.5, "gold", purpose="ornament")
    with d.group(key="bunting"):
        d.draw("flag one", "accent", "18 34 29 37 26 45", purpose="symbol")
        d.draw("flag two", "secondary", "31 38 43 39.5 38 49.5", purpose="symbol")
        d.draw("flag three", "gold", "44 39.5 56 39.5 50 51", purpose="symbol")
        d.draw("flag four", "accent", "57 39.5 69 38 62 49.5", purpose="symbol")
        d.draw("flag five", "secondary", "71 37 82 34 74 45", purpose="symbol")
        d.line("bunting cord", "13 32 Q50 48 87 32", 1.35, "shade", purpose="structure")
    with d.group(key="gondola"):
        d.draw(
            "wicker basket", "gold", "39 82 61 82 59 92 Q50 95 41 92", purpose="body"
        )
        d.line("left strap", "44 83 45.5 92", 1.5, "patch", purpose="ornament")
        d.line("right strap", "56 83 54.5 92", 1.5, "patch", purpose="ornament")
        d.box("rim", "patch", 37.5, 80, 25, 4.5, 1.8)
