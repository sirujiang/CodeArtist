ID = "station"
COLORS = {
    "base": "8bbdf2",
    "secondary": "4c79c5",
    "cream": "fff4d9",
    "shade": "203863",
    "ink": "172947",
    "accent": "f56846",
    "gold": "ffc245",
    "water": "74dce6",
    "patch": "283c57",
}


def draw(d):
    d.scene["category"] = "mechanical"
    d.box("base", "shade", 18, 81, 64, 10, 3)
    d.draw("tower", "base", "27 81 39 50 60 50 73 81")
    d.draw("bracket", "secondary", "41 81 48 53 54 53 59 81")
    d.box("collar", "gold", 26, 72, 48, 9, 2)
    d.oval("pivot", "secondary", 48, 55, 11)
    d.oval("bolt", "gold", 48, 55, 5)
    d.line("support", "11 39 32 14 78 61", 1.85, "shade")
    d.draw("antenna", "cream", "11 39 C26 31 59 39 78 61 C56 69 21 55 11 39")
    d.draw("reflector", "base", "11 39 C18 72 62 79 78 61 C55 57 27 48 11 39")
    d.line("rib", "23 46 Q30 61 43 66", 1.1, "secondary")
    d.line("rim", "11 39 Q46 57 78 61", 1.9, "shade")
    d.line("feed_arm", "43 50 32 14", 2.2, "shade", purpose="structure")
    with d.group(key="feed", x=32, y=15, angle=-21):
        d.box("horn", "accent", -6, -5, 12, 10, 2.5)
        d.box("tip", "gold", -3, -8, 6, 4, 1.4)
    d.line("carrier", "47 8 Q56 10 57 20", 2.15, "accent")
    d.line("signal", "45 16 Q49 17 50 22", 2.15, "accent")
