"""Animal stickers. Each silhouette is laid out on the 100-unit design square."""

from .core import eye, muzzle

_SIDES = (-1, 1)


def _eyes(d, x, y, span, r=2.8, cheek=True, closed=False):
    for side in _SIDES:
        with d.group(x + span * side, y, key=f"gaze{side}"):
            if cheek:
                d.oval(
                    "cheek",
                    "blush",
                    side * 3.6,
                    5.1,
                    r * 1.21,
                    r * 0.63,
                    purpose="accent",
                    material="mark",
                )
            if closed:
                d.line("eye", "-3 1 Q0 -3.5 3 1", 1.7, purpose="symbol")
            else:
                eye(d, 0, 0, r)


def _face(d, x, y, span, r=2.8, *, closed=False):
    with d.group(x, y, key="expression"):
        _eyes(d, 0, 0, span, r, True, closed)
        muzzle(d, 0, 4)


def _pads(d, x, y, span, role="base", scale=1):
    for side in _SIDES:
        with d.group(x + side * span, y, -side * 22, scale=scale, key=f"foot{side}"):
            d.oval("paw", role, 0, 0, 10, 12)
            d.oval("pad", "blush", 0, 3, 5.6, 4, purpose="accent")
            for t in [-1, 0, 1]:
                d.oval(
                    "toe",
                    "blush",
                    t * 4.4,
                    abs(t) * 1.7 - 5.8,
                    1.65,
                    2,
                    purpose="ornament",
                )


def _ears(d, x, y, span, r, role="base", inner="blush"):
    for side in _SIDES:
        with d.group(x + span * side, y, key=f"ear{side}"):
            d.oval("ear", role, 0, 0, r)
            if inner:
                d.oval("lining", inner, 0, 0, r * 0.57, purpose="accent")


def _nut(d, x, y, angle=0):
    with d.group(x, y, angle, key="acorn"):
        d.draw("nut", "secondary", "-11 -3 Q-12 10 0 14 Q12 10 11 -3")
        d.line("stem", "0 -9 Q-1 -14 4 -15", 2)
        d.draw("cap", "shade", "-13 -3 C-14 -15 14 -15 13 -3 Q0 2 -13 -3")
        d.line("shine", "-6 2 Q-6 5 -3 7", 1.5, "cream", purpose="ornament")


def _leaf(d, x, y, a=0, scale=1):
    with d.group(x, y, a, scale=scale):
        d.draw("leaf", "leaf", "0 0 Q0 -11 16 -9 Q13 3 0 0")
        d.line("vein", "0 0 9 -5", 0.84, "cream", purpose="ornament")


def panda(d):
    d.scene["category"] = "animal"
    d.draw("body", "patch", "23 54 Q12 70 22 83 Q47 97 73 85 Q83 70 72 53")
    d.oval("bib", "cream", 47, 74, 21, 15)
    with d.group(45, 37, 2, key="head"):
        _ears(d, 0, -18, 23, 10.5, "patch", None)
        for side in _SIDES:
            d.oval("lining", "blush", side * 23, -17, 5, 5, material="mark")
        d.draw(
            "head",
            "cream",
            "-31 7 C-30 -12 -18 -27 0 -27 C18 -27 29 -12 31 7 C36 32 -36 32 -31 7",
        )
        for side in _SIDES:
            with d.group(side * 15, 6, side * -37, key=f"mask{side}"):
                d.oval("mask", "patch", 0, 0, 7.3, 9.2, material="mark")
                d.oval("eye ring", "glint", -side * 2, -0.4, 3.7, 4)
                eye(d, -side * 2, -0.4, 2.8)
            d.oval(
                "cheek",
                "blush",
                side * 19,
                12,
                4,
                2.4,
                purpose="accent",
                material="mark",
            )
        muzzle(d, 0, 9)
    with d.group(48, 72, 60, key="bamboo"):
        d.box("stem", "leaf", -2, -25, 4, 52, 1.5)
        for t in (-14, 3, 17):
            d.line("node", [(-2, t), (2, t)], 1.3, "cream", purpose="ornament")
        _leaf(d, 0, -24, -64, 1.08)
        _leaf(d, 1, -23, -19, 1.16)
    d.draw("arm", "patch", "23 59 Q27 56 35 61 Q48 67 45 74 Q43 81 28 77 Q13 72 23 59")
    d.draw("arm", "patch", "65 60 Q72 57 70 64 Q67 76 54 78 Q46 78 48 72 Q50 67 65 60")
    for side in _SIDES:
        with d.group(46 + side * 24, 81, side * 25, key=f"foot{side}"):
            d.oval("paw", "patch", 0, 0, 8.3, 10)
            d.oval("pad", "blush", 0, 2, 3.5, 4.6, purpose="accent")
            for t in (-1, 0, 1):
                d.oval(
                    "toe", "blush", t * 3.4, abs(t) - 5, 1.2, 1.6, purpose="ornament"
                )


def rabbit(d):
    d.scene["category"] = "animal"
    d.draw("tail", "cream", "65 73 Q69 69 76 70 Q82 71 80 77 Q82 84 70 84")
    d.draw("body", "base", "29 58 C12 78 26 92 47 89 C73 92 83 71 64 56")
    with d.group(47, 47.5, 7, key="head"):
        for side in _SIDES:
            with d.group(side * 10.8, -12, side * 23, key=f"ear{side}"):
                d.draw("ear", "base", "-8 4 C-16 -36 15 -38 9 -9 Q8 -3 5 3")
                d.draw(
                    "lining",
                    "blush",
                    "-4 -1 C-8 -24 9 -27 4 -1",
                    purpose="accent",
                    material="mark",
                )
        d.draw(
            "head",
            "base",
            "-25 4 C-26 -26 24 -26 25 2 Q29 9 24 13 Q19 19 0 19 Q-29 19 -25 4",
        )
        _face(d, 0, 1, 10.7, 2.8)
    with d.group(46, 72.5, 55, key="carrot"):
        _leaf(d, 0, -10, -30, 0.73)
        _leaf(d, 0, -10, -95, 0.65)
        _leaf(d, 0, -10, -64, 0.78)
        d.draw(
            "carrot",
            "gold",
            "-10 -4 C-10 -17 10 -17 10 -4 Q10 4 3 18 Q0 22 -3 18 Q-10 4 -10 -4",
        )
        for y in (-3, 4, 10):
            d.line(
                "crease",
                [(-8 + y * 0.3, y), (-4 + y * 0.25, y - 0.6)],
                1.1,
                "accent",
                purpose="ornament",
            )
    d.draw(
        "paw",
        "base",
        "26 68 Q27 59 35 63 Q41 66 37 68 Q39 71 36 71 Q36 76 29 74 Q25 73 26 68",
    )
    d.draw("paw", "base", "65 63 Q73 71 63 75 Q55 78 55 74 Q52 74 53 71 Q48 66 65 63")
    with d.group(43, 73, 6, scale=0.83, key="lap"):
        _pads(d, 0, 10, 18, "base", 0.98)


def puppy(d):
    d.scene["category"] = "animal"
    d.draw("tail", "base", "64 78 Q81 78 80 68 C80 58 89 62 88 71 Q88 83 67 83")
    d.draw("body", "base", "27 59 Q15 84 40 87 Q72 95 76 80 Q80 71 68 55")
    d.draw("bib", "skin", "28 60 Q30 97 52 84 Q58 73 58 63")
    for side in _SIDES:
        with d.group(40, 0, flip=side, key=f"leg{side}"):
            d.draw(
                "paw", "base", "4 69 Q6 73 4 81 Q1 91 8 89 Q14 91 17 87 Q20 81 17 69"
            )
            for x in (8, 12):
                d.line("toe", [(x, 86), (x + 0.5, 89)], 0.9, purpose="ornament")
    d.draw("collar", "accent", "24 55 Q45 63 68 54 66 66 Q44 74 25 66")
    d.oval("charm", "gold", 40, 70, 3.5, 4)
    with d.group(47, 39, 7, key="head"):
        d.draw("head", "base", "-30 4 C-30 -36 29 -34 31 3 Q35 27 0 27 Q-33 27 -30 4")
        for side in _SIDES:
            with d.group(0, 0, flip=side, key=f"ear{side}"):
                d.draw(
                    "ear",
                    "patch",
                    "15 -21 C27 -30 45 -5 41 5 Q39 12 32 11 Q26 11 24 2 Q21 -13 15 -21",
                )
        d.draw(
            "blaze",
            "skin",
            "-3 -5 Q0 -13 3 -5 Q4 7 10 9 C23 19 5 23 0 22 C-22 22 -17 13 -10 9 Q-4 7 -3 -5",
            material="mark",
        )
        for side in _SIDES:
            eye(d, side * 13, 5, 2.9)
            d.oval(
                "cheek",
                "blush",
                side * 19,
                10,
                4.1,
                2.2,
                purpose="accent",
                material="mark",
            )
        d.draw("tongue", "blush", "-4 11 C-5 20 5 20 4 11", purpose="accent")
        muzzle(d, 0, 8)


def frog(d):
    d.scene["category"] = "aquatic"
    d.draw("lily pad", "leaf", "8 81 C8 68 87 66 92 78 73 82 89 86 C71 95 8 96 8 81")
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"leg{side}"):
            d.draw(
                "leg",
                "base",
                "17 65 C32 49 46 65 31 75 Q38 79 30 80 Q30 84 23 82 Q15 79 17 65",
            )
    d.draw("body", "base", "25 48 Q25 82 50 81 Q75 82 75 48")
    d.oval("bib", "skin", 50, 74, 10, 7, material="mark")
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"foot{side}"):
            d.draw(
                "wrist",
                "base",
                "8 58 Q12 66 9 77 Q5 85 12 81 Q15 89 18 82 Q25 86 22 78 Q28 66 25 57",
            )
    d.draw(
        "head",
        "base",
        "20 32 C12 15 30 3 40 19 Q50 17 60 19 C70 3 88 15 80 32 C94 51 78 65 50 64 C22 65 6 51 20 32",
    )
    for side in _SIDES:
        d.oval("eye", "ink", 50 + side * 18, 25, 5.1, 5.3, purpose="accent")
        d.oval("catchlight", "glint", 48.3 + side * 18, 23, 1.55, purpose="accent")
        d.oval(
            "cheek",
            "blush",
            50 + side * 21,
            45,
            4.8,
            3.3,
            purpose="accent",
            material="mark",
        )
    d.line("smile", "42 45 Q45 49 50 45 Q55 49 58 45", 1.8, purpose="symbol")


def bear(d):
    d.scene["category"] = "animal"
    d.oval("tail", "base", 76, 77, 5, 5)
    d.draw("body", "base", "28 53 Q14 85 48 89 Q84 94 71 54")
    with d.group(48, 37, 5, key="head"):
        _ears(d, 0, -18, 22, 10, "base", "skin")
        d.draw("head", "base", "-29 5 C-29 -32 28 -33 29 4 Q32 24 0 24 Q-33 24 -29 5")
        d.oval("muzzle", "cream", -2, 10, 9, 7.6, material="mark")
        _face(d, -2, 4, 12.5, 2.65)
    with d.group(43, 74, 4, key="honey"):
        d.draw(
            "jar",
            "secondary",
            "-13 -13 C-21 -1 -16 12 -11 13 Q0 16 11 13 C16 12 21 -1 13 -13",
        )
        d.draw(
            "honey",
            "gold",
            "-14 -13 14 -13 Q17 -4 10 -5 Q4 -9 5 -1 Q4 7 0 0 Q1 -11 -7 -5 Q-16 -1 -14 -13",
        )
        d.oval("lip", "cream", 0, -13, 15, 4)
        d.oval("nectar", "gold", 0, -13, 11, 2)
    d.draw(
        "arm",
        "base",
        "23 56 Q28 54 30 60 Q33 66 30 67 Q30 71 26 70 Q22 73 20 68 Q17 61 23 56",
    )
    d.draw(
        "arm",
        "base",
        "66 57 Q73 62 67 69 Q64 73 55 74 Q49 74 51 71 Q47 68 51 66 Q50 63 56 63 Q61 62 66 57",
    )
    for side in _SIDES:
        with d.group(43 + side * 20, 83, side * 32, key=f"foot{side}"):
            d.oval("paw", "base", 0, 0, 7.7, 9.2)
            d.oval("pad", "gold", 0, 2, 4, 4.8, purpose="accent")
            for x in (-3, 0, 3):
                d.oval("toe", "gold", x, abs(x) * 0.35 - 5, 1, 1.4, purpose="ornament")


