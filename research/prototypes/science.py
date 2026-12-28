"""Layered instrument, physical science and natural-history motifs."""

import math

_LAB = {
    "base": "7dbfea",
    "shade": "223961",
    "secondary": "30baad",
    "water": "8cdef9",
    "accent": "ee5669",
    "leaf": "68bb74",
}
_HOT = {**_LAB, "secondary": "ffb234", "accent": "fb543e"}
_LIFE = {
    **_LAB,
    "base": "70d1af",
    "secondary": "8a78d7",
    "accent": "f66b7b",
    "blush": "ffcca8",
}
_ROSE = {
    **_LAB,
    "base": "ee858c",
    "secondary": "ffc1a4",
    "accent": "db557b",
    "blush": "fbaa9b",
}

CATALOG = {
    "microscope": ("显微镜", "lab", "显微观察 光学 仪器 optics objective", _LAB),
    "flask": ("锥形瓶", "lab", "化学 烧瓶 溶液 锥形烧瓶 erlenmeyer chemistry", _LIFE),
    "test_tubes": ("试管架", "lab", "试剂 试管 样本 rack samples", _LAB),
    "beaker": ("烧杯", "lab", "刻度杯 搅拌 液体 glass chemistry", _LAB),
    "pipette": ("滴管", "lab", "移液 吸管 水滴 dropper liquid", _LAB),
    "burner": ("本生灯", "lab", "火焰 煤气灯 喷灯 bunsen flame", _HOT),
    "goggles": ("护目镜", "lab", "安全眼镜 防护 safety glasses", _LAB),
    "thermometer": ("温度计", "lab", "温度 体温 冷热 temperature heat", _HOT),
    "atom": ("原子", "physics", "原子核 电子轨道 electron nucleus", _LAB),
    "magnet": ("马蹄磁铁", "physics", "磁力 磁场 磁铁 horseshoe magnetic", _HOT),
    "prism": ("三棱镜", "physics", "光谱 折射 彩虹 光学 rainbow spectrum", _LAB),
    "battery": ("电池", "physics", "电量 能量 充电 power energy", _LIFE),
    "balance": ("天平", "physics", "天平秤 质量 平衡 scales weight", _HOT),
    "newton_cradle": (
        "牛顿摆",
        "physics",
        "碰撞 动量守恒 摆球 pendulum collision",
        _LAB,
    ),
    "molecule": ("分子", "physics", "分子模型 化学键 结构 bond chemistry", _LAB),
    "circuit": ("电路", "physics", "灯泡 开关 电学 electric switch", _HOT),
    "dna": ("DNA 双螺旋", "biology", "基因 遗传 螺旋 gene helix", _LIFE),
    "sprout": ("萌芽", "biology", "发芽 绿植 根系 幼苗 seedling plant", _LIFE),
    "lungs": ("肺", "biology", "肺部 呼吸器官 支气管 respiratory anatomy", _ROSE),
    "cell": ("细胞", "biology", "细胞核 动物细胞 organelles nucleus", _LIFE),
    "brain": ("大脑", "biology", "神经 脑科学 灵感 智慧 mind neuroscience", _ROSE),
    "bacteria": ("细菌", "biology", "微生物 菌体 microbe bacillus", _LIFE),
    "anatomical_heart": (
        "心脏",
        "biology",
        "心房 心室 心血管器官 heart anatomy",
        _ROSE,
    ),
    "plant_cell": (
        "植物细胞",
        "biology",
        "叶绿体 液泡 细胞壁 chloroplast botany",
        _LIFE,
    ),
    "spring": ("弹簧", "physics", "螺旋 弹力 压缩 coil elasticity", _LAB),
    "pendulum": ("单摆", "physics", "摆锤 振动 摆动 mechanics oscillation", _HOT),
    "petri_dish": ("培养皿", "lab", "菌落 培养 微生物 culture colony", _LIFE),
    "virus": ("病毒", "biology", "微生物 病毒颗粒 病原体 microbe pathogen", _LIFE),
    "radiation": (
        "辐射标志",
        "physics",
        "放射性 核物理 警告 radioactive nuclear",
        _HOT,
    ),
    "round_flask": ("圆底烧瓶", "lab", "玻璃 化学 液体 round bottom flask", _LAB),
    "test_tube": ("试管", "lab", "样品 检验 样本 sample vial", _LAB),
    "fossil": ("菊石化石", "biology", "古生物 螺旋 贝壳 ammonite shell", _HOT),
    "periodic_table": (
        "元素周期表",
        "lab",
        "化学 元素 元素表 elements chemistry",
        _LAB,
    ),
}


def _shine(d, x, y, r):
    d.oval("shine", "glint", x, y, r, purpose="ornament")


