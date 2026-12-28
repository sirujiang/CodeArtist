"""Astronomy silhouettes in local 100-unit frames."""

import math

_NIGHT = {
    "base": "2b8adb",
    "secondary": "7151cf",
    "shade": "263163",
    "accent": "f75845",
    "water": "67dfdc",
}
_ICE = {**_NIGHT, "base": "a7d0ff", "secondary": "5679cd"}
_SUN = {**_NIGHT, "base": "ff9f45", "secondary": "ff7049", "blush": "ffc7a4"}

CATALOG = {
    "rocket": ("升空火箭", "space", "火箭 发射 太空 launch spaceship", _NIGHT),
    "planet": ("环形行星", "space", "土星 星球 行星环 saturn rings", _SUN),
    "telescope": ("天文望远镜", "space", "观星 镜筒 望远镜 observatory optics", _ICE),
    "moon": ("月球", "space", "月亮 满月 环形山 lunar crater", _ICE),
    "satellite": ("人造卫星", "space", "通信 轨道 太阳能板 signal orbital", _ICE),
    "astronaut": ("太空头盔", "space", "宇航员 航天员 helmet spaceman", _NIGHT),
    "comet": ("彗星", "space", "流星 火球 shooting star meteor", _SUN),
    "solar_system": ("太阳系", "space", "太阳 轨道 行星 sun orbit planets", _NIGHT),
    "constellation": ("北斗七星", "space", "星座 星图 大熊座 big dipper stars", _NIGHT),
    "earth": (
        "地球",
        "space",
        "世界 海洋 大陆 行星 world globe planet",
        {**_NIGHT, "leaf": "53cb78"},
    ),
}


def _star(d, x, y, r=4, role="gold"):
    with d.group(x, y, scale=r):
        d.draw(
            "star",
            role,
            "0 -1 Q0.17 -0.15 0.95 0 Q0.15 0.17 0 1 Q-0.18 0.15 -0.95 0 Q-0.18 -0.14 0 -1",
            purpose="accent",
        )


def rocket(d):
    d.scene["category"] = "space"
    with d.group(52, 47, 41, key="ship"):
        d.draw("fire", "accent", "-9 25 Q-14 39 0 56 Q14 39 9 25")
        d.draw("flare", "gold", "-5 26 Q-8 38 0 46 Q8 37 5 26")
        d.box("engine", "shade", -12, 21, 24, 10, 4)
        for side in (-1, 1):
            with d.group(flip=side, key=f"fin{side}"):
                d.draw("fin", "accent", "10 -1 C21 -2 32 12 29 31 Q21 22 10 21")
                d.line("seam", "21 10 Q25 14 25 19", 1.2, "cream")
        d.draw(
            "hull",
            "cream",
            "0 -48 C-15 -37 -23 -6 -13 23 Q0 27 13 23 C23 -6 15 -37 0 -48",
        )
        d.draw(
            "nose cone", "accent", "0 -48 Q-8 -42 -13 -27 Q0 -22 13 -27 Q8 -42 0 -48"
        )
        d.draw("skirt", "base", "-15 16 Q0 19 15 16 13 24 Q0 28 -13 24")
        d.oval("rim", "gold", 0, -5, 11)
        d.oval("window", "shade", 0, -5, 8, material="glass")
        d.line("shine", "-5 -6 Q-4 -10 0 -10", 2, "glint", purpose="ornament")
        for x in (-6, 0, 6):
            d.oval("rivet", "base", x, 11, 1.45, purpose="ornament")
    _star(d, 23, 23, 6)
    _star(d, 81, 66, 5)
    _star(d, 72, 83, 2.9, "secondary")


def planet(d):
    d.scene["category"] = "space"
    with d.group(50, 50, -23, key="orbit"):
        d.oval("ring back", "secondary", 0, 0, 46, 13)
        d.oval("ring light", "cream", 0, 0, 38, 8)
        d.oval("sphere", "base", 0, 0, 32)
        d.draw(
            "tropic",
            "blush",
            "-29 -13 Q0 -4 29 -13 Q31 -9 31 -7 Q1 3 -31 -7 Q-31 -10 -29 -13",
        )
        d.line("cloud belt", "-21 -22 Q0 -14 21 -22", 2, "cream")
        d.line("polar belt", "-19 23 Q0 29 19 23", 2, "shade")
        d.draw(
            "ring front",
            "gold",
            "-46 0 Q-46 16 0 16 Q46 16 46 0 38 0 Q38 7 0 7 Q-38 7 -38 0",
        )
        d.line("ice arc", "-36 8 Q-27 11 -15 11", 1.3, "glint")
    _star(d, 16, 23, 6)
    _star(d, 82, 77, 5, "base")
    _star(d, 74, 86, 3)


