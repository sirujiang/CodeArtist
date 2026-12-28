"""Three fixed, unseen authored scenes. No styling or imports from reference assets."""

from .core import eye, muzzle


def robot(d, tilt=-6):
    d.scene["category"] = "mechanical"
    for x in [37, 61]:
        d.box("leg", "shade", x - 4, 68, 8, 17, 3)
        d.box("boot", "secondary", x - 9, 81, 18, 10, 4)
    d.line(
        "arm",
        "31 48 Q12 50 15 67",
        5,
        "secondary",
        purpose="structure",
        scale_width=True,
    )
    d.oval("joint", "accent", 15, 65, 4)
    d.draw("claw", "base", "9 77 Q4 65 15 65 Q25 66 21 78 17 74 17 70 13 70 12 75")
    d.line(
        "arm",
        "69 50 Q89 59 85 35",
        5,
        "secondary",
        purpose="structure",
        scale_width=True,
    )
    d.oval("joint", "accent", 85, 35, 4)
    d.draw(
        "claw", "base", "78 21 83 24 83 29 88 29 88 24 93 21 Q98 35 85 35 Q74 35 78 21"
    )
    d.box("neck", "shade", 42, 34, 15, 13, 3)
    d.box("torso", "base", 28, 43, 43, 31, 8)
    d.box("panel", "cream", 34, 50, 31, 16, 4)
    d.oval("button", "accent", 42, 58, 4.5)
    for y in [55, 58, 61]:
        d.line("vent", [(51, y), (60, y)], 1)
    with d.group(48, 28, tilt, key="head"):
        d.line("mast", "0 -12 0 -20", 1.8)
        d.oval("beacon", "gold", 0, -20, 3.5)
        d.box("receiver", "accent", -29, -5, 58, 11, 4)
        d.box("head", "base", -24, -14, 48, 29, 10)
        d.box("visor", "shade", -19, -8, 38, 17, 8, material="glass")
        for x in [-9, 9]:
            d.oval("lamp", "glint", x, 0, 2.5, 3.8)
        d.line("smile", "-3 2 Q0 5 3 2", 1.1, "cream")


def cat(d, ear=0):
    d.scene["category"] = "animal"
    d.draw("tail", "base", "63 75 Q78 79 79 64 C76 46 88 44 93 55 C99 79 83 93 60 88")
    d.draw("tail tip", "cream", "79 60 C78 45 93 43 94 61 Q88 66 79 60")
    d.oval("body", "base", 49, 68, 27, 22)
    d.oval("bib", "cream", 43, 72, 14, 17)
    d.oval("haunch", "base", 65, 79, 11, 10)
    d.oval("paw", "cream", 60, 87, 9, 4)
    for x in [29, 46]:
        d.box("foreleg", "base", x - 5, 63, 11, 27, 5)
        d.oval("paw", "cream", x, 87, 7, 5)
        for u in [-2, 2]:
            d.line("toe", [(x + u, 89), (x + u, 91)], 0.7)
    d.box("collar", "accent", 23, 53, 40, 10, 4)
    d.oval("bell", "gold", 41, 64, 4.5)
    d.line("slot", "41 64 41 68", 1)
    for side in [-1, 1]:
        with d.group(42, 0, ear * side, flip=side, key=f"ear{side}"):
            d.draw("ear", "base", "11 22 Q27 4 30 10 Q35 24 30 36")
            d.draw("lining", "blush", "18 23 27 15 28 29")
    d.draw("head", "base", "11 39 Q11 18 42 18 Q72 18 74 40 Q77 58 42 59 Q7 58 11 39")
    for x, h in [(35, 6), (42, 10), (49, 6)]:
        d.draw(
            "stripe", "patch", [(x - 2, 19), (x + 2, 19), (x, 19 + h)], material="mark"
        )
    for x in (29, 55):
        eye(d, x, 38, 3.1)
    d.oval("muzzle", "cream", 42, 47, 12, 7)
    muzzle(d, 42, 45)
    for s in (-1, 1):
        for y in (44, 48):
            d.line(
                "whisker", [(42 + s * 20, y), (42 + s * 36, y + (y - 46) * 1.3)], 1.1
            )


def laptop(d):
    d.scene["category"] = "electronic"
    d.box("shell", "base", 12, 15, 76, 55, 5)
    d.box("display", "shade", 16, 20, 68, 44, 2, material="glass")
    d.oval("camera", "ink", 50, 17.5, 1)
    d.box("window", "cream", 23, 26, 54, 33, 3)
    d.box("toolbar", "secondary", 23, 26, 54, 7, 2)
    for x, r in zip([27, 31, 35], ["accent", "gold", "leaf"]):
        d.oval("light", r, x, 29.5, 1.1, key=f"lamp-{r}", purpose="accent")
    d.line(
        "bracket",
        "43 40 36 46 43 52",
        2.5,
        "secondary",
        purpose="symbol",
    )
    d.line(
        "bracket",
        "57 40 64 46 57 52",
        2.5,
        "secondary",
        purpose="symbol",
    )
    d.line("slash", "52 38 48 54", 2.3, "accent", purpose="symbol")
    d.draw("lip", "shade", "5 80 95 80 Q95 86 89 86 11 86 Q5 86 5 80")
    d.draw("deck", "base", "12 68 88 68 95 81 5 81")
    d.draw("keyboard", "secondary", "18 70 82 70 85 75 15 75")
    for x in range(23, 82, 6):
        d.line(
            "divider",
            [(x, 70), (x + (x - 50) * 0.07, 75)],
            0.65,
            "cream",
            purpose="ornament",
        )
    d.draw("trackpad", "cream", "41 76 59 76 60 79 40 79")