def _drop(d, x, y, r, role="water"):
    with d.group(x, y, scale=r):
        d.draw(
            "drop",
            role,
            "0 -1.6 C0.22 -0.98 1 -0.41 1 0 C1 1.34 -1 1.34 -1 0 Q-1 -0.37 0 -1.6",
        )
        _shine(d, -0.35, 0.13, 0.23)


def microscope(d):
    d.scene["category"] = "lab"
    d.draw("frame", "base", "44 28 C88 12 98 76 62 87 44 79 C85 71 74 35 48 40")
    d.line("accent curve", "70 32 Q81 41 78 57", 2, "cream")
    d.draw("leg", "shade", "36 76 Q63 79 70 63 74 85 30 85")
    d.box("foot", "base", 16, 80, 69, 12, 5)
    d.box("sole", "shade", 20, 89, 60, 4, 2)
    d.oval("lamp", "gold", 39, 75, 10, 5)
    d.box("stage", "secondary", 15, 61, 58, 7, 3)
    d.box("slide", "cream", 24, 57, 25, 4, 1)
    with d.group(44, 33, 27, key="barrel"):
        d.box("ocular", "shade", -7, -25, 14, 15, 3)
        d.box("eyecup", "secondary", -10, -26, 20, 6, 2.5)
        d.box("objective", "shade", -6, 9, 12, 15, 2)
        d.box("focus rim", "gold", -9, 13, 18, 5, 2)
        d.box("tube", "base", -11, -15, 22, 30, 5)
        d.line("gloss", "-6 -9 -6 8", 2, "glint")
    d.oval("focus knob", "accent", 54, 38, 10)
    d.oval("bearing", "cream", 54, 38, 5)


def flask(d):
    d.scene["category"] = "lab"
    d.draw(
        "glass",
        "water",
        "38 20 38 42 13 79 Q9 90 22 90 78 90 Q91 90 87 79 62 42 62 20",
        material="glass",
    )
    d.draw(
        "reaction",
        "secondary",
        "35 55 Q44 49 53 55 Q60 59 66 55 81 79 Q84 85 76 85 24 85 Q17 85 19 80",
    )
    d.oval("bubble", "glint", 38, 72, 4)
    d.oval("bubble", "glint", 48, 63, 2.6)
    d.oval("bubble", "glint", 53, 77, 1.9)
    for i, y in enumerate((64, 70, 76)):
        d.line("measure", [(60, y), (65 + i * 3, y)], 1.4, "ink", purpose="ornament")
    d.line("gloss", "43 27 43 43 39 49", 2, "glint")
    d.box("rim", "base", 33, 16, 34, 8, 3)
    d.oval("vapor", "accent", 49, 9.7, 3.3)
    d.oval("vapor", "gold", 62, 8, 1.8)


def test_tubes(d):
    d.scene["category"] = "lab"
    d.box("base", "shade", 7, 75, 86, 13, 4)
    for x in (12, 88):
        d.box("support", "secondary", x - 3, 36, 6, 44, 2)
    for i, (x, y, role) in enumerate(
        [(27, 25, "accent"), (50, 43, "leaf"), (73, 31, "gold")]
    ):
        with d.group(x, 0, key=f"tube{i}"):
            d.box("tube", "water", -8, 12, 16, 60, 8, material="glass")
            d.draw(
                "sample",
                role,
                f"-5.6 {y} Q0 {y + 3} 5.6 {y} 5.6 64 C5.6 72 -5.6 72 -5.6 64",
            )
            d.box("lip", "base", -10.5, 11, 21, 7, 2.5)
            d.line("gloss", "-4 21 -4 30", 1.4, "glint")
            _shine(d, 1, 57, 1.7)
    d.box("rail", "base", 7, 36, 86, 10, 4)
    for x in (13, 87):
        d.oval("fastener", "gold", x, 41, 2.3)


def beaker(d):
    d.scene["category"] = "lab"
    d.draw(
        "glass",
        "water",
        "10 23 82 23 82 82 Q82 91 73 91 28 91 Q20 91 20 82 20 37 Q19 30 10 27",
        material="glass",
    )
    d.line("rod", "50 71 82 11", 5, "shade", purpose="structure")
    d.oval("grip", "accent", 82, 11, 5)
    d.draw(
        "liquid",
        "base",
        "25 47 Q35 41 51 48 Q65 54 77 46 77 80 Q77 86 70 86 32 86 Q25 86 25 80",
    )
    d.line("rim", "14 24 82 24", 2.4, "ink")
    for i in range(5):
        y = 37 + 9 * i
        d.line("graduation", [(28, y), (42 if i % 2 == 0 else 36, y)], 2, "ink")
    d.oval("bubble", "cream", 61, 64, 5)
    d.oval("bubble", "cream", 51, 75, 2.6)
    d.oval("bubble", "cream", 70, 56, 2)
    d.line("reflex", "26 31 26 37", 1.7, "glint")