def telescope(d):
    d.scene["category"] = "space"
    for x in (21, 50, 79):
        d.line(
            "leg", [(50, 47), (x, 87)], 5, "base", purpose="structure", key=f"leg{x}"
        )
        d.box("foot", "shade", x - 4, 84, 8, 6, 2)
    d.box("fork", "shade", 43, 36, 14, 22, 5)
    with d.group(50, 36, -24, key="scope"):
        d.box("ocular", "shade", -43, -5, 23, 10, 3)
        d.box("eyecup", "accent", -45, -8, 6, 16, 2)
        d.box("focuser", "secondary", -32, -9, 21, 18, 3)
        d.draw("barrel", "base", "-22 -10 31 -15 31 15 -22 10 Q-26 0 -22 -10")
        d.line("reflex", "-15 -6 17 -9", 2, "glint")
        d.box("collar", "gold", 21, -16, 12, 32, 3)
        d.oval("front ring", "shade", 33, 0, 7, 16)
        d.oval("objective", "water", 34, 0, 4, 12, material="glass")
        d.line("shine", "34 -8 35 -3", 1.3, "glint")
    d.oval("bearing", "gold", 50, 49, 7.7)
    d.oval("pivot", "shade", 50, 49, 3)
    _star(d, 19, 23, 6)


def _crater(d, x, y, r):
    d.oval("crater", "secondary", x, y, r, r * 0.81)
    d.oval("basin", "shade", x - r * 0.13, y - r * 0.15, r * 0.6, r * 0.42)
    d.line(
        "rim",
        [(x - r * 0.64, y + r * 0.77), (x, y + r), (x + r * 0.54, y + r * 0.81)],
        1.1,
        "glint",
        purpose="ornament",
    )


def moon(d):
    d.scene["category"] = "space"
    d.oval("lunar disk", "base", 50, 50, 39)
    d.draw(
        "shadow", "water", "64 14 C99 29 95 75 61 87 Q41 93 23 77 C66 87 94 45 64 14"
    )
    d.line("rim", "18 45 Q20 27 39 20", 2.2, "glint")
    for i, (x, y, r) in enumerate(
        [
            (34, 38, 8.6),
            (54, 23, 4.5),
            (27, 61, 4.7),
            (59, 59, 10),
            (60, 41, 3),
            (42, 69, 2.5),
        ]
    ):
        with d.group(key=f"crater{i}"):
            _crater(d, x, y, r)
    _star(d, 83, 22, 6)
    _star(d, 13, 75, 4)


def satellite(d):
    d.scene["category"] = "space"
    with d.group(49, 56, 22, scale=0.93, key="array"):
        d.box("spar", "shade", -39, -3, 78, 6, 1.5)
        for side in (-1, 1):
            with d.group(flip=side, key=f"panel{side}"):
                d.box("solar wing", "secondary", 17, -14, 24, 28, 2)
                for y in (-5, 5):
                    d.line("bus", [(18, y), (40, y)], 1.3, "cream")
                for x in (25, 33):
                    d.line("cell edge", [(x, -13), (x, 13)], 1.3, "cream")
        d.box("nozzle", "shade", -7, 15, 14, 9, 3)
        d.box("body", "base", -12, -19, 24, 38, 5)
        d.box("band", "gold", -12, 8, 24, 6, 2)
        d.oval("sensor", "shade", 0, -4, 6, material="glass")
        d.oval("glint", "glint", -1, -6, 2)
        d.box("pivot", "shade", -4, -25, 8, 9, 2)
        d.draw("dish", "cream", "-15 -31 15 -31 Q14 -20 0 -20 Q-14 -20 -15 -31")
        d.line("feed", "0 -31 0 -38", 2)
        d.oval("receiver", "accent", 0, -38, 3.4)
        for r in (8, 21):
            d.line(
                "wave",
                f"{-r / 2} {-41 - r * 0.30} Q0 {-46 - r * 0.43} {r / 2} {-41 - r * 0.30}",
                1.55,
                "shade",
            )
    _star(d, 19, 77, 6)