def hedgehog(d):
    d.scene["category"] = "animal"
    d.draw(
        "quills",
        "patch",
        "17 37 Q12 27 23 24 Q21 17 32 18 Q32 11 44 13 Q50 5 54 13 Q65 7 64 15 Q78 12 74 20 Q86 20 81 27 Q92 30 86 35 Q96 41 89 45 Q97 52 90 55 Q95 65 88 64 Q90 76 84 73 Q82 84 77 81 Q73 91 68 86 Q60 94 54 87 28 79",
    )
    for x, y in [
        (31, 23),
        (43, 19),
        (58, 19),
        (70, 25),
        (77, 35),
        (82, 45),
        (83, 56),
        (79, 67),
    ]:
        d.line("quill", [(x, y), (x + 3, y + 3)], 1.4, "cream", purpose="ornament")
    with d.group(39, 43, 9, key="head"):
        _ears(d, 3, -14, 21, 7, "skin", "blush")
    d.draw(
        "body",
        "skin",
        "14 40 Q16 21 35 26 33 23 Q39 23 43 27 Q52 26 58 31 Q76 44 73 70 Q75 94 45 89 Q9 87 14 58 Q9 54 13 50 Q8 47 14 40",
    )
    with d.group(36, 45, 9, key="face"):
        _eyes(d, 0, 0, 11.5, 2.9)
        d.oval("tongue", "blush", 0, 8, 2.6, 2.8, purpose="accent")
        muzzle(d, 0, 3)
    with d.group(31, 72, -8, key="fruit"):
        d.draw(
            "berry",
            "accent",
            "-14 -4 Q-13 -16 0 -12 Q14 -16 15 -4 Q16 11 0 16 Q-16 12 -14 -4",
        )
        d.draw(
            "calyx",
            "leaf",
            "0 -13 Q9 -19 8 -13 Q16 -8 4 -9 Q2 -1 -3 -8 Q-17 -7 -8 -13 Q-9 -18 0 -13",
        )
        for x, y in [(0, -2), (6, 2), (-6, 2), (0, 7)]:
            d.oval("seed", "gold", x, y, 0.9, 1.5, purpose="ornament")
    d.draw("paw", "skin", "14 58 Q18 58 18 61 Q22 62 19 65 Q21 70 15 69 Q9 66 14 58")
    d.draw("paw", "skin", "54 59 Q44 58 44 62 Q40 63 43 66 Q41 69 46 70 Q58 73 59 65")
    for x, y in ((19, 81), (45, 84)):
        with d.group(x, y, -27):
            d.oval("foot", "skin", 0, 0, 6.4, 8.7)
            d.oval("pad", "blush", 0, 2, 3.5, 4.4, purpose="accent")
            for t in (-1, 0, 1):
                d.oval("toe", "blush", t * 3, abs(t) - 4.3, 1, 1.5, purpose="ornament")


def koala(d):
    d.scene["category"] = "animal"
    d.oval("tail", "base", 19, 76, 6)
    d.draw("body", "base", "26 50 Q1 88 40 88 Q81 91 65 54")
    with d.group(45.5, 37, -5, scale=0.965, key="head"):
        for side in _SIDES:
            with d.group(0, 0, flip=side, key=f"ear{side}"):
                d.draw(
                    "ear", "base", "14 -13 C26 -37 49 -13 37 -1 Q38 4 34 4 Q33 13 21 8"
                )
                d.draw(
                    "lining",
                    "skin",
                    "17 -7 C21 -18 36 -15 32 -5 Q34 0 30 0 Q28 5 22 3",
                    material="mark",
                )
        d.draw(
            "head",
            "base",
            "-24 5 Q-23 -21 -5 -20 Q-2 -25 1 -21 Q6 -25 7 -20 Q22 -19 24 5 C25 29 -29 27 -24 5",
        )
        _eyes(d, 0, 5, 11.4, 2.5)
        d.draw("nose", "ink", "-5 8 C-5 -2 5 -2 5 8 C5 14 -5 14 -5 8")
        d.line("smile", "-3 14 Q0 17 3 14", 1.3, purpose="symbol")
    with d.group(61, 68, 29, key="branch"):
        d.draw("trunk", "secondary", "-7 -21 Q-8 1 -6 22 Q1 25 7 22 Q8 -1 7 -21")
        d.oval("ring", "secondary", 0, -21, 7, 3)
        d.line("grain", "-4 -21 Q0 -23 4 -21", 0.9, purpose="ornament")
        d.line("grain", "3 -12 Q2 3 4 18", 1.2, purpose="ornament")
        _leaf(d, 6, -10, 17, 0.85)
        _leaf(d, 6, -10, -43, 1.03)
    d.draw(
        "arm",
        "base",
        "30 63 Q35 59 44 62 Q49 64 55 63 Q59 63 57 67 Q60 70 56 71 Q57 77 45 73 Q30 75 30 63",
    )
    d.draw("paw", "base", "75 61 Q82 65 76 70 Q72 74 71 70 Q68 70 70 66 Q70 61 75 61")
    for x, y in ((37, 81), (70, 79)):
        with d.group(x, y, 31):
            d.oval("foot", "base", 0, 0, 8, 9.5)
            d.oval("pad", "blush", 0, 2, 3.6, 4.6, purpose="accent")
            for t in (-1, 0, 1):
                d.oval(
                    "toe", "blush", t * 3.5, abs(t) - 4.7, 1.2, 1.5, purpose="ornament"
                )


def penguin(d):
    d.scene["category"] = "aquatic"
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"wing{side}"):
            d.draw("flipper", "shade", "20 56 Q30 57 36 48 C46 35 47 59 24 68")
    d.draw(
        "body",
        "shade",
        "23 41 Q21 18 50 20 Q78 18 77 42 C74 58 91 90 50 89 Q17 89 23 64 Q25 57 23 41",
    )
    d.draw(
        "bib",
        "cream",
        "50 37 C36 19 11 52 35 57 Q18 85 50 86 Q82 85 65 57 C89 52 64 19 50 37",
    )
    _eyes(d, 50, 44, 10.7, 3)
    d.draw("beak", "gold", "44 48 Q50 41 56 48 Q50 56 44 48", purpose="accent")
    d.line("mouth", "45 48 Q50 50 55 48", 1.1)
    with d.group(50, 26, 7, key="cap"):
        d.draw(
            "bobble",
            "cream",
            "7 -10 Q4 -15 9 -16 Q9 -21 13 -19 Q16 -22 19 -18 Q25 -18 23 -13 Q27 -7 18 -6",
        )
        d.draw("cap", "water", "-26 7 Q-23 -11 0 -12 Q23 -13 27 7 Q0 -6 -26 7")
        d.draw(
            "rim",
            "water",
            "-28 7 Q-27 -3 -2 -6 Q26 -5 28 7 Q30 17 23 12 Q4 -4 -23 12 Q-29 17 -28 7",
        )
        for i in (-2, -1, 0, 1, 2):
            with d.group(10 * i, 2.1 * i * i, 14 * i):
                d.line("rib", "0 -4 0 1", 1.25, purpose="ornament")
    d.draw(
        "scarf", "accent", "26 52 Q48 59 73 52 Q79 56 74 62 Q52 69 26 62 Q21 56 26 52"
    )
    d.draw(
        "tassel",
        "accent",
        "57 55 Q62 53 67 54 Q71 61 72 71 69 70 67 73 64 71 61 74 Q59 58 57 55",
    )
    d.line("band", "61 65 70 63", 1.6, "cream", purpose="ornament")
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"foot{side}"):
            d.draw(
                "foot", "gold", "8 87 Q7 79 12 83 Q15 77 18 83 Q24 81 21 87 Q17 95 9 91"
            )


def chick(d):
    d.scene["category"] = "animal"
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"foot{side}"):
            d.draw("foot", "gold", "10 82 Q3 90 11 89 Q14 95 17 90 Q27 94 20 83")
    d.draw(
        "body",
        "base",
        "18 52 C16 36 24 17 45 14 Q40 8 46 9 Q49 3 52 10 Q61 7 56 14 C78 16 85 40 82 54 C91 98 8 98 18 52",
    )
    for side in _SIDES:
        with d.group(50, 0, flip=side, key=f"wing{side}"):
            d.draw(
                "wing",
                "base",
                "23 55 Q29 53 34 44 Q40 37 39 48 Q39 51 37 54 Q44 55 36 61 Q41 69 29 68 Q23 67 21 62",
            )
    _eyes(d, 50, 43, 12.3, 3.3)
    d.draw("beak", "gold", "43 49 Q50 40 57 49 Q51 58 43 49", purpose="accent")
    d.line("mouth", "44 49 Q50 51 56 49", 1.15)


def pig(d):
    d.scene["category"] = "animal"
    d.line(
        "tail",
        "66 79 C87 86 89 70 82 73 C75 78 96 85 90 69",
        2.6,
        "blush",
        purpose="structure",
    )
    d.draw("body", "base", "29 50 Q12 65 23 86 Q36 90 57 90 Q79 90 74 72 Q73 63 61 54")
    d.draw("leg", "base", "51 76 Q59 67 68 72 Q75 81 65 87 Q59 92 50 90 Q44 87 51 76")
    d.line("haunch", "53 78 Q57 72 63 73", 1.0, purpose="line")
    for x in (29, 45):
        with d.group(x, 0, key=f"foreleg{x}"):
            d.draw("paw", "base", "-7 70 Q-8 80 -6 88 Q0 91 6 89 8 72")
            d.draw(
                "hoof",
                "patch",
                "-6 86 Q-3 88 0 86 Q4 88 6 86 Q6 93 0 90 Q-7 92 -6 86",
            )
    with d.group(41, 39, 9, key="head"):
        for side in _SIDES:
            with d.group(0, 0, flip=side, key=f"ear{side}"):
                d.draw("ear", "base", "12 -20 Q22 -30 31 -28 Q36 -19 29 -8")
                d.draw(
                    "lining",
                    "blush",
                    "18 -20 Q24 -25 29 -24 Q29 -17 26 -13",
                    material="mark",
                )
        d.draw("head", "base", "-31 6 C-29 -36 26 -36 31 5 C36 36 -35 36 -31 6")
        _eyes(d, -3, 5, 14, 2.95)
        d.draw("snout", "blush", "-13 10 C-12 1 5 1 6 10 Q7 18 -4 15 Q-14 18 -13 10")
        for x in (-7.5, 0):
            d.oval("nostril", "ink", x, 10.2, 1.25, 1.95)


def fox(d):
    d.scene["category"] = "animal"
    d.draw("tail", "gold", "42 88 C24 99 10 89 11 70 Q11 60 9 57 C7 51 31 52 40 76")
    d.draw(
        "tip",
        "skin",
        "11 71 Q11 60 9 57 C7 51 24 53 32 64 Q31 70 28 73 25 69 Q23 76 20 76 17 72 Q14 76 11 71",
    )
    d.draw("body", "base", "39 47 Q77 41 82 65 C96 85 79 92 55 91 Q22 93 39 47")
    d.oval("bib", "skin", 54, 73, 15, 17)
    with d.group(53, 40, -3, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "base", "6 -18 Q24 -39 29 -29 Q33 -17 27 -4")
                d.draw(
                    "tip",
                    "patch",
                    "10 -22 Q25 -38 29 -29 Q31 -25 30 -17 Q21 -23 15 -16",
                    material="mark",
                )
                d.draw(
                    "lining",
                    "skin",
                    "14 -17 Q19 -23 24 -24 Q26 -18 23 -8",
                    purpose="accent",
                )
        d.draw("head", "base", "-31 0 C-26 -32 26 -32 31 0 Q35 18 0 20 Q-35 18 -31 0")
        d.draw(
            "cheeks",
            "glint",
            "-32 1 Q-25 -3 -12 2 Q0 7 12 2 Q25 -3 32 1 Q37 4 31 7 Q35 8 28 12 Q18 20 0 20 Q-18 20 -28 12 Q-35 8 -31 7 Q-37 4 -32 1",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"gaze{s}"):
                d.line("eye", "9 2 Q12 -3 15 2", 2.5, purpose="symbol")
                d.oval("brow", "blush", 12, -8, 2.1, 1.1, material="mark")
                d.oval(
                    "cheek", "blush", 17, 7, 4, 2.6, purpose="accent", material="mark"
                )
        d.draw("tongue", "blush", "-3 10 Q0 18 3 10 0 8")
        muzzle(d, 0, 6.5)
    for s in _SIDES:
        with d.group(54, 72, flip=s, key=f"limb{s}"):
            d.draw("arm", "base", "17 -14 C28 -4 22 6 11 2 Q8 -8 17 -14")
            with d.group(15, 12, 24, key="foot"):
                d.draw(
                    "foot",
                    "patch",
                    "-8 0 Q-8 -8 -5 -7 Q-4 -11 0 -8 Q3 -11 5 -7 Q8 -8 8 0 C9 12 -9 12 -8 0",
                )
                d.oval("pad", "skin", 0, 2, 3.9, 4.6, purpose="accent")
    with d.group(52, 60, key="mug"):
        d.draw("handle", "leaf", "9 1 C21 -5 24 11 10 12 10 8 Q19 6 14 3 10 5")
        d.draw("cup", "leaf", "-11 0 Q0 -4 11 0 10 15 C10 22 -10 22 -10 15")
        d.oval("rim", "leaf", 0, 0, 11, 3.2)
        d.oval("tea", "patch", 0, 0, 8.3, 1.7)
        d.draw(
            "heart", "glint", "0 14 C-11 7 -3 3 0 7 C4 3 10 7 0 14", purpose="accent"
        )
        for s in _SIDES:
            with d.group(0, -s, flip=s, key=f"grip{s}"):
                d.draw(
                    "paw",
                    "patch",
                    "13 6 C19 8 18 17 11 16 Q7 16 9 13 Q6 12 9 10 Q7 6 13 6",
                )