def pipette(d):
    d.scene["category"] = "lab"
    with d.group(51, 43, 44, key="dropper"):
        d.box("bulb", "base", -13, -44, 26, 37, 12)
        d.line("shine", "-7 -28 Q-8 -36 -1 -38", 2, "glint")
        d.draw(
            "glass",
            "water",
            "-9 -6 -9 26 -4 34 -4 43 Q0 48 4 43 4 34 9 26 9 -6",
            material="glass",
        )
        d.draw("fluid", "accent", "-5 9 Q0 14 5 9 5 25 0 33 -5 25")
        for y in (0, 6, 12, 18, 24):
            d.line("scale", [(-9, y), (-5, y)], 1.3)
        d.box("cap", "shade", -18, -17, 36, 13, 4)
        for x in range(-12, 13, 6):
            d.line("ridge", [(x, -13), (x, -8)], 1.45, "cream", purpose="ornament")
    _drop(d, 20, 85, 7, "accent")


def burner(d):
    d.scene["category"] = "lab"
    d.line("hose", "44 71 C65 70 83 69 91 82", 5, "shade", purpose="structure")
    d.box("valve", "gold", 56, 65, 16, 11, 3)
    d.draw(
        "foot", "base", "42 71 Q42 79 22 82 Q14 84 17 91 76 91 Q80 84 72 82 53 77 53 70"
    )
    d.box("pipe", "shade", 40, 38, 15, 40, 3)
    d.box("sleeve", "base", 37, 55, 21, 15, 4)
    d.oval("air vent", "ink", 47.5, 62.5, 4)
    d.box("lip", "base", 36, 36, 23, 6, 2)
    d.draw(
        "flame",
        "accent",
        "47 36 C28 35 29 23 39 16 Q36 24 43 22 Q53 15 49 6 C69 18 64 35 47 36",
    )
    d.draw("core", "gold", "47 36 Q34 31 47 25 Q52 22 51 18 C59 28 55 36 47 36")


def goggles(d):
    d.scene["category"] = "lab"
    d.draw(
        "strap",
        "shade",
        "11 39 Q15 15 49 15 Q84 15 89 42 79 50 Q76 27 49 27 Q25 26 21 51",
    )
    d.box("buckle", "accent", 51, 13, 20, 17, 4)
    d.box("web", "shade", 55, 18, 12, 7, 1.5)
    d.box("frame", "secondary", 7, 37, 86, 27, 6)
    d.draw(
        "bridge",
        "base",
        "12 41 Q12 33 22 33 78 33 Q89 33 89 43 85 71 Q84 81 71 81 62 81 Q56 81 54 70 Q50 60 46 70 Q44 81 38 81 28 81 Q16 81 15 71",
    )
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"lens{side}"):
            d.draw(
                "lens",
                "water",
                "4 44 Q4 40 9 40 27 40 Q33 40 32 47 29 67 Q28 74 23 74 16 74 Q11 74 10 68 4 55",
                material="glass",
            )
            d.line("reflection", "15 46 24 55", 2.2, "glint")
            d.line("reflection", "14 53 20 59", 1.3, "glint")


def thermometer(d):
    d.scene["category"] = "lab"
    with d.group(49, 50, 32, key="glass"):
        d.oval("base", "base", 0, 26, 18)
        d.box("stem", "water", -11, -45, 22, 74, 10, material="glass")
        d.oval("bulb", "water", 0, 26, 15)
        d.oval("reservoir", "accent", 0, 26, 11)
        d.box("column", "accent", -4, -18, 8, 41, 4)
        for i in range(7):
            y = -31 + i * 7
            d.line("degree", [(5 if i % 2 == 0 else 7, y), (11, y)], 1.6)
        _shine(d, -4, 22, 2.6)
    for i in range(8):
        with d.group(23, 21, i * 45, key=f"ray{i}"):
            d.line("ray", "0 -11 0 -15", 1.9, "gold", purpose="structure")
    d.oval("sun", "gold", 23, 21, 8)
    for i in range(3):
        with d.group(79, 76, i * 60, key=f"ice{i}"):
            d.line("spoke", "0 -11 0 11", 2, "secondary", purpose="structure")
    d.oval("crystal", "base", 79, 76, 4)


def _orb(d, x, y, r, role):
    d.oval("orb", role, x, y, r)
    _shine(d, x - 0.30 * r, y - 0.35 * r, 0.23 * r)


def atom(d):
    d.scene["category"] = "physics"
    pts = [
        (43 * math.cos(i * math.pi / 40), 16 * math.sin(i * math.pi / 40))
        for i in range(81)
    ]
    for i in range(3):
        with d.group(50, 50, i * 60, key=f"orbit{i}"):
            d.line("orbit", pts, 2.3, "shade", purpose="line")
    for i, (a, role) in enumerate([(0, "leaf"), (120, "gold"), (240, "accent")]):
        with d.group(50, 50, a, key=f"electron{i}"):
            _orb(d, 38.5, 6, 5.8, role)
    _orb(d, 50, 50, 10.5, "base")