def astronaut(d):
    d.scene["category"] = "space"
    d.oval("seal", "shade", 50, 79, 29, 10)
    d.box("neck ring", "base", 21, 69, 58, 15, 6)
    d.line("seam", "28 79 Q49 83 72 79", 1.6, "cream")
    d.draw(
        "helmet",
        "cream",
        "16 57 C12 -3 88 -3 84 57 Q82 76 71 76 Q50 80 29 76 Q18 76 16 57",
    )
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"radio{side}"):
            d.box("ear pad", "shade", 29, 36, 12, 26, 5)
            d.box("speaker", "accent", 34, 40, 9, 18, 4)
    d.box("trim", "gold", 20, 28, 60, 43, 17)
    d.box("visor", "shade", 24, 32, 52, 35, 14, material="glass")
    d.line("shine", "30 47 Q31 37 41 37", 3, "glint", purpose="ornament")
    d.line("short shine", "32 53 33 56", 1.8, "glint")
    _star(d, 60, 48, 8)
    _star(d, 67, 57, 3, "water")
    d.box("vent", "base", 42, 17, 16, 6, 2)


def comet(d):
    d.scene["category"] = "space"
    d.draw(
        "tail",
        "accent",
        "10 63 Q14 36 66 14 40 38 Q63 24 92 9 Q77 39 64 52 84 41 Q62 88 35 91 C17 94 6 78 10 63",
    )
    d.draw("jet", "gold", "16 65 Q18 52 48 33 39 49 74 28 53 62 66 54 Q54 84 33 84")
    d.oval("meteor", "secondary", 34, 67, 21)
    _crater(d, 26, 62, 6)
    _crater(d, 41, 72, 4.4)
    d.line("shine", "21 72 Q24 79 32 79", 2, "cream")
    _star(d, 16, 25, 7)
    _star(d, 81, 75, 6, "base")
    _star(d, 67, 88, 3)


def solar_system(d):
    d.scene["category"] = "space"
    with d.group(50, 51, -22, scale=0.92, key="ecliptic"):
        for r, b in [(45, 27), (31, 17)]:
            pts = [
                (r * math.cos(i * math.pi / 40), b * math.sin(i * math.pi / 40))
                for i in range(81)
            ]
            d.line("orbit", pts, 1.5, "shade")
        for i in range(12):
            with d.group(angle=i * 30, key=f"ray{i}"):
                d.line("beam", "0 13 0 16", 1.7, "gold", purpose="structure")
        d.oval("sun", "gold", 0, 0, 11.3)
        d.line("shine", "-7 -2 Q-6 -7 0 -7", 2, "cream")
        for i, (x, y, r, role) in enumerate(
            [
                (44, 0, 5, "accent"),
                (-37, -15, 7, "base"),
                (9, 26, 7, "leaf"),
                (-24, 11, 4.6, "accent"),
                (20, -13, 3.8, "secondary"),
            ]
        ):
            with d.group(x, y, key=f"planet{i}"):
                d.oval("planet", role, 0, 0, r)
                d.oval("glint", "glint", -r * 0.25, -r * 0.35, r * 0.26)
    _star(d, 30, 15, 5)
    _star(d, 79, 79, 5, "base")


def constellation(d):
    d.scene["category"] = "space"
    pts = [(14, 30), (31, 25), (47, 35), (58, 49), (54, 71), (78, 76), (86, 54)]
    d.line("bowl and handle", [*pts, pts[3]], 3.4, "secondary", purpose="structure")
    for i, (x, y) in enumerate(pts):
        with d.group(x, y, key=f"star{i}"):
            d.oval("halo", "shade", 0, 0, 7)
            _star(d, 0, 0, 5.5, "gold" if i % 2 == 0 else "cream")
    for x, y in [(18, 60), (33, 78), (78, 24), (67, 15)]:
        _star(d, x, y, 3.6, "accent")


def earth(d):
    d.scene["category"] = "space"
    d.oval("ocean", "base", 50, 50, 40, material="glass")
    d.draw(
        "north america",
        "leaf",
        "14 35 Q21 18 46 11 41 20 31 21 37 26 44 24 43 33 35 39 30 47 21 45 27 54 20 50",
    )
    d.draw(
        "south america",
        "leaf",
        "25 54 Q32 50 40 57 47 59 Q47 66 39 69 36 79 Q28 75 29 67 23 63",
    )
    d.draw(
        "eurasia",
        "leaf",
        "57 13 Q78 15 87 39 81 47 74 39 71 45 65 37 61 34 57 38 49 31 58 27 52 23 64 19",
    )
    d.draw(
        "africa",
        "leaf",
        "52 40 64 40 70 51 76 52 70 60 Q67 77 58 76 56 62 47 60 Q39 50 52 40",
    )
    d.oval("island", "leaf", 74, 68, 2.5, 4)
    d.line("south pole", "40 84 Q49 87 59 84", 2.2, "cream")
    _star(d, 83, 17, 6)
    _star(d, 16, 79, 5)