def cow(d):
    d.scene["category"] = "animal"
    d.line("tail", "71 71 Q86 71 88 60", 2)
    d.draw("tuft", "patch", "86 64 Q79 61 90 54 Q94 61 86 64")
    for x in (32, 65):
        with d.group(x, 83, key=f"leg{x}"):
            d.draw("leg", "base", "-6 -12 6 -11 Q7 1 4 4 Q0 6 -5 4")
            d.draw("hoof", "patch", "-5 0 5 -1 4 4 Q0 6 -5 4")
    d.draw(
        "body",
        "base",
        "28 51 C69 49 88 56 79 88 Q78 92 67 90 Q65 86 66 80 Q55 84 51 82 48 90 Q42 93 36 90 36 78 Q23 74 28 51",
    )
    d.draw("mark", "patch", "58 54 Q69 54 75 60 C74 70 53 66 58 54", material="mark")
    d.draw("mark", "patch", "66 80 Q67 75 72 78 Q76 81 75 87 66 86", material="mark")
    d.draw("hoof", "patch", "36 85 Q42 88 49 85 48 90 Q42 93 36 90")
    d.draw("hoof", "patch", "66 85 Q73 87 80 85 79 89 Q77 92 67 90")
    d.line("knee", "36 79 36 75", 1.1)
    d.line("knee", "51 82 53 76", 1.2)
    with d.group(40, 41, 6, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "blush", "15 -19 C23 -27 32 -21 37 -17 Q38 -9 23 -9")
                d.draw("cap", "patch", "15 -19 C23 -27 32 -21 37 -17 Q29 -19 20 -15")
                d.draw(
                    "horn",
                    "gold",
                    "8 -20 Q15 -24 14 -30 C15 -36 23 -24 17 -18",
                    purpose="structure",
                )
        d.draw(
            "head", "base", "-29 -2 C-27 -34 24 -37 28 -3 Q36 26 0 26 Q-36 26 -29 -2"
        )
        d.draw(
            "patch",
            "patch",
            "-3 -26 Q4 -28 12 -25 C13 -15 -4 -14 -3 -26",
            material="mark",
        )
        d.draw(
            "patch", "patch", "28 0 Q31 6 28 12 Q21 12 23 5 Q24 1 28 0", material="mark"
        )
        _eyes(d, -1, 1, 13, 2.9)
        d.oval("snout", "blush", -2, 14, 17, 10)
        for s in _SIDES:
            d.oval("nostril", "ink", -2 + s * 7, 12.5, 1.4, 2)