def magnet(d):
    d.scene["category"] = "physics"
    with d.group(46, 54, 34, scale=0.91, key="horseshoe"):
        d.draw(
            "body",
            "accent",
            "-36 -29 -16 -29 -16 7 C-16 28 16 28 16 7 16 -29 36 -29 36 7 C36 55 -36 55 -36 7",
        )
        for side in (-1, 1):
            with d.group(flip=side, key=f"pole{side}"):
                d.box("pole", "base", 16, -41, 20, 17, 2)
                d.line("seam", "21 -35 31 -35", 1.7, "cream")
        d.line("shine", "-29 9 Q-27 29 -8 34", 3, "cream", purpose="ornament")
        d.draw(
            "bolt",
            "gold",
            "0 -41 10 -41 2 -28 11 -28 -5 -6 -2 -22 -11 -22",
            purpose="symbol",
        )


def prism(d):
    d.scene["category"] = "physics"
    for i, role in enumerate(("accent", "gold", "leaf", "base", "secondary")):
        d.line(
            "spectrum",
            [(48, 57), (90, 26 + 12 * i)],
            4.1,
            role,
            purpose="structure",
            key=f"ray{i}",
        )
    d.line("incident", "8 42 48 57", 4, "gold", purpose="structure")
    d.draw("side", "base", "45 16 55 21 85 81 76 84")
    d.draw("crystal", "water", "13 84 45 16 76 84", material="glass")
    d.draw("reflection", "cream", "25 75 44 34 41 48 31 75")
    d.line("inner ray", "29 50 48 57 62 54", 2, "glint", purpose="symbol")
    d.draw("glare", "gold", "17 18 20 25 27 28 20 30 17 37 14 30 7 28 14 25")


def battery(d):
    d.scene["category"] = "physics"
    with d.group(50, 51, 22, scale=0.965, key="cell"):
        d.box("pole", "shade", -10, -46, 20, 12, 4)
        d.box("casing", "base", -24, -38, 48, 78, 8)
        d.box("cap", "gold", -24, -38, 48, 20, 7)
        d.box("ring", "shade", -25, -23, 50, 7, 2)
        d.draw(
            "bolt", "gold", "1 -10 12 -10 3 5 15 5 -6 32 -2 14 -14 14", purpose="symbol"
        )
        d.line("positive", "-5 -30 5 -30", 2.2, purpose="symbol")
        d.line("positive", "0 -35 0 -25", 2.2, purpose="symbol")
        d.line("shine", "-18 -9 -18 7", 2, "glint")
        d.line("stripe", "-15 34 15 34", 1.7, "shade")


def balance(d):
    d.scene["category"] = "physics"
    d.box("stand", "base", 44, 13, 12, 67, 4)
    d.draw(
        "base", "shade", "26 85 Q27 78 41 77 42 70 58 70 59 77 Q72 78 74 85 74 90 26 90"
    )
    d.box("badge", "gold", 37, 80, 26, 7, 2)
    d.line("beam", "20 28 80 28", 5, "base", purpose="structure")
    d.oval("pivot", "gold", 50, 28, 8)
    d.oval("bearing", "shade", 50, 28, 3)
    d.oval("finial", "accent", 50, 13, 5)
    for x in (21, 79):
        with d.group(x, 28, key=f"pan{x}"):
            d.line("cord", "-14 30 0 0 14 30", 1.75)
            d.oval("pin", "accent", 0, 0, 3.4)
            d.draw("dish", "secondary", "-15 29 15 29 Q13 40 0 40 Q-13 40 -15 29")
            d.line("rim", "-10 32 10 32", 1.4, "cream")


def newton_cradle(d):
    d.scene["category"] = "physics"
    d.box("pedestal", "shade", 6, 75, 88, 12, 5)
    d.box("edge", "secondary", 10, 76, 80, 5, 2)
    d.line(
        "arch",
        "11 76 11 25 Q11 16 20 16 67 16 Q74 16 74 24 74 76",
        4,
        "base",
        purpose="structure",
    )
    for i in range(5):
        with d.group(20 + 11 * i, 18, -34 if i == 4 else 0, key=f"pendulum{i}"):
            d.line("string", "0 0 0 40", 1.4)
            _orb(d, 0, 42, 5.5, "accent" if i == 4 else "gold")
    d.line("trajectory", "65 69 Q79 68 88 59", 1.4, "ink", purpose="ornament")


def molecule(d):
    d.scene["category"] = "physics"
    bonds = [
        (50, 53, 25, 28),
        (50, 53, 61, 18),
        (50, 53, 80, 62),
        (50, 53, 37, 83),
        (25, 28, 13, 48),
        (80, 62, 86, 41),
    ]
    for i, (x, y, u, v) in enumerate(bonds):
        d.line(
            "bond", [(x, y), (u, v)], 6, "shade", purpose="structure", key=f"bond{i}"
        )
    for i, (x, y, r, role) in enumerate(
        [
            (13, 48, 6, "secondary"),
            (86, 41, 6, "gold"),
            (25, 28, 11, "accent"),
            (61, 18, 10, "leaf"),
            (80, 62, 12, "secondary"),
            (37, 83, 10, "accent"),
            (50, 53, 16, "base"),
        ]
    ):
        with d.group(key=f"node{i}"):
            _orb(d, x, y, r, role)


def circuit(d):
    d.scene["category"] = "physics"
    d.line("wire", "42 49 14 49 14 81 39 81", 3, "shade", purpose="structure")
    d.line("wire", "58 49 86 49 86 81 65 81", 3, "shade", purpose="structure")
    d.box("battery", "base", 7, 56, 14, 18, 3)
    d.box("cell cap", "gold", 7, 56, 14, 6, 1)
    d.oval("bulb", "gold", 50, 26, 15, material="glass")
    d.line("filament", "45 40 42 26 47 29 50 24 53 29 58 26 55 40", 1.75)
    d.box("screw", "base", 40, 39, 20, 15, 4)
    d.line("contact", "43 46 57 46", 1.6)
    d.oval("pivot", "accent", 39, 81, 5)
    d.oval("socket", "accent", 65, 81, 5)
    d.line("switch", "39 81 61 65", 4, "secondary", purpose="structure")
    for side in (-1, 1):
        with d.group(50, 26, flip=side, key=f"rays{side}"):
            d.line("ray", "20 0 29 0", 2)
            d.line("ray", "14 -13 19 -19", 2)
            d.line("ray", "18 10 25 14", 2)


def dna(d):
    d.scene["category"] = "biology"
    with d.group(50, 50, 29, scale=0.86, key="helix"):
        for y in (-37, -32, -26, -16, -10, -4, 4, 10, 16, 26, 32, 37):
            h = abs(21 * math.cos(y * math.pi / 42))
            d.line("base pair", [(-h, y), (h, y)], 2.1, "ink", purpose="symbol")
        for i, (y0, y1) in enumerate([(-42, -21), (-21, 21), (21, 42)]):
            for side in [1, -1] if i == 1 else [-1, 1]:
                with d.group(key=f"strand{i}_{side}"):
                    pts = [
                        (side * 21 * math.cos(y * math.pi / 42), y)
                        for y in range(y0, y1 + 1)
                    ]
                    d.line(
                        "rail",
                        pts,
                        7,
                        "base" if side == 1 else "accent",
                        purpose="structure",
                    )
                    d.line(
                        "sheen",
                        [(x - 1.2, y) for x, y in pts[3:-3]],
                        1.25,
                        "glint",
                        purpose="ornament",
                    )


def sprout(d):
    d.scene["category"] = "biology"
    d.draw(
        "soil",
        "secondary",
        "9 70 Q17 58 31 61 Q51 49 63 60 Q81 57 91 70 Q72 84 50 82 Q25 85 9 70",
    )
    d.line("stem", "51 64 Q44 38 67 21", 3.2, "leaf", purpose="line")
    d.line("left twig", "49 49 Q39 35 27 34", 2.3, "leaf", purpose="line")
    d.draw("leaf", "leaf", "44 41 C25 48 10 39 8 21 Q37 16 44 41")
    d.line("vein", "16 27 Q28 29 43 41", 1.55, "cream")
    d.draw("young leaf", "leaf", "56 32 C56 11 73 10 92 9 Q88 37 56 32")
    d.line("vein", "56 32 Q67 22 82 16", 1.55, "cream")
    d.draw("seed", "base", "39 67 Q39 56 50 61 Q62 53 63 67 Q53 76 39 67")
    d.line("root", "50 66 Q57 72 49 81 53 90", 2.35, "ink")
    d.line("root fork", "52 74 42 75 36 84", 1.8, "ink")
    d.line("root fork", "51 79 63 78 69 85", 1.7, "ink")
    d.line("root fork", "46 75 43 80", 1.1, "ink")
    for x, y, r in [(22, 68, 2.3), (69, 67, 1.7), (77, 71, 2.1)]:
        d.oval("granule", "shade", x, y, r, purpose="ornament")