def fawn(d):
    d.scene["category"] = "animal"
    d.draw("tail", "skin", "79 74 Q84 71 90 65 Q97 75 83 81")
    d.draw("body", "base", "33 62 C68 45 88 57 86 75 Q85 90 55 88 Q22 89 33 62")
    d.draw("bib", "skin", "36 60 Q43 54 50 61 Q49 72 43 84 32 84 Q28 72 36 60")
    for x, y in [(62, 61), (67, 59), (73, 60), (78, 64), (68, 64)]:
        d.oval(
            "spot",
            "blush" if x == 73 else "skin",
            x,
            y,
            1.9,
            1.3,
            purpose="ornament",
            material="mark",
        )
    d.draw("foreleg", "base", "36 70 Q19 69 17 81 Q16 88 35 86 42 74")
    d.draw("hoof", "patch", "23 74 Q27 78 27 86 Q15 88 17 81 Q19 76 23 74")
    d.draw("foreleg", "gold", "51 70 Q43 72 36 75 C23 75 22 88 32 89 Q43 90 61 85")
    d.draw("hoof", "patch", "32 76 Q37 80 37 89 C23 91 23 79 32 76")
    d.draw(
        "haunch",
        "gold",
        "61 65 Q52 71 56 79 C47 83 50 91 62 90 C84 89 88 83 86 73 Q83 67 78 67",
    )
    d.line("knee", "61 65 Q52 71 56 79", 1.4)
    d.draw("hoof", "patch", "57 79 Q62 82 62 90 C48 91 48 82 57 79")
    with d.group(39, 48, 7, scale=0.97, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                d.draw(
                    "antler",
                    "patch",
                    "9 -18 13 -29 C7 -35 11 -41 15 -34 Q17 -43 20 -38 20 -34 C29 -42 28 -31 18 -28 15 -19",
                )
                d.draw("ear", "base", "14 -17 Q19 -26 37 -24 Q37 -6 20 -7")
                d.draw(
                    "lining",
                    "blush",
                    "20 -15 Q26 -21 33 -20 Q31 -12 20 -11",
                    material="mark",
                )
        d.draw("head", "base", "-22 1 C-25 -32 23 -32 24 -1 Q25 20 0 21 Q-29 21 -22 1")
        d.draw(
            "cheeks",
            "skin",
            "-22 3 Q-19 -8 -13 0 Q-8 9 -1 1 C9 -11 19 -5 18 5 Q27 13 11 18 Q-4 25 -20 16 Q-26 12 -22 3",
        )
        for x, y in [(-8, -15), (-4, -18), (-3, -13), (1, -16)]:
            d.oval("spot", "blush", x, y, 1, 1.4, purpose="ornament")
        _eyes(d, -5, 5, 10, 2.8)
        muzzle(d, -9, 9)


def lion(d):
    d.scene["category"] = "animal"
    d.line("tail", "72 82 Q89 85 89 69", 4, "secondary", purpose="structure")
    d.draw("tuft", "gold", "89 71 C80 70 82 63 89 58 Q98 70 89 71")
    d.oval("body", "secondary", 45, 73, 26, 15)
    d.oval("belly", "skin", 45, 77, 13, 9)
    for s in _SIDES:
        with d.group(45, 0, flip=s, key=f"feet{s}"):
            with d.group(23, 80, 22):
                d.oval("paw", "gold", 0, 0, 8, 11)
                d.oval("pad", "blush", 0, 2, 4, 5, purpose="accent")
            d.draw("leg", "gold", "2 74 Q7 69 18 73 Q18 92 7 91 Q0 92 2 74")
            for x in [6, 10]:
                d.line("toe", [(x, 88), (x, 91)], 1)
    with d.group(45, 43, key="mane"):
        d.draw(
            "ruff",
            "base",
            "0 -32 Q13 -40 22 -27 Q36 -26 34 -12 Q45 0 34 12 Q36 26 22 27 Q13 40 0 32 Q-13 40 -22 27 Q-36 26 -34 12 Q-45 0 -34 -12 Q-36 -26 -22 -27 Q-13 -40 0 -32",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"strand{s}"):
                d.draw(
                    "curl",
                    "blush",
                    "2 -22 Q3 -29 12 -29 Q6 -27 2 -22",
                    purpose="ornament",
                    material="mark",
                )
        _ears(d, 0, -14, 23, 9, "gold", "blush")
        d.draw("head", "gold", "-26 3 C-24 -26 24 -26 26 3 C31 28 -31 28 -26 3")
        d.oval("muzzle", "skin", 0, 11, 11, 8)
        _eyes(d, 0, 3, 12.5, 3)
        d.draw("tongue", "blush", "-2 10 Q0 15 2 10 0 8")
        muzzle(d, 0, 6.5)


def elephant(d):
    d.scene["category"] = "aquatic"
    d.draw("tail", "water", "71 76 Q83 71 82 80 Q78 86 71 85")
    d.draw("body", "water", "38 49 Q78 47 77 78 C74 93 28 91 29 76 Q27 61 38 49")
    for s in _SIDES:
        with d.group(49, 80, flip=s, key=f"foot{s}"):
            d.draw("leg", "water", "2 -7 Q0 -4 0 6 Q2 11 12 8 15 -2")
            for x in [4, 8]:
                d.line("toe", [(x, 6), (x, 8)], 1)
            with d.group(19, 0, 24):
                d.draw("foot", "water", "-8 0 C-7 -12 9 -11 9 0 C9 15 -9 15 -8 0")
                d.oval("pad", "blush", 0, 2, 4.5, 5, purpose="accent")
                for x in [-4, 0, 4]:
                    d.oval(
                        "toe",
                        "blush",
                        x,
                        -5 + abs(x) * 0.37,
                        1.4,
                        1.7,
                        purpose="ornament",
                    )
    with d.group(53, 39, 18, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw(
                    "ear",
                    "water",
                    "16 -15 C32 -36 49 -9 37 9 Q33 22 21 17 Q13 16 16 -15",
                )
                d.draw(
                    "lining",
                    "blush",
                    "17 -10 C33 -30 42 -8 32 7 Q22 23 17 6",
                    material="mark",
                )
        d.draw(
            "head", "water", "-25 -2 C-25 -32 20 -33 24 -7 Q32 22 2 24 Q-28 26 -25 -2"
        )
        _eyes(d, -5, 1, 11, 3, cheek=False)
        d.oval("cheek", "blush", 10, 6, 4, 2.4, material="mark")
        d.line("smile", "-15 21 Q-7 21 -1 11", 1.7)
        d.draw(
            "trunk",
            "water",
            "-8 8 C-16 1 -21 23 -33 6 Q-36 2 -38 6 Q-42 5 -41 10 C-34 30 -12 27 -3 12 Q-5 8 -8 8",
        )
        for x in [-27, -23]:
            d.line("fold", [(x, 14), (x - 1, 17)], 1, purpose="ornament")
    d.draw(
        "splash",
        "water",
        "15 35 C13 32 7 35 7 29 Q9 26 12 29 C2 14 12 13 15 24 Q16 29 15 35",
    )
    d.oval("drop", "water", 8.5, 38, 1.4, 1.6)


def hamster(d):
    d.scene["category"] = "animal"
    _ears(d, 50, 19, 24, 10)
    d.draw(
        "body",
        "base",
        "20 54 C8 46 20 17 36 15 Q50 10 64 15 C80 17 92 46 80 54 C100 105 0 105 20 54",
    )
    d.draw(
        "bib",
        "skin",
        "13 69 Q15 56 21 55 C9 45 22 31 30 30 Q39 29 42 15 50 22 58 15 Q61 29 70 30 C78 31 91 45 79 55 Q85 56 87 69 C85 96 15 96 13 69",
    )
    _eyes(d, 50, 38, 13, 3.2)
    d.draw("tongue", "blush", "48 46 Q50 51 52 46 50 44")
    muzzle(d, 50, 42)
    with d.group(50, 63, key="snack"):
        d.draw("seed", "gold", "0 -13 C-4 -13 -20 10 0 11 C20 10 4 -13 0 -13")
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                d.line("stripe", "1 -10 Q6 2 3 9", 1.1, "cream", purpose="ornament")
                d.draw(
                    "paw", "skin", "18 -6 Q14 -7 7 -2 Q4 -1 6 2 Q5 5 10 5 Q18 5 20 0"
                )
                with d.group(26, 19, 44):
                    d.draw(
                        "foot",
                        "blush",
                        "-5 0 Q-6 -7 -3 -6 Q-1 -10 1 -7 Q4 -8 4 -5 C11 7 -5 13 -5 0",
                    )


def corgi(d):
    d.scene["category"] = "animal"
    d.draw("tail", "base", "58 79 Q75 77 75 66 C75 56 91 56 88 72 Q85 91 58 87")
    d.draw("tip", "skin", "75 69 C73 53 91 55 88 72 Q82 68 82 75 78 70 76 73")
    d.draw("body", "base", "20 78 Q20 49 45 51 Q72 48 71 79 C71 93 19 93 20 78")
    d.oval("bib", "skin", 45, 73, 13, 15)
    for s in _SIDES:
        with d.group(45, 0, flip=s, key=f"side{s}"):
            d.draw("foot", "base", "15 80 C24 74 31 82 27 89 Q24 92 16 89")
            d.draw("leg", "skin", "4 74 4 88 Q6 93 15 91 Q19 90 19 73")
            for x in (9, 13):
                d.line("toe", [(x, 88), (x, 91)], 1)
            d.draw("ear", "base", "6 27 C26 -15 43 17 25 43")
            d.draw("lining", "blush", "14 26 Q27 1 27 24 Q27 31 23 35", material="mark")
    d.draw("bandana", "water", "19 56 70 55 67 67 Q60 73 44 78 Q23 71 19 56")
    for x, y in [(32, 67), (42, 71), (52, 70), (59, 66)]:
        d.oval("dot", "skin", x, y + 0.5, 1.45, purpose="ornament")
    d.draw("head", "base", "15 47 C14 9 76 9 75 47 Q81 67 45 66 Q9 67 15 47")
    d.draw(
        "blaze",
        "skin",
        "15 49 Q19 46 33 49 Q42 49 41 34 Q45 15 49 34 Q48 49 57 49 Q71 46 75 49 Q80 66 45 66 Q10 66 15 49",
        material="mark",
    )
    for x in (33, 57):
        d.oval("brow", "blush", x, 37, 2.1, 1.5, purpose="ornament")
        eye(d, x, 45, 3.1)
    d.oval("tongue", "blush", 45, 55, 3, 3.5, purpose="accent")
    muzzle(d, 45, 49)


def sloth(d):
    d.scene["category"] = "animal"
    d.draw("back", "base", "30 60 Q44 46 72 42 C90 46 95 84 68 86 Q38 91 30 60")
    d.draw("belly", "skin", "35 58 C39 82 63 85 72 70 Q77 56 55 52", material="mark")
    d.draw("haunch", "base", "65 78 Q62 64 72 64 Q80 64 80 78 Q75 84 65 78")
    d.draw(
        "branch",
        "patch",
        "7 55 Q35 62 72 44 78 38 80 40 77 44 Q92 40 93 46 Q93 48 83 48 Q80 48 78 52 74 49 Q34 73 12 65 Q7 61 7 55",
    )
    _leaf(d, 79, 40, -38, 0.7)
    _leaf(d, 80, 40, 12, 0.68)
    _leaf(d, 24, 66, 154, 0.75)
    d.draw("paw", "base", "70 54 Q72 46 66 46 Q63 41 69 40 Q77 39 78 53 78 57")
    d.line("claw", "67 43 68 46", 1.1, purpose="ornament")
    d.draw("arm", "base", "38 68 Q43 64 49 55 C57 46 63 57 56 68 Q51 76 38 68")
    d.line("claw", "53 55 54 58", 1.1, purpose="ornament")
    with d.group(45, 36, -21, key="head"):
        d.oval("head", "base", 0, 0, 24, 20)
        d.draw(
            "tuft",
            "blush",
            "-5 -16 Q0 -18 5 -16 Q1 -16 0 -13 Q-1 -16 -5 -16",
            purpose="ornament",
            material="mark",
        )
        d.draw(
            "mask",
            "skin",
            "-21 2 C-20 -12 -7 -13 0 -8 C10 -16 22 -7 21 3 Q19 19 0 18 Q-20 18 -21 2",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"mask{s}"):
                d.draw(
                    "blaze",
                    "secondary",
                    "5 3 C6 -5 17 -5 20 5 Q21 10 17 11 Q5 10 5 3",
                    material="mark",
                )
                eye(d, 10, 3, 2.9)
                d.oval("cheek", "blush", 14, 9, 3, 1.9, material="mark")
        d.oval("nose", "ink", 0, 4, 3, 2.2)
        d.draw("tongue", "blush", "-3 8 Q0 15 3 8", purpose="accent")
        d.line("smile", "-5 7 Q0 12 5 7", 1.5)
    d.draw("paw", "base", "31 57 Q33 54 39 56 Q41 60 35 59 Q30 60 31 57")


def polar_bear(d):
    d.scene["category"] = "aquatic"
    d.draw("body", "cream", "20 65 Q24 34 64 42 Q80 60 76 84 Q72 93 46 90 Q14 94 20 65")
    for s in _SIDES:
        with d.group(49 + s * 22, 83, s * 32, key=f"foot{s}"):
            d.oval("foot", "base", 0, 0, 8.5, 10)
            d.oval("pad", "skin", 0, 1, 5, 6, purpose="accent")
    d.draw("arm", "base", "21 60 C13 80 28 83 40 75 Q46 68 36 67 Q33 60 21 60")
    d.line("elbow", "27 71 Q30 68 36 67", 1.1)
    d.draw(
        "arm", "cream", "62 67 C70 55 74 57 76 46 C76 34 90 35 91 46 C92 59 68 82 62 67"
    )
    with d.group(83, 46, 12, key="wave"):
        d.oval("pad", "blush", 0, 2, 3.4, 3, purpose="accent")
        for x in [-3, 0, 3]:
            d.oval("toe", "blush", x, -3 + abs(x) * 0.5, 1.1, 1.4, purpose="ornament")
    d.draw("wrap", "water", "35 58 47 58 51 79 Q47 82 40 80")
    d.line("stripe", "40 76 50 75", 1.3, "cream", purpose="ornament")
    d.draw(
        "scarf", "water", "17 52 Q44 41 73 52 Q78 58 74 64 Q44 76 17 64 Q13 58 17 52"
    )
    for x, y in [(22, 57), (31, 60), (44, 61), (57, 60), (68, 58)]:
        d.line("knit", [(x, y), (x + 2, y + 7)], 1.25, "cream", purpose="ornament")
    _ears(d, 45, 19, 23, 10, "cream", "blush")
    d.draw("head", "cream", "14 41 C14 0 76 0 76 41 Q80 61 45 61 Q10 61 14 41")
    _eyes(d, 45, 40, 14, 3.1)
    muzzle(d, 45, 44)


def otter(d):
    d.scene["category"] = "animal"
    d.draw(
        "water",
        "water",
        "9 73 Q5 59 24 54 Q49 29 80 45 C96 46 96 58 85 66 Q74 93 46 92 Q21 96 10 89 Q4 82 9 73",
    )
    d.line("ripple", "13 71 Q8 60 21 58", 1.8, "cream", purpose="ornament")
    d.line("ripple", "77 73 Q67 90 50 89", 1.8, "cream", purpose="ornament")
    d.draw("tail", "base", "48 75 C9 65 4 94 35 85 Q43 83 48 75")
    d.draw(
        "body",
        "base",
        "19 66 C23 41 60 34 75 47 Q86 56 64 76 Q46 92 27 80 Q18 75 19 66",
    )
    d.oval("bib", "skin", 47, 56, 19, 15)
    with d.group(57, 33, 16, key="head"):
        _ears(d, 0, -8, 23, 6, "base", "patch")
        d.draw("head", "base", "-26 1 C-24 -32 24 -32 26 1 Q28 18 0 19 Q-29 18 -26 1")
        d.draw(
            "mask",
            "skin",
            "-24 10 Q-18 8 -11 10 Q-1 10 11 11 Q19 9 24 10 Q22 19 0 19 Q-23 18 -24 10",
            material="mark",
        )
        _eyes(d, -1, -1, 11, 3.1)
        muzzle(d, -2, 3)
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                d.line("whisker", "18 9 Q23 6 28 6", 1.2)
                d.line("whisker", "16 12 Q21 11 25 14", 1.2)
    with d.group(44, 55, 18, key="shell"):
        d.draw(
            "shell",
            "blush",
            "-5 10 Q-5 6 -11 0 Q-15 -5 -10 -7 Q-8 -12 -4 -10 Q0 -14 4 -10 Q9 -12 10 -7 Q15 -5 11 0 Q5 6 5 10 Q0 13 -5 10",
        )
        for x in [-8, 0, 8]:
            d.line("ridge", [(x, -7), (x * 0.33, 7)], 1, "cream", purpose="ornament")
        for s in _SIDES:
            with d.group(flip=s, key=f"grip{s}"):
                d.draw(
                    "arm",
                    "base",
                    "15 -6 C24 -13 26 -1 21 4 Q18 9 10 5 Q7 5 9 2 Q6 1 9 -1 Q7 -5 15 -6",
                )
                d.line("toe", "9 0 12 1", 1)
    for i, (x, y, angle) in enumerate([(23, 65, -24), (49, 74, 41)]):
        with d.group(x, y, angle, key=f"foot{i}"):
            d.draw(
                "foot",
                "base",
                "-7 1 Q-8 -9 -4 -7 Q-2 -11 0 -8 Q4 -11 4 -6 Q7 -9 7 0 C8 12 -7 12 -7 1",
            )
            for t in [-3, 1, 4]:
                d.line("toe", [(t, -6), (t, -4)], 1)


def zebra(d):
    d.scene["category"] = "animal"
    d.line("tail", "69 71 Q77 65 83 64", 2.3)
    d.draw("tuft", "patch", "81 66 Q78 62 84 59 Q88 58 88 56 C95 62 88 73 81 66")
    with d.group(32, 78, key="hind32"):
        d.draw("leg", "base", "-7 -5 5 -4 5 7 Q4 11 -4 10 Q-7 10 -7 7")
        d.draw("hoof", "patch", "-7 6 Q-2 4 5 6 Q6 11 -3 10 Q-8 11 -7 6")
    d.draw(
        "mane",
        "patch",
        "27 21 Q23 12 30 12 Q32 5 39 10 Q45 7 48 14 Q57 16 57 24 Q64 27 61 32 "
        "Q66 36 62 40 Q66 44 62 48 Q65 53 59 57 Q60 63 53 63 40 49",
    )
    d.draw(
        "body",
        "base",
        "24 46 Q54 46 55 56 C84 58 83 83 69 89 Q64 94 56 89 53 85 48 85 "
        "Q46 94 37 91 Q34 91 33 86 Q29 84 28 81 Q27 92 20 90 Q16 90 17 80 Q17 59 24 46",
    )
    for stripe in (
        "53 56 59 57 Q58 63 50 67 Q54 62 53 56",
        "65 59 70 62 Q67 68 57 71 Q63 66 65 59",
        "75 67 77 72 67 75",
        "77 77 76 81 69 78",
        "18 70 Q22 70 24 73 18 73",
        "18 76 25 79 18 79",
        "44 77 44 80 Q39 80 36 77",
        "44 82 43 85 36 82",
    ):
        d.draw("stripe", "patch", stripe, material="mark")
    d.line("foreleg", "33 77 33 86", 1.2)
    d.line("haunch", "57 77 Q53 80 54 86", 1.25)
    for hoof in (
        "17 85 Q22 83 27 86 Q27 91 20 90 Q16 90 17 85",
        "33 87 Q39 85 45 88 Q45 92 38 92 Q32 92 33 87",
        "54 86 Q59 84 63 91 Q54 93 54 86",
    ):
        d.draw("hoof", "patch", hoof)
    d.draw("ear", "base", "17 26 Q13 14 18 8 Q24 9 29 20")
    d.draw("lining", "blush", "19 23 Q16 15 19 13 Q23 15 24 20", material="mark")
    d.draw(
        "head",
        "base",
        "10 42 C10 25 18 13 34 17 Q54 17 55 42 Q61 56 46 59 Q26 63 15 54",
    )
    for stripe in (
        "28 17 Q32 16 34 17 27 26",
        "37 17 43 19 Q36 22 34 27",
        "55 39 55 43 45 41",
        "55 46 56 50 45 45",
        "54 54 50 57 43 49",
    ):
        d.draw("stripe", "patch", stripe, material="mark")
    d.draw("ear", "base", "43 20 Q50 8 55 13 Q60 18 54 28")
    d.draw("lining", "blush", "47 21 Q51 14 53 17 Q55 20 52 25", material="mark")
    eye(d, 16, 37, 2.15)
    eye(d, 36, 41, 2.65)
    d.oval("cheek", "blush", 39, 46, 3.3, 1.9, material="mark")
    with d.group(22, 50, 14, key="snout"):
        d.oval("snout", "patch", 0, 0, 13.5, 9.6)
        for x in (-8, 2):
            d.oval("nostril", "ink", x, -3, 1.3, 1.7)
        d.line("smile", "-6 5 Q0 8 5 4", 1.2)


def giraffe(d):
    d.scene["category"] = "animal"
    d.line("tail", "33 79 Q22 86 22 74", 2.1)
    d.draw("tuft", "patch", "22 78 Q16 76 23 68 Q28 76 22 78")
    d.oval("back foot", "gold", 67, 85, 5, 4)
    d.draw("hoof", "patch", "64 86 72 85 Q71 91 64 89")
    for y in (57, 61, 65):
        d.oval("mane", "patch", 44, y, 3.1)
    d.draw(
        "body",
        "gold",
        "46 51 67 50 Q72 72 70 85 Q69 92 61 90 Q59 89 59 87 57 87 Q57 93 48 91 "
        "Q44 91 44 88 Q27 95 28 81 Q29 69 44 67 Q47 61 46 51",
    )
    for x, y, r in ((49, 59, 3), (43, 71, 3.5), (35, 75, 2.7), (49, 75, 2.5)):
        d.oval("spot", "patch", x, y, r, material="mark")
    d.line("haunch", "33 78 Q43 78 43 88", 1.3)
    d.line("leg", "47 83 47 88", 1.15)
    d.line("leg", "58 82 59 88", 1.15)
    for hoof in (
        "39 90 Q40 86 45 87 46 90",
        "47 88 58 88 Q57 93 49 91",
        "60 87 69 86 Q69 92 61 90",
    ):
        d.draw("hoof", "patch", hoof)
    for x, y, a in ((45, 13, -12), (61, 11, 7)):
        with d.group(x, y, a, key=f"horn{x}"):
            d.box("horn", "patch", -1.7, 1, 3.4, 11, 1.4)
            d.oval("knob", "patch", 0, 0, 4)
    for x, y, s in ((42, 29, -1), (66, 26, 1)):
        with d.group(x, y, flip=s, key=f"ear{x}"):
            d.draw("ear", "gold", "-3 -3 Q4 -11 11 -5 Q14 0 6 4 Q1 6 -3 3")
            d.draw("lining", "blush", "1 0 Q6 -6 9 -3 Q9 1 4 2", material="mark")
    d.draw("head", "gold", "36 43 C34 11 69 8 76 39 Q87 61 64 62 Q34 65 36 43")
    for spot in (
        "36 38 Q44 39 37 45",
        "38 48 Q48 42 42 55",
        "48 20 Q55 17 53 24 Q50 24 48 20",
        "55 18 Q59 18 60 20 Q62 30 55 18",
        "63 20 Q68 22 69 26 Q64 26 63 20",
    ):
        d.draw("spot", "patch", spot, material="mark")
    eye(d, 50, 39, 2.2)
    eye(d, 70, 36, 2.15)
    d.oval("cheek", "blush", 46, 44, 2.7, 1.7, material="mark")
    with d.group(62, 52, -6, key="muzzle"):
        d.oval("snout", "cream", 0, 0, 18.5, 9.8)
        for x in (-6, 8):
            d.oval("nostril", "ink", x, -3, 1.2, 1.55)
        d.line("smile", "-3 4 Q0 6 4 4", 1.1)


def squirrel(d):
    d.scene["category"] = "animal"
    d.draw(
        "tail",
        "base",
        "39 83 C73 84 40 32 73 31 C94 30 98 61 81 60 C73 60 72 49 78 47 "
        "C66 50 81 65 70 78 Q59 90 39 83",
    )
    d.line("curl", "70 41 C57 49 77 67 59 78", 1.05, purpose="ornament")
    d.draw("body", "base", "21 51 Q46 38 56 65 Q68 94 29 89 Q14 86 21 51")
    d.draw("belly", "cream", "23 58 Q44 55 44 83 Q26 93 20 75")
    d.draw("foot", "base", "24 87 Q16 91 12 82 C9 71 21 74 24 87")
    d.oval("pad", "blush", 17, 82, 2.2, 3.1, material="mark")
    d.draw(
        "haunch", "base", "56 63 Q66 75 54 86 Q47 92 33 89 Q28 85 35 83 Q28 65 48 71"
    )
    d.line("toe", "34 85 Q36 85 36 89", 1, purpose="ornament")
    for x, y, a in ((24, 21, -12), (41, 21, 13)):
        with d.group(x, y, a, key=f"ear{x}"):
            d.draw("ear", "base", "-6 4 Q-7 -9 0 -13 Q8 -10 6 4")
            d.draw("lining", "blush", "-3 0 Q-4 -6 0 -8 Q4 -5 3 0", material="mark")
    d.draw(
        "head",
        "base",
        "11 43 C13 7 57 7 58 44 Q62 45 58 47 Q61 48 56 52 Q48 59 28 58 Q8 56 10 49 Q6 46 11 43",
    )
    d.draw(
        "cheeks",
        "skin",
        "10 49 Q20 45 30 50 Q47 44 56 51 Q50 58 33 58 Q11 58 10 49",
        material="mark",
    )
    eye(d, 18, 40, 2.4)
    d.line("eye", "36 41 Q38 38 41 41", 1.9, purpose="symbol")
    d.oval("cheek", "blush", 46, 44.5, 3.4, 1.75, material="mark")
    muzzle(d, 26, 43)
    with d.group(25, 67, -8, scale=0.81, key="snack"):
        _nut(d, 0, 0)
    d.draw("paw", "base", "19 61 Q13 59 14 65 Q14 70 19 69 Q22 66 19 61")
    d.draw("arm", "base", "43 56 Q43 61 36 62 C26 64 33 76 47 68 Q49 60 43 56")
    d.line("digit", "32 66 35 66", 1, purpose="ornament")


def mouse(d):
    d.scene["category"] = "animal"
    d.line(
        "tail",
        "61 82 C94 91 69 56 83 60 Q87 61 86 64",
        3.3,
        "blush",
        purpose="structure",
    )
    d.draw("body", "base", "28 60 Q21 70 24 83 Q25 91 45 89 Q78 92 68 66 Q66 61 61 58")
    d.oval("belly", "cream", 45, 75, 13, 12)
    for x, y, a in ((29, 84, -35), (55, 84, 35)):
        with d.group(x, y, a, key=f"foot{x}"):
            d.oval("foot", "base", 0, 0, 6, 8)
            d.oval("pad", "blush", 0, 2, 3.8, 4.5, material="mark")
            for t in (-2, 1.5):
                d.oval("toe", "blush", t, -4, 1.1, 1.35)
    for x, y in ((24, 24), (71, 28)):
        d.oval("ear", "base", x, y, 15.5)
        d.oval("lining", "blush", x, y, 10.8, 11.8, material="mark")
    with d.group(44, 48, 5, key="face"):
        d.draw("head", "base", "-26 2 C-25 -31 25 -32 26 2 Q30 18 0 19 Q-30 18 -26 2")
        _face(d, -2, 0, 11.4, 2.6)
        for side in _SIDES:
            for y in (3, 7):
                d.line("whisker", [(23 * side, y), (29 * side, 1.5 * y - 3)], 0.9)
    d.draw("cheese", "gold", "31 71 45 59 55 68 55 80 32 80")
    d.line("rind", "31 71 55 68", 1.15)
    for x, y, r in ((39, 76, 2.1), (45, 65, 1.5), (49, 73, 2.3)):
        d.oval("hole", "secondary", x, y, r, material="mark")
    d.draw("paw", "base", "26 66 Q29 62 35 67 Q40 76 26 73")
    d.draw("paw", "base", "64 68 C62 60 47 67 51 73 Q53 76 62 73")


def raccoon(d):
    d.scene["category"] = "aquatic"
    d.draw("tail", "base", "56 72 C75 74 74 57 92 59 Q93 89 55 84")
    for band in (
        "83 60 Q87 58 92 59 Q92 67 90 70 Q88 64 83 60",
        "73 67 78 63 Q86 69 86 76 81 80 Q79 72 73 67",
        "62 72 66 71 Q73 76 74 83 68 84 Q67 78 62 72",
    ):
        d.draw("ring", "patch", band, material="mark")
    d.oval("foot", "patch", 21, 81, 6.5, 8)
    d.oval("pad", "blush", 20, 82, 3, 4, material="mark")
    d.draw("body", "base", "26 55 Q12 88 31 89 Q41 92 55 89 Q78 92 61 58")
    d.draw("bib", "skin", "29 57 Q30 69 36 72 36 76 44 74 Q50 70 52 58")
    d.draw("paw", "patch", "25 85 Q31 84 33 90 Q25 91 25 85")
    d.draw("paw", "patch", "34 90 Q36 84 42 86 Q43 92 34 90")
    d.line("foreleg", "31 74 34 89 40 77", 1.1)
    d.draw("haunch", "base", "60 74 Q51 72 50 84 Q44 85 46 90 Q67 93 66 79")
    d.draw("paw", "patch", "46 90 Q45 84 50 84 Q55 85 55 90")
    with d.group(41, 43, 4, key="face"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "base", "8 -18 Q15 -36 30 -32 Q34 -29 29 -9")
                d.draw(
                    "lining", "patch", "15 -17 Q27 -35 27 -21 25 -12", material="mark"
                )
        d.draw(
            "head",
            "base",
            "-31 1 C-27 -39 27 -39 31 1 Q36 4 32 5 Q35 8 30 10 Q24 21 0 22 Q-25 21 -30 10 Q-36 8 -32 5 Q-36 4 -31 1",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"mask{s}"):
                d.draw(
                    "brow", "skin", "3 4 C4 -16 18 -19 32 3 Q14 -5 3 4", material="mark"
                )
                d.draw(
                    "mask",
                    "patch",
                    "3 8 C3 -12 20 -12 31 6 Q19 21 3 8",
                    material="mark",
                )
                d.oval("eye ring", "glint", 12, 3, 3.6)
                eye(d, 12, 3, 2.45)
                d.oval("cheek", "blush", 17, 8, 2.7, 1.5, material="mark")
        d.draw("muzzle", "skin", "-11 13 Q0 -4 11 13 Q0 20 -11 13", material="mark")
        muzzle(d, 0, 7)


def turtle(d):
    d.scene["category"] = "animal"
    for x, y in ((24, 80), (58, 78), (78, 75)):
        with d.group(x, y, key=f"foot{x}"):
            d.draw("flipper", "base", "-4 -10 5 -10 Q15 8 5 6 Q2 8 -1 6 Q-12 8 -4 -10")
            for t in (-1, 3):
                d.line("toe", [(t, 4), (t, 6)], 1)
    d.draw("belly", "secondary", "18 59 Q32 99 84 71 78 56")
    d.draw("shell", "leaf", "30 56 Q34 32 58 33 Q84 33 87 66 Q64 83 30 56")
    d.draw("plate", "leaf", "44 48 52 38 64 49 62 64 50 66")
    for line in (
        "52 38 53 34",
        "64 49 77 48 81 41",
        "77 48 82 61 87 61",
        "62 64 67 72",
        "50 66 47 69",
    ):
        d.line("ridge", line, 1.3, purpose="ornament")
    d.draw("rim", "leaf", "31 56 Q57 79 87 61 Q96 58 91 66 Q66 85 31 63")
    d.draw(
        "flipper", "base", "38 63 Q48 60 51 71 Q56 93 48 91 Q45 93 42 91 Q34 93 38 77"
    )
    for x in (42, 47):
        d.line("toe", [(x, 88), (x, 91)], 1)
    d.draw("head", "base", "8 49 C9 19 50 18 51 49 Q53 67 29 67 Q6 67 8 49")
    with d.group(26, 48, 6, key="face"):
        _eyes(d, 0, 0, 9, 2.65)
        d.line("smile", "-4 5 Q-2 8 0 5 Q2 8 4 5", 1.45)
    with d.group(65, 26, 8, key="passenger"):
        d.draw(
            "chick",
            "gold",
            "-13 -1 Q-13 -12 -3 -13 Q-7 -19 0 -15 Q5 -20 4 -13 Q15 -10 12 1 Q20 -2 15 5 Q14 14 2 14 Q-11 14 -11 4 Q-15 2 -13 -1",
        )
        _eyes(d, -3, -3, 5.8, 1.9, False)
        d.oval("beak", "accent", -4, 0.5, 2.35, 1.55)
        d.oval("cheek", "blush", 7, 1, 1.8, 1.3, material="mark")
        d.line("wing", "5 6 Q8 10 11 6", 1.2)
        for x in (-5, 5):
            d.oval("foot", "accent", x, 14, 2.5, 1.65)


def whale(d):
    d.scene["category"] = "aquatic"
    d.draw("flipper", "water", "16 68 Q5 85 29 81 35 75")
    d.draw(
        "spout",
        "water",
        "37 31 C37 10 26 26 26 17 C26 11 36 11 37 22 C39 8 51 12 48 18 C46 26 39 11 38 31",
    )
    d.draw(
        "body",
        "water",
        "8 60 C7 24 52 18 66 48 Q72 64 79 57 Q68 51 71 45 Q77 45 80 50 Q84 45 92 48 Q91 58 82 59 Q76 85 44 84 Q9 84 8 60",
    )
    d.draw("belly", "cream", "9 68 Q31 59 64 81 Q25 92 9 68", material="mark")
    for x, y in ((20, 68), (29, 69), (39, 72)):
        with d.group(x, y):
            d.line("pleat", "0 0 Q3 6 10 10", 0.9, purpose="ornament")
    d.draw("flipper", "water", "53 73 Q57 84 69 82 Q76 79 64 70")
    eye(d, 14, 58, 1.95)
    eye(d, 43, 60, 2.8)
    for x, y in ((12, 63), (48, 65)):
        d.oval("cheek", "blush", x, y, 2.8, 1.6, material="mark")
    d.line("smile", "17 62 Q20 61 28 63 Q33 64 35 62", 1.4)


def duck(d):
    d.scene["category"] = "animal"
    for x, y in ((37, 85), (57, 88)):
        with d.group(x, y, key=f"foot{x}"):
            d.draw(
                "foot",
                "accent",
                "-3 -6 5 -6 Q10 3 3 3 Q-1 7 -2 3 Q-8 6 -7 2 Q-14 2 -3 -3",
            )
    d.draw(
        "body",
        "gold",
        "19 39 Q16 17 40 12 Q37 5 44 10 Q46 3 48 10 Q56 5 52 13 Q69 19 69 41 "
        "Q75 47 80 54 Q91 46 89 57 Q95 58 88 68 Q77 86 50 86 Q15 85 27 55 Q18 49 19 39",
        purpose="body",
    )
    eye(d, 24, 36, 2)
    eye(d, 45, 39, 3)
    d.oval("cheek", "blush", 50, 45, 4, 2.15, material="mark")
    d.draw(
        "bill",
        "accent",
        "14 43 Q21 43 26 39 Q31 36 34 41 Q47 45 35 50 Q27 55 16 49 Q10 47 14 43",
    )
    d.line("smile", "14 46 Q24 50 38 46", 1.2)
    for x in (26, 33):
        d.oval("nostril", "ink", x, 42, 0.95)
    d.line(
        "wing",
        "54 57 Q65 52 76 60 Q82 63 76 65 Q79 68 73 69 Q71 76 61 74 Q51 73 53 65",
        1.5,
    )
    d.line("feather", "61 66 Q64 70 67 67", 1.05, purpose="ornament")


def seal(d):
    d.scene["category"] = "aquatic"
    d.draw("fin", "cream", "18 67 Q6 81 29 77 34 70")
    d.draw(
        "body",
        "cream",
        "9 53 C9 12 64 9 70 50 Q75 52 77 57 Q82 51 86 60 Q97 61 90 67 Q87 70 82 69 Q72 80 46 80 Q9 79 9 53",
    )
    d.line("tail", "77 56 Q79 59 80 62", 1.2)

    d.draw("flipper", "cream", "51 74 Q56 82 65 80 Q75 79 65 71 Q58 69 51 74")
    with d.group(30, 50, 5, key="face"):
        _face(d, 0, 0, 12, 3.05)
        for y in (5, 9):
            d.line("whisker", [(-19, y - 0.5), (-24, y)], 1.1)
    d.oval("bubble", "water", 82, 26, 5.1)
    d.oval("gleam", "glint", 80, 24, 1.4)
    d.oval("bubble", "water", 73, 35, 2.5)


def axolotl(d):
    d.scene["category"] = "aquatic"
    d.draw("tail", "blush", "65 58 Q79 71 85 63 Q79 54 88 57 C98 67 84 77 71 74")
    d.draw("body", "base", "26 54 Q23 74 57 75 Q76 76 81 65 Q76 51 54 50")
    d.draw(
        "belly",
        "cream",
        "26 58 Q39 66 61 62 Q66 78 41 72 Q25 67 26 58",
        material="mark",
    )
    d.draw("foot", "blush", "26 58 Q23 79 29 76 Q31 79 33 75 Q38 79 36 72 Q30 68 32 60")
    d.draw("foot", "blush", "69 70 Q72 79 77 75 Q82 79 82 74 Q91 73 81 69")
    d.draw("paw", "blush", "48 64 Q40 80 48 77 Q50 81 53 77 Q63 78 59 63")
    d.line("digit", "52 77 53 74", 0.95, purpose="ornament")
    d.line("digit", "48 77 49 74", 0.95, purpose="ornament")
    with d.group(45, 42, 4, key="face"):
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                for i, a in enumerate((-41, 0, 38)):
                    with d.group(22, 1, a, scale=(1, 1.07, 0.87)[i], key=f"gill{i}"):
                        d.draw("frond", "blush", "-2 -2 C13 -14 25 1 10 4 Q4 5 -2 2")
                        d.line(
                            "rib", "0 0 Q6 -2 11 -1", 1, "accent", purpose="ornament"
                        )
        d.draw("head", "base", "-26 4 C-27 -32 26 -32 26 4 Q27 20 0 20 Q-27 20 -26 4")
        _eyes(d, -2, 3, 12.5, 2.85)
        d.line("smile", "-7 7 Q-5 10 -2 7 Q1 10 3 7", 1.55)


def dinosaur(d):
    d.scene["category"] = "aquatic"
    for i, (x, y, a, r) in enumerate(
        (
            (38, 22, -10, 1),
            (49, 24, 16, 1),
            (57, 31, 37, 0.9),
            (62, 41, 64, 0.88),
            (64, 52, 80, 0.81),
            (68, 61, 51, 0.72),
            (76, 67, 19, 0.67),
            (84, 68, 0, 0.52),
        )
    ):
        with d.group(x, y, a, scale=r, key=f"plate{i}"):
            d.draw("spine", "leaf", "-7 0 C-7 -13 7 -13 7 0")
    d.draw("far leg", "base", "32 61 Q22 69 26 77 C18 87 37 84 41 82 42 65")
    d.draw(
        "body",
        "base",
        "9 42 C8 27 22 15 39 17 C57 18 62 30 63 47 C65 66 77 71 88 65 C94 62 93 69 88 75 Q80 85 62 84 Q57 90 45 86 C24 86 29 72 31 59 Q9 59 9 42",
    )
    d.draw(
        "belly",
        "skin",
        "31 59 Q38 61 42 60 Q34 73 47 85 C28 86 28 73 31 59",
        material="mark",
    )
    d.line("arm", "46 61 C45 66 39 66 40 70 Q40 73 44 72 Q51 71 54 65", 1.35)
    d.line("haunch", "61 69 Q53 71 53 78 C42 78 43 87 50 87 Q62 89 65 82", 1.35)
    for x, y in [(48, 83), (52, 84), (26, 80)]:
        d.line("toe", [(x, y), (x - 0.6, y + 2.5)], 0.85, purpose="ornament")
    eye(d, 42, 40, 3.25)
    d.oval("cheek", "blush", 46, 46, 3.8, 2.1, material="mark")
    for x in (15, 26):
        d.oval("nostril", "ink", x, 38 + x * 0.08, 0.95, 1.2)
    d.line("smile", "17 52 Q28 57 36 49", 1.35)
    d.line("dimple", "35 48 Q37 48 37 50", 1.1)


def sheep(d):
    d.scene["category"] = "animal"
    d.draw("tail", "cream", "68 70 Q77 59 81 68 Q91 70 84 78 Q85 85 71 84")
    d.draw(
        "fleece",
        "cream",
        "27 47 C19 52 19 62 22 64 Q16 75 24 78 Q23 87 33 86 Q40 91 48 86 Q57 92 64 86 Q76 90 79 81 Q86 76 80 66 Q82 50 66 46",
    )
    for x, y in ((30, 83), (61, 84)):
        with d.group(x, y, key=f"hoof{x}"):
            d.draw("hoof", "secondary", "-7 3 Q-8 -7 -1 -7 Q6 -6 7 2 C9 9 -7 9 -7 3")
            d.line("cleft", "0 1 -1 6", 1.1)
    d.draw("leg", "cream", "38 65 Q33 72 37 77 Q36 85 42 85 Q50 88 51 81 Q57 77 53 68")
    d.draw("hoof", "secondary", "37 82 Q42 84 48 82 Q49 91 42 90 Q36 90 37 82")
    d.line("haunch", "57 76 Q66 69 72 76", 1.25)
    for side in _SIDES:
        with d.group(48, 0, flip=side, key=f"ear{side}"):
            d.draw("ear", "skin", "22 22 C31 25 46 36 39 41 Q32 48 21 39")
            d.draw(
                "lining", "blush", "25 31 Q31 33 36 38 Q29 41 25 36", material="mark"
            )
    d.draw("collar", "accent", "28 49 Q43 57 64 49 64 56 Q40 63 29 55")
    d.oval("bell", "gold", 43, 61, 5.5, 5.2)
    d.line("slot", "42 62 42 66", 1.1)
    d.draw("head", "skin", "21 35 C20 14 73 12 74 35 Q81 55 48 55 Q15 54 21 35")
    _face(d, 47, 40, 11.8, 2.85)
    d.draw(
        "fringe",
        "cream",
        "20 30 Q16 23 23 20 Q23 12 32 14 Q36 7 44 11 Q50 5 57 11 Q66 8 69 16 Q78 16 76 24 C82 34 69 36 65 29 Q61 36 53 31 Q46 38 40 31 Q32 37 29 30 Q24 35 20 30",
    )


def alpaca(d):
    d.scene["category"] = "animal"
    d.draw("tail", "cream", "72 51 Q78 42 84 47 Q94 47 91 56 Q95 64 84 65 80 70")
    for x, y in ((28, 87), (66, 87), (39, 90), (77, 89)):
        with d.group(x, y, key=f"leg{x}"):
            d.draw("leg", "skin", "-6 -19 Q-9 -9 -5 -6 Q-6 1 0 1 Q6 2 6 -8 6 -19")
            d.draw("hoof", "patch", "-5 -3 Q0 -1 5 -3 Q6 2 0 2 Q-6 2 -5 -3")
    d.draw(
        "body",
        "cream",
        "15 37 57 36 Q60 39 56 46 Q62 50 67 46 Q73 43 77 48 Q86 47 86 56 Q93 61 87 69 Q90 79 80 79 Q76 85 67 81 Q60 85 53 82 Q47 89 39 83 Q29 86 25 79 Q14 80 16 70 Q8 64 13 58 Q6 51 15 37",
    )
    d.draw("scarf", "accent", "15 44 Q34 53 54 44 56 50 Q41 59 15 51")
    d.oval("pom", "gold", 49, 54, 3.6)
    with d.group(34, 30, 3, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "skin", "10 -13 Q20 -31 23 -16 Q25 -4 18 0")
                d.draw("lining", "blush", "15 -9 Q21 -23 20 -10 18 -5", material="mark")
        d.draw(
            "wool",
            "cream",
            "-22 -4 Q-25 -12 -18 -12 Q-16 -19 -10 -17 Q-5 -25 1 -20 Q9 -25 14 -16 Q24 -16 22 -6 Q29 -1 23 6 Q27 15 18 16 Q12 22 4 18 Q0 22 -7 18 Q-17 22 -19 15 Q-28 14 -23 5 Q-28 1 -22 -4",
        )
        d.draw(
            "face",
            "skin",
            "-17 -3 Q-10 1 -6 -5 Q0 0 8 -5 Q11 -2 16 -5 Q24 15 0 15 Q-23 15 -17 -3",
            material="mark",
        )
        _face(d, 0, 4, 10.3, 2.35)
    d.line("curl", "63 53 Q66 50 69 53", 1, purpose="ornament")


def hippo(d):
    d.scene["category"] = "aquatic"
    d.draw("body", "base", "24 46 C13 60 14 85 35 86 Q50 89 69 86 Q92 86 81 55 72 45")
    d.oval("belly", "skin", 50, 72, 16, 14, material="mark")
    for s in _SIDES:
        with d.group(50, 0, flip=s, key=f"side{s}"):
            d.draw("leg", "base", "22 77 C29 61 44 69 40 82 Q37 92 22 86")
            d.oval("sole", "shade", 34, 80, 4.5, 5.6, material="mark")
            d.draw("arm", "base", "9 61 Q7 69 5 81 C2 91 18 92 21 84 Q24 78 23 69")
            for x in (10, 15):
                d.line("toe", [(x, 85), (x + 1, 88)], 0.9, purpose="ornament")
    _ears(d, 48, 21, 24, 7.5)
    d.draw(
        "head",
        "base",
        "18 48 C16 27 27 15 47 15 C70 14 79 30 79 48 Q79 70 49 70 Q15 70 18 48",
    )
    for x in (33, 62):
        eye(d, x, 38.8, 3.35)
        d.line("brow", [(x - 2, 26), (x, 25), (x + 1, 26)], 1, purpose="ornament")
    d.draw(
        "muzzle",
        "water",
        "15 57 C15 46 24 40 33 45 Q47 40 62 45 C79 40 87 56 78 65 Q71 73 48 72 Q15 73 15 57",
    )
    for s in _SIDES:
        with d.group(47.5, 0, flip=s, key=f"snout{s}"):
            d.oval("cheek", "blush", 21, 48.5, 3.65, 1.95, material="mark")
            d.oval("nostril", "ink", 16, 53, 1.3, 1.9)
            d.line("fold", "14 52 Q15 49 18 50", 0.9, purpose="ornament")
    d.line("smile", "41 63 Q47 67 53 63", 1.4)


def shiba(d):
    d.scene["category"] = "animal"
    d.draw(
        "tail",
        "base",
        "60 72 Q76 76 74 61 C71 51 77 45 83 51 Q99 63 86 79 Q78 88 63 84",
    )
    d.draw(
        "tip",
        "skin",
        "74 61 C71 51 77 45 83 51 Q92 58 90 69 Q87 65 84 67 Q81 61 78 65 74 61",
        material="mark",
    )
    d.draw("body", "base", "22 49 Q13 69 21 82 Q32 92 57 87 Q83 87 76 66 Q73 55 59 46")
    d.draw("haunch", "base", "58 70 C67 67 76 83 60 88 Q46 91 42 86")
    d.draw(
        "chest", "skin", "23 53 Q40 66 58 57 Q52 85 36 85 Q23 86 23 53", material="mark"
    )
    for x, y in ((29, 85), (48, 87)):
        with d.group(x, y, key=f"paw{x}"):
            d.draw("leg", "base", "-7 -16 Q-9 -8 -7 1 Q0 7 6 0 Q9 -8 8 -13")
            d.draw(
                "paw",
                "skin",
                "-7 -4 Q-3 -4 0 -2 Q4 -5 7 -4 C11 7 -12 7 -7 -4",
                material="mark",
            )
            for t in (-2, 2):
                d.line("toe", [(t, 1), (t, 3.5)], 0.9, purpose="ornament")
    d.draw("kerchief", "leaf", "16 49 64 47 Q68 55 60 59 Q46 65 36 74 Q17 66 16 49")
    for x, y in [(26, 60), (31, 65), (38, 68), (41, 62), (49, 60), (56, 57)]:
        with d.group(x, y, key=f"print{x}"):
            d.draw(
                "spot",
                "skin",
                "0 -1.8 1.6 0 0 1.8 -1.6 0",
                purpose="ornament",
                material="mark",
            )
    with d.group(41, 35, 3, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "base", "10 -15 Q24 -35 28 -26 Q32 -16 27 -2")
                d.draw(
                    "lining",
                    "skin",
                    "16 -15 Q22 -25 24 -23 Q26 -18 24 -9",
                    material="mark",
                )
        d.draw(
            "head",
            "base",
            "-31 5 C-31 -11 -17 -24 -3 -22 Q0 -24 3 -22 C20 -22 30 -9 31 5 Q34 24 0 24 Q-34 24 -31 5",
        )
        d.draw(
            "muzzle",
            "skin",
            "-30 9 Q-28 3 -15 7 Q-11 8 -6 4 Q0 -1 7 4 Q12 9 18 6 Q27 4 30 9 Q28 23 0 24 Q-26 24 -30 9",
            material="mark",
        )
        for s in _SIDES:
            d.oval("brow", "skin", s * 13, -6, 2.7, 2.1, material="mark")
            d.oval("cheek", "blush", s * 19, 7, 3.3, 1.6, material="mark")
        _eyes(d, 0, 2.4, 13, 3, False)
        d.draw("tongue", "blush", "-3 11 Q0 10 3 11 C5 19 -5 19 -3 11")
        muzzle(d, 0, 8)


def bow_kitten(d):
    d.scene["category"] = "animal"
    d.draw("tail", "secondary", "55 79 Q76 80 76 64 C75 47 94 49 91 66 Q89 87 57 86")
    d.draw(
        "tip",
        "cream",
        "75 71 Q82 75 90 70 Q85 86 61 86 58 79 Q70 80 75 71",
        material="mark",
    )
    d.draw("body", "cream", "20 49 C13 66 24 75 22 84 Q40 93 61 86 Q86 81 62 49")
    for x in (30, 45):
        with d.group(x, 85, key=f"foot{x}"):
            d.draw("paw", "base", "-7 -10 C-15 4 -6 5 0 5 Q9 6 7 -2 7 -10")
            for t in (-3, 1):
                d.line("toe", [(t, 1), (t - 1, 4.4)], 1.05, purpose="ornament")
    d.line("leg", "37 69 Q36 75 37 83", 1.4)
    with d.group(61, 81, 22, key="back"):
        d.oval("paw", "base", 0, 0, 8.1, 10.3)
        d.oval("pad", "blush", 0, 2, 4.1, 4.5, material="mark")
        for x in (-4, 0, 4):
            d.oval("toe", "blush", x, abs(x) * 0.4 - 5, 1.25, 1.6, material="mark")
    with d.group(42, 37, 8, scale=0.97, key="head"):
        d.draw(
            "head",
            "cream",
            "-30 -4 Q-33 -19 -29 -27 Q-27 -32 -12 -21 Q-4 -24 9 -22 Q27 -35 29 -27 Q32 -18 30 -5 C38 9 30 24 0 24 C-28 24 -38 13 -30 -4",
        )
        d.draw(
            "patch",
            "secondary",
            "-30 -4 Q-33 -19 -29 -27 Q-27 -32 -12 -21 Q-17 -6 -30 -4",
            material="mark",
        )
        d.draw(
            "patch",
            "base",
            "9 -22 Q27 -35 29 -27 Q32 -18 30 -5 Q14 -6 9 -22",
            material="mark",
        )
        for side in _SIDES:
            with d.group(flip=side, key=f"side{side}"):
                d.draw(
                    "lining", "blush", "18 -18 Q25 -25 25 -22 26 -12", material="mark"
                )
                d.line("whisker", "24 3 34 2", 1.2)
                d.line("whisker", "23 9 33 12", 1.15)
        _face(d, 0, 4, 13.1, 3.1)
    d.draw("collar", "accent", "20 53 Q43 61 62 53 61 57 Q41 65 22 57")
    for s in _SIDES:
        with d.group(39, 60, 9, flip=s, key=f"bow{s}"):
            d.draw("ribbon", "blush", "1 0 10 10 6 10 4 13 -1 1")
            d.draw("loop", "blush", "1 -2 Q14 -11 13 -3 Q15 9 1 2")
            d.line("fold", "2 0 7 -1", 0.95, purpose="ornament")
    d.oval("knot", "accent", 39, 60, 3.4)


def skunk(d):
    d.scene["category"] = "animal"
    d.draw(
        "tail",
        "shade",
        "49 76 C78 62 45 29 66 16 C84 4 100 27 90 35 Q78 28 84 51 C91 79 67 89 49 80",
    )
    d.draw(
        "stripe",
        "cream",
        "54 77 C71 54 44 30 66 16 Q78 8 89 20 C77 16 66 26 69 42 Q78 69 54 77",
        material="mark",
    )
    d.draw("body", "patch", "15 70 Q15 43 41 46 C65 43 81 87 54 89 Q10 96 15 70")
    d.draw(
        "bib", "skin", "22 55 Q36 65 55 56 Q54 87 34 87 Q22 87 22 55", material="mark"
    )
    d.draw("arm", "shade", "49 64 Q42 66 43 78 C31 83 37 95 53 89 Q64 86 61 76")
    d.draw("paw", "shade", "16 74 Q8 89 22 90 Q35 90 27 81 Q23 77 16 80")
    for x in (16, 21, 41, 46):
        d.line("toe", [(x, 85), (x - 1, 89)], 0.95, purpose="ornament")
    with d.group(36, 37, 2, key="head"):
        _ears(d, 0, -16, 19.5, 7.8, "shade", "blush")
        d.draw(
            "head",
            "patch",
            "-27 -1 C-23 -13 -17 -23 0 -23 Q22 -24 27 -3 Q38 20 0 22 Q-35 20 -27 -1",
        )
        d.draw(
            "blaze",
            "cream",
            "-8 -22 Q0 -24 8 -22 Q4 -13 2 4 Q0 10 -2 4 Q-4 -12 -8 -22",
            material="mark",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                d.oval("ring", "glint", 13, 5, 3.9, 4.4, material="mark")
                eye(d, 13, 5, 2.75)
                d.oval("cheek", "blush", 17, 11, 3.1, 1.7, material="mark")
        d.oval("muzzle", "skin", 0, 11, 8.1, 5.5, material="mark")
        muzzle(d, 0, 9)


def bluebird(d):
    d.scene["category"] = "aquatic"
    d.draw("tail", "water", "41 67 Q24 73 14 68 Q9 77 23 78 Q21 85 41 81")
    for x, y in ((41, 86), (65, 84)):
        with d.group(x, y, key=f"foot{x}"):
            d.draw(
                "foot",
                "gold",
                "-2 -6 2 -6 Q2 -3 6 -1 Q7 2 3 1 Q2 6 0 2 Q-7 5 -5 0  -2 -2",
            )
    d.draw(
        "wing",
        "water",
        "66 45 C82 34 94 30 91 40 Q91 44 86 47 Q95 49 84 57 Q88 63 74 66 65 61",
    )
    d.draw(
        "body",
        "water",
        "26 49 C21 28 31 17 48 15 Q42 7 51 12 Q54 6 57 14 C74 15 82 32 79 49 Q87 79 57 82 C37 86 17 77 26 49",
    )
    d.draw(
        "belly",
        "skin",
        "38 81 Q45 79 49 69 C55 53 78 59 76 69 Q69 86 38 81",
        material="mark",
    )
    d.draw(
        "wing",
        "water",
        "37 61 Q36 47 17 38 C9 34 5 42 14 49 Q6 53 17 58 Q13 63 25 66 Q27 71 36 67",
    )
    d.line("feather", "15 49 21 53", 1.12, purpose="ornament")
    d.line("feather", "17 58 Q21 58 24 60", 1, purpose="ornament")
    d.line("eye", "44 47 Q47 40 51 47", 2, purpose="symbol")
    eye(d, 71, 44, 2.85)
    for x, y in ((42, 51), (74, 49)):
        d.oval("cheek", "blush", x, y, 3.3, 2, material="mark")
    d.oval("beak", "gold", 60, 51, 3.8, 3.3)
    d.draw("beak", "gold", "54 49 Q60 42 66 49 Q66 52 60 51 Q54 52 54 49")


def tabby(d):
    d.scene["category"] = "aquatic"
    d.draw("tail", "base", "58 78 Q77 83 80 66 C80 56 93 59 91 71 Q86 92 58 88")
    for row in (
        "80 67 Q87 67 91 71 89 76 Q85 71 79 72",
        "73 77 Q79 79 81 84 76 86 Q74 82 69 78",
    ):
        d.draw("stripe", "patch", row, material="mark")
    d.draw(
        "body",
        "base",
        "21 51 Q13 60 20 78 Q15 91 30 89 Q80 97 76 78 C74 65 67 53 57 49",
    )
    d.draw("bib", "skin", "25 55 Q27 76 39 79 Q58 76 61 51", material="mark")
    d.draw("haunch", "base", "58 75 Q65 72 70 77 Q78 94 53 90 Q44 84 56 81")
    d.draw("stripe", "patch", "67 62 Q65 67 58 68 Q68 69 71 67", material="mark")
    for x, y in ((28, 87), (43, 88)):
        with d.group(x, y, key=f"leg{x}"):
            d.draw("paw", "base", "-6 -15 Q-5 -10 -7 -4 C-11 6 5 5 6 1 Q7 -6 9 -13")
            for t in (-3, 1):
                d.line("toe", [(t, 0), (t - 1, 3)], 0.9, purpose="ornament")
    with d.group(42, 37, 5, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "base", "10 -15 Q27 -35 28 -24 Q31 -13 27 0")
                d.draw(
                    "lining", "blush", "17 -14 Q24 -25 24 -19 25 -9", material="mark"
                )
        d.draw("head", "base", "-31 1 C-27 -30 24 -34 31 0 Q39 22 0 24 Q-36 23 -31 1")
        d.draw(
            "muzzle",
            "skin",
            "-24 16 Q-19 16 -9 9 Q0 1 8 8 Q18 16 25 16 Q19 23 0 24 Q-18 24 -24 16",
            material="mark",
        )
        d.draw(
            "stripe",
            "patch",
            "-4 -23 Q0 -24 4 -23 Q2 -16 0 -10 Q-3 -15 -4 -23",
            material="mark",
        )
        for s in _SIDES:
            with d.group(flip=s, key=f"side{s}"):
                d.draw(
                    "stripe", "patch", "10 -22 16 -20 Q13 -14 8 -12", material="mark"
                )
                d.draw("stripe", "patch", "30 -3 31 2 Q25 1 22 -2", material="mark")
                d.line("whisker", "22 6 34 5", 1.05)
                d.line("whisker", "21 10 32 13", 1.05)
        _face(d, -2, 6, 12.4, 2.95)


def grizzly(d):
    d.scene["category"] = "animal"
    d.draw(
        "body",
        "base",
        "17 72 Q16 47 42 46 C72 39 86 72 72 84 Q64 91 41 89 Q15 91 17 72",
    )
    d.draw(
        "belly", "skin", "28 69 Q40 53 55 65 Q65 73 57 87 Q36 92 28 83", material="mark"
    )
    with d.group(23, 80, -31, key="foot1"):
        d.oval("paw", "base", 0, 0, 8.8, 11.8)
        d.oval("pad", "patch", 0, 2.5, 5.3, 6.7, material="mark")
    with d.group(57, 82, 14, key="foot2"):
        d.oval("paw", "base", 0, 0, 9.8, 10)
        d.oval("pad", "patch", 0, 2.3, 6.2, 6, material="mark")
    d.draw("arm", "base", "24 49 C11 54 18 73 29 71 Q37 69 33 63 Q35 60 27 57")
    d.line("crease", "31 65 34 66", 0.95)
    d.draw("arm", "base", "61 55 Q69 51 73 40 C76 28 92 33 90 46 C89 58 78 72 66 72")
    with d.group(81, 44, 17, key="wave"):
        d.oval("pad", "patch", 0, 2, 5, 4.5, material="mark")
        for x in (-4, 0, 4):
            d.oval("toe", "patch", x, -6 + abs(x) * 0.45, 1.5, 2, material="mark")
    with d.group(40, 36, -4, key="head"):
        _ears(d, 0, -15, 20, 8.1, "base", "patch")
        d.draw(
            "head",
            "base",
            "-29 -1 C-25 -22 -14 -25 1 -24 Q23 -24 28 -4 Q34 5 29 7 Q33 11 28 12 C24 25 -22 26 -29 13 Q-33 12 -30 7 Q-34 7 -29 -1",
        )
        _eyes(d, -2, 1, 12.8, 3.1)
        d.oval("muzzle", "skin", -4, 7, 10, 7, material="mark")
        d.oval("nose", "ink", -4, 4, 4, 2.4)
        d.line("smile", "-11 8 Q-7 13 -4 6 Q-1 13 3 8", 1.6)


def fennec(d):
    d.scene["category"] = "animal"
    d.draw("tail", "base", "56 75 Q72 78 80 64 Q86 61 87 70 Q88 87 60 87")
    d.draw(
        "tip", "skin", "74 72 Q81 63 87 62 Q89 67 86 77 82 74 79 79", material="mark"
    )
    d.draw("body", "base", "27 52 61 53 C78 69 75 88 61 88 Q44 91 25 89 Q12 73 27 52")
    d.draw(
        "bib", "skin", "31 61 Q45 71 60 60 Q60 70 46 83 Q36 79 31 61", material="mark"
    )
    for s in _SIDES:
        with d.group(45, 0, flip=s, key=f"side{s}"):
            d.draw("leg", "base", "2 74 Q-4 89 4 90 Q9 93 14 89 Q21 90 20 83 18 74")
            for x in (7, 12):
                d.line("toe", [(x, 86), (x - 1, 90)], 0.95, purpose="ornament")
    with d.group(46, 45, 2, key="head"):
        for s in _SIDES:
            with d.group(flip=s, key=f"ear{s}"):
                d.draw("ear", "base", "8 -11 Q20 -29 36 -35 Q42 -37 40 -22 Q39 -3 23 5")
                d.draw(
                    "lining",
                    "blush",
                    "16 -12 Q24 -24 35 -29 Q37 -14 27 -7 Q20 -3 15 -6",
                    material="mark",
                )
                d.draw(
                    "fluff",
                    "skin",
                    "17 -5 23 -15 Q28 -16 25 -12 Q31 -14 26 -9 Q32 -8 22 -4",
                    material="mark",
                )
        d.draw(
            "head",
            "base",
            "-26 -2 Q-19 -21 -6 -19 Q-4 -22 0 -19 Q3 -22 6 -19 Q20 -19 26 -2 Q31 3 27 6 Q33 9 28 10 Q32 14 25 14 Q28 18 19 18 Q2 29 -20 19 Q-28 19 -25 15 Q-34 14 -27 10 Q-33 8 -27 5 Q-31 4 -26 -2",
        )
        _face(d, -1, 7, 12.4, 3.25)


CATALOG = {
    "panda": (
        "熊猫抱竹",
        "forest",
        "大熊猫 竹叶 bamboo giant panda",
        {
            "base": "f9f5e9",
            "patch": "262535",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "rabbit": (
        "胡萝卜兔",
        "pets",
        "兔子 萝卜 bunny carrot",
        {
            "base": "fff3eb",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "puppy": (
        "垂耳小狗",
        "pets",
        "幼犬 狗狗 项圈 dog collar",
        {
            "base": "f0b872",
            "patch": "653928",
            "secondary": "9f522b",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "frog": (
        "荷叶蛙",
        "aquatic",
        "青蛙 莲叶 lily pad",
        {
            "base": "9fdd66",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "bear": (
        "蜂蜜熊",
        "forest",
        "小熊 棕熊 蜜罐 honey brown bear",
        {
            "base": "ae6330",
            "patch": "4e2b1d",
            "secondary": "be572d",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "hedgehog": (
        "草莓刺猬",
        "forest",
        "浆果 野果 strawberry hedgie",
        {
            "base": "d9975c",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "koala": (
        "考拉抱树",
        "forest",
        "树袋熊 桉树 eucalyptus",
        {
            "base": "a1a8bc",
            "patch": "35404c",
            "secondary": "c18453",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "penguin": (
        "围巾企鹅",
        "birds",
        "帽子 雪地 winter scarf",
        {
            "base": "364b7e",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "chick": (
        "招手小鸡",
        "birds",
        "鸡宝宝 小鸡仔 chicken",
        {
            "base": "ffdf52",
            "patch": "4a2617",
            "secondary": "ffc041",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "pig": (
        "卷尾小猪",
        "farm",
        "猪仔 piglet",
        {
            "base": "ffc2b3",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "fox": (
        "狐狸喝茶",
        "forest",
        "小狐狸 茶杯 tea cup",
        {
            "base": "f88030",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "cow": (
        "花斑奶牛",
        "farm",
        "牛 小牛 calf milk",
        {
            "base": "fff0dc",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "fawn": (
        "小鹿",
        "forest",
        "梅花鹿 鹿角 deer reindeer",
        {
            "base": "d69855",
            "patch": "663729",
            "secondary": "9b623d",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "lion": (
        "小狮子",
        "safari",
        "狮王 幼狮 cub",
        {
            "base": "b56733",
            "patch": "4a2617",
            "secondary": "ffcd62",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "elephant": (
        "喷水小象",
        "safari",
        "大象 戏水 splash",
        {
            "base": "8db9d3",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "hamster": (
        "仓鼠抱瓜子",
        "pets",
        "葵花籽 瓜子 sunflower seed",
        {
            "base": "e7a667",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "corgi": (
        "柯基犬",
        "pets",
        "狗 柯基 领巾 dog bandana",
        {
            "base": "efa141",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "sloth": (
        "树懒",
        "forest",
        "树枝 休息 hanging branch",
        {
            "base": "bb7446",
            "patch": "4f3223",
            "secondary": "92542c",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "polar_bear": (
        "北极熊",
        "aquatic",
        "围巾 白熊 冬天 arctic bear",
        {
            "base": "cdf0f1",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "otter": (
        "水獭抱贝壳",
        "aquatic",
        "海獭 贝壳 sea otter shell",
        {
            "base": "a56844",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "zebra": (
        "小斑马",
        "safari",
        "条纹 马 striped horse",
        {
            "base": "fffaf0",
            "patch": "242535",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "giraffe": (
        "长颈鹿",
        "safari",
        "小鹿 长颈 动物园 zoo",
        {
            "base": "bd682d",
            "patch": "55332b",
            "secondary": "ffca57",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "squirrel": (
        "松鼠抱橡果",
        "forest",
        "松果 橡子 acorn",
        {
            "base": "ea7b35",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "mouse": (
        "奶酪鼠",
        "pets",
        "老鼠 芝士 cheese rat",
        {
            "base": "cec6dc",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "raccoon": (
        "小浣熊",
        "forest",
        "环尾 浣熊 狸猫 ringtail",
        {
            "base": "9996ae",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "turtle": (
        "小龟载鸡",
        "aquatic",
        "乌龟 小鸡 伙伴 turtle chick tortoise",
        {
            "base": "97cf6a",
            "patch": "283211",
            "secondary": "dcd85c",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "whale": (
        "喷水鲸鱼",
        "aquatic",
        "鲸鱼 喷泉 大海 海洋 cetacean",
        {
            "base": "6dabe0",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "duck": (
        "小黄鸭",
        "birds",
        "鸭子 duckling",
        {
            "base": "ffda39",
            "patch": "503328",
            "secondary": "ffdb45",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "seal": (
        "小海豹",
        "aquatic",
        "海洋 海狗 海狮 sea lion",
        {
            "base": "adc9e2",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "axolotl": (
        "六角恐龙",
        "aquatic",
        "蝾螈 六角鱼 墨西哥钝口螈 salamander",
        {
            "base": "ffb7c4",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "dinosaur": (
        "小恐龙",
        "forest",
        "龙 剑龙 恐龙宝宝 dino",
        {
            "base": "80d694",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "sheep": (
        "铃铛小羊",
        "farm",
        "绵羊 小羊羔 lamb",
        {
            "base": "fff3e6",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "alpaca": (
        "羊驼",
        "farm",
        "草泥马 美洲驼 llama",
        {
            "base": "ebc9a1",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "hippo": (
        "小河马",
        "safari",
        "河马 大嘴 hippopotamus",
        {
            "base": "bc99db",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "shiba": (
        "柴犬",
        "pets",
        "狗 柴犬 日本犬 shiba inu dog",
        {
            "base": "f2a04c",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "bow_kitten": (
        "蝴蝶结小猫",
        "pets",
        "小猫 蝴蝶结 猫咪 bow cat",
        {
            "base": "ffd9b7",
            "patch": "5a4745",
            "secondary": "b5876b",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "skunk": (
        "小臭鼬",
        "forest",
        "臭鼬 鼬獾 skunk",
        {
            "base": "303243",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "bluebird": (
        "蓝鸟",
        "birds",
        "小鸟 蓝色飞鸟 blue bird",
        {
            "base": "62c2ea",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "tabby": (
        "虎斑猫",
        "pets",
        "狸花猫 条纹猫 灰猫 tabby cat",
        {
            "base": "99a7ba",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "grizzly": (
        "挥手灰熊",
        "forest",
        "棕熊 打招呼 举手 bear hello",
        {
            "base": "96512e",
            "patch": "542526",
            "secondary": "d88e50",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
    "fennec": (
        "耳廓狐",
        "safari",
        "沙漠狐 大耳狐狸 desert fox",
        {
            "base": "efd59e",
            "patch": "43302c",
            "secondary": "fea831",
            "cream": "ffefd2",
            "ink": "251920",
        },
    ),
}