def lungs(d):
    d.scene["category"] = "biology"
    d.box("trachea", "base", 44, 7, 12, 37, 4)
    for y in range(13, 36, 6):
        d.line("cartilage", [(45, y), (55, y)], 1.35, "shade")
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"lung{side}"):
            d.draw(
                "lobe",
                "blush",
                "6 45 C9 18 23 21 32 40 Q43 59 42 80 C41 95 27 89 19 83 Q6 80 6 67",
            )
            d.draw(
                "lower lobe",
                "base",
                "7 68 Q27 69 37 54 Q43 70 42 80 C41 95 27 89 19 83 Q7 80 7 68",
            )
            d.line("bronchus", "0 38 Q16 48 22 59 26 73", 3.4, "shade", purpose="line")
            d.line("outer branch", "20 55 Q25 52 30 44", 2.2, "ink")
            d.line("inner branch", "13 49 12 59", 2, "ink")
            d.line("apical branch", "22 52 21 39", 1.85, "ink")
            d.line("terminal branch", "24 64 32 70 35 76", 1.8, "ink")
            d.line("terminal branch", "25 68 19 75", 1.6, "ink")


def _organelle(d, x, y, a):
    with d.group(x, y, a, key=f"mito{x}"):
        d.draw(
            "mitochondrion",
            "secondary",
            "-12 0 C-13 -9 15 -9 12 0 Q11 6 6 4 Q0 2 -5 5 Q-11 8 -12 0",
        )
        d.line("cristae", "-8 1 -5 -2 -2 0 2 -3 5 0 8 -2", 1.15)


def cell(d):
    d.scene["category"] = "biology"
    d.draw(
        "membrane",
        "base",
        "9 41 C14 14 41 8 62 11 Q93 14 91 48 C92 71 74 94 50 90 C27 87 2 73 9 41",
    )
    d.draw(
        "cytoplasm",
        "water",
        "14 42 C17 19 43 14 62 16 Q88 20 86 48 C87 68 71 88 50 85 Q6 79 14 42",
    )
    d.oval("nucleus", "accent", 44, 47, 18, 16)
    _orb(d, 43, 45, 9, "shade")
    _organelle(d, 62, 26, 12)
    _organelle(d, 36, 71, 22)
    _organelle(d, 72, 57, -58)
    for i in range(3):
        d.line(
            "golgi",
            [
                (57 + i * 2, 60 + i * 2),
                (62 + i * 2, 69 + i * 2),
                (70 + i * 2, 67 + i * 2),
            ],
            1.5,
            "shade",
        )
    for x, y, r in [(24, 38, 2), (34, 26, 3), (48, 78, 2), (75, 42, 3), (22, 56, 2)]:
        d.oval("vesicle", "cream", x, y, r, purpose="accent")


def brain(d):
    d.scene["category"] = "biology"
    d.draw("stem", "shade", "37 58 64 58 66 76 75 91 62 91 Q54 73 37 73")
    d.oval("cerebellum", "accent", 71, 66, 17, 13)
    for y in (66, 70, 74):
        d.line("fold", [(65, y), (74, y + 1), (82, y - 2)], 1.1, "cream")
    d.draw(
        "cortex",
        "base",
        "19 67 Q6 66 8 52 Q4 41 15 35 Q14 24 26 22 Q32 10 45 13 Q55 5 66 16 Q78 14 82 27 C96 34 89 44 92 48 C98 64 79 67 69 61 Q58 71 45 66 Q29 81 19 67",
    )
    for i, s in enumerate(
        [
            "15 35 Q29 32 25 46 Q25 56 35 54",
            "26 22 Q40 22 37 34 Q29 46 43 46",
            "45 13 Q39 22 53 25 Q62 29 54 37",
            "66 16 Q66 25 72 30 Q79 34 75 43",
            "82 27 75 32",
            "92 48 Q78 43 81 56",
            "69 61 C56 50 81 41 67 38",
            "45 66 C41 52 50 49 60 52",
            "19 67 Q16 53 26 51",
            "34 54 34 61",
            "54 23 57 18",
            "52 49 Q44 41 48 35",
        ]
    ):
        d.line("sulcus", s, 1.85, "shade", key=f"fold{i}")
    d.line("shine", "17 44 Q11 48 15 55", 1.5, "glint")


def bacteria(d):
    d.scene["category"] = "biology"
    with d.group(50, 50, -32, scale=0.85, key="bacillus"):
        for sign in (-1, 1):
            for x in (-17, -6, 6, 17):
                d.line(
                    "pilus",
                    [(x, sign * 17), (x + 2, sign * 23), (x - 2, sign * 30)],
                    1.6,
                    "shade",
                )
            with d.group(flip=sign, key=f"pole{sign}"):
                d.line("flagellum", "33 2 Q42 1 42 10 Q42 17 49 16", 2, "ink")
                d.line("pilus", "32 -10 36 -19 43 -21", 1.65, "shade")
                d.line("pilus", "28 13 30 21 36 24", 1.65, "shade")
        d.box("capsule", "base", -36, -20, 72, 40, 20)
        d.box("cell", "water", -31, -15, 62, 30, 15)
        d.line(
            "plasmid",
            "-22 0 Q-14 -14 -6 0 C1 16 11 -10 2 -7 C-9 -4 13 17 20 -1",
            2.9,
            "accent",
            purpose="structure",
        )
        for x, y in [(-17, 9), (-6, -9), (11, 9), (17, -8), (25, 3)]:
            d.oval("granule", "shade", x, y, 2.1, purpose="accent")


def anatomical_heart(d):
    d.scene["category"] = "biology"
    for x, y in ((37, 13), (47, 9), (57, 12)):
        d.box("artery", "accent", x - 3, y, 7, 18, 1)
    d.draw("aorta", "accent", "27 39 C17 12 61 8 66 28 74 51 61 54 54 30 Q39 23 40 42")
    d.draw("vein", "base", "24 53 14 20 24 16 33 38 43 43")
    d.draw(
        "myocardium",
        "base",
        "33 34 C53 25 87 46 78 85 Q77 97 55 90 C24 80 9 57 18 45 Q21 37 33 34",
    )
    d.draw(
        "ventricle",
        "accent",
        "42 52 Q57 41 72 53 Q82 62 78 85 Q77 97 58 90 Q56 69 42 52",
    )
    d.draw(
        "pulmonary artery",
        "water",
        "23 64 Q24 39 52 34 79 20 85 29 54 46 Q53 61 40 55 Q33 53 23 64",
    )
    d.oval("opening", "shade", 82, 24.5, 4, 5)
    d.line("vessel", "32 66 Q49 58 64 74 69 85", 2.5, "cream")
    d.line("branch", "45 64 42 72 47 78", 1.7, "cream")
    d.line("branch", "61 71 64 64 69 61", 1.7, "cream")


def plant_cell(d):
    d.scene["category"] = "biology"
    d.draw(
        "wall", "leaf", "7 16 25 20 77 14 93 10 Q87 47 94 88 Q42 81 7 90 Q13 51 7 16"
    )
    d.draw("membrane", "water", "15 23 79 20 85 18 87 81 Q49 76 15 83 Q20 48 15 23")
    d.draw(
        "vacuole",
        "cream",
        "25 45 C25 24 50 38 58 36 C71 32 81 53 69 64 Q57 74 47 62 Q41 57 31 58 Q24 57 25 45",
    )
    for i, (x, y, a) in enumerate(
        [(28, 33, -14), (55, 27, -6), (77, 44, 70), (62, 73, 4), (30, 67, 12)]
    ):
        with d.group(x, y, a, key=f"chloroplast{i}"):
            d.oval("plastid", "leaf", 0, 0, 8, 4.5)
            for u in (-3, 0, 3):
                d.line("lamella", [(u, -2), (u, 2)], 1.15, "cream")
    d.oval("nucleus", "accent", 45, 51, 10)
    _orb(d, 43, 49, 5, "shade")


def spring(d):
    d.scene["category"] = "physics"
    with d.group(50, 50, 15, key="coil"):
        for y in range(-32, 23, 13):
            d.line(
                "back",
                f"-27 {y} C-27 {y - 11} 27 {y - 11} 27 {y}",
                6,
                "shade",
                purpose="structure",
                key=f"inner{y}",
            )
        for y in range(-32, 19, 13):
            d.line(
                "front",
                f"27 {y} C27 {y + 7} -27 {y + 5} -27 {y + 13}",
                6,
                "base",
                purpose="structure",
                key=f"outer{y}",
            )
        d.line("end", "27 20 C27 29 -20 28 -22 34", 6, "base", purpose="structure")
        d.oval("terminal", "accent", -22, 34, 3.5)


def pendulum(d):
    d.scene["category"] = "physics"
    d.box("beam", "base", 9, 10, 82, 9, 3)
    d.line("cord", "50 17 79 70", 2.6, "shade")
    for x, y in ((50, 28), (50, 38), (50, 48), (50, 58), (50, 68), (50, 78)):
        d.line("guide", [(x, y), (x, y + 4)], 1.4, "ink", purpose="ornament")
    for y in range(26, 65, 9):
        x = 50 - (y - 17) * 0.55
        d.line("guide", [(x, y), (x - 2.4, y + 4)], 1.5, "shade", purpose="ornament")
    _orb(d, 50, 18, 6, "gold")
    _orb(d, 79, 70, 13, "accent")
    d.oval("first position", "water", 21, 70, 12)
    d.line("arc", "26 84 Q50 96 73 84", 1.8)
    d.line("arrow", "66 83 74 84 70 91", 1.8)


def petri_dish(d):
    d.scene["category"] = "lab"
    d.draw("glass", "base", "8 43 8 58 C10 93 90 93 92 58 92 43", material="glass")
    d.oval("rim", "cream", 50, 43, 42, 28)
    d.oval("agar", "water", 50, 43, 36, 22)
    for x, y, r, role in [
        (30, 37, 7, "accent"),
        (56, 48, 8, "leaf"),
        (45, 31, 3, "secondary"),
        (64, 33, 5, "secondary"),
        (35, 53, 4, "base"),
        (73, 48, 3, "accent"),
    ]:
        _orb(d, x, y, r, role)
    d.line("gloss", "18 65 Q24 72 35 74", 2, "glint")


def virus(d):
    d.scene["category"] = "biology"
    for i in range(12):
        with d.group(50, 50, 30 * i, key=f"spike{i}"):
            d.line("stem", "0 20 0 38", 4, "base", purpose="structure")
            d.oval("protein", "blush", 0, 38, 6, 4)
    d.oval("membrane", "leaf", 50, 50, 29)
    d.oval("capsid", "base", 50, 50, 23)
    for x, y, r in ((39, 42, 5), (58, 38, 4), (52, 51, 3), (41, 59, 3), (60, 61, 5)):
        _orb(d, x, y, r, "shade")


def radiation(d):
    d.scene["category"] = "physics"
    d.oval("rim", "shade", 50, 50, 43)
    d.oval("warning", "secondary", 50, 50, 39)
    for i in range(3):
        with d.group(50, 50, i * 120, key=f"sector{i}"):
            d.draw(
                "blade",
                "ink",
                "-6 10 -17 29 Q0 39 17 29 6 10 Q0 14 -6 10",
                purpose="symbol",
            )
    d.oval("center", "ink", 50, 50, 7, purpose="symbol")


def round_flask(d):
    d.scene["category"] = "lab"
    d.draw(
        "flask",
        "water",
        "39 13 39 31 C2 44 13 92 50 92 C87 92 98 44 61 31 61 13",
        material="glass",
    )
    d.box("rim", "base", 34, 8, 32, 9, 4)
    d.draw(
        "solution", "secondary", "23 59 Q36 51 48 58 Q63 65 77 59 C77 95 23 95 23 59"
    )
    for x, y, r in [(40, 66, 3), (54, 73, 4), (64, 67, 2), (49, 46, 4), (54, 29, 2.5)]:
        d.oval("bubble", "cream", x, y, r)
    d.line("reflection", "26 50 Q31 41 40 38", 2.3, "glint")


def test_tube(d):
    d.scene["category"] = "lab"
    with d.group(50, 49, 32, key="tube"):
        d.draw(
            "glass",
            "water",
            "-14 -30 14 -30 14 31 C14 51 -14 51 -14 31",
            material="glass",
        )
        d.draw("solution", "leaf", "-10 4 Q-2 9 10 -7 10 31 C10 45 -10 45 -10 31")
        d.box("rim", "base", -19, -35, 38, 8, 3)
        for y in range(-19, 11, 7):
            d.line("scale", [(-14, y), (-7, y)], 1.5)
        _shine(d, 4, 22, 3)
        _shine(d, -4, 15, 2)
    _orb(d, 37, 14, 6, "secondary")
    _orb(d, 27, 28, 3, "leaf")


def fossil(d):
    d.scene["category"] = "biology"
    d.draw("stone", "base", "10 30 25 13 63 8 85 25 93 48 83 67 70 88 42 91 18 81 7 57")
    d.oval("shell", "cream", 49, 50, 34)
    pts = []
    for i in range(146):
        a = i * 0.1
        r = 2 + i * 0.22
        x, y = 49 + r * math.cos(a), 50 + r * math.sin(a)
        pts.append((x, y))
        if i > 36 and i % 4 == 0:
            u, v = (
                49 + (r - 10) * math.cos(a - 0.09),
                50 + (r - 10) * math.sin(a - 0.09),
            )
            d.line("rib", [(x, y), (u, v)], 1.1, "shade", purpose="ornament")
    d.line("spiral", pts, 2.6, "ink")
    d.oval("center", "secondary", 49, 50, 4)


def periodic_table(d):
    d.scene["category"] = "lab"
    d.box("frame", "base", 6, 17, 88, 69, 6)
    d.box("sheet", "cream", 10, 21, 80, 61, 4)
    for i, start in enumerate((0, 1, 2, 2, 2, 1, 1, 0)):
        for j in range(start, 5):
            role = "blush" if i < 2 else "water" if i > 4 else "secondary"
            d.box(
                "element",
                role,
                13 + i * 9.4,
                24 + j * 9.4,
                7,
                7,
                1.2,
                key=f"element{i}_{j}",
            )
    d.line("row", "32 76 68 76", 3, "base", purpose="structure")
    d.oval("nucleus", "shade", 46, 33, 3)
    for angle in (-32, 32):
        with d.group(46, 33, angle, key=f"orbit{angle}"):
            d.line(
                "ellipse",
                [
                    (11 * math.cos(i * math.pi / 18), 5 * math.sin(i * math.pi / 18))
                    for i in range(37)
                ],
                1,
            )
