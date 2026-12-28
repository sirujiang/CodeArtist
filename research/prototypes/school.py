"""School supplies, study and art. All dimensions are in the 100-unit design square."""

CATALOG = {
    "science_book": (
        "理科课本",
        "study",
        "原子 化学 textbook physics chemistry",
        {"base": "469dd2", "secondary": "5263cd"},
    ),
    "test_stand": (
        "试管支架",
        "lab",
        "试管架 铁架台 stand clamp",
        {"base": "86def7", "accent": "fc7561"},
    ),
    "satchel": (
        "苹果书包",
        "campus",
        "双肩包 书袋 backpack school bag apple",
        {"base": "ef7054", "secondary": "ffbd33", "shade": "a33845"},
    ),
    "graduation_cap": (
        "学士帽",
        "campus",
        "毕业 典礼 流苏 mortarboard graduation",
        {"base": "354583", "secondary": "4658ae"},
    ),
    "diploma": (
        "毕业卷轴",
        "campus",
        "证书 奖状 certificate scroll",
        {"base": "ffe6ae", "secondary": "cf8758", "accent": "f65261"},
    ),
    "school_bus": (
        "校车",
        "campus",
        "巴士 公交 校园 transport",
        {"base": "ffc52f", "secondary": "ffa432", "shade": "28344c"},
    ),
    "alarm_clock": (
        "双铃闹钟",
        "study",
        "时间 起床 timer time",
        {"base": "fd6652", "secondary": "ffb029"},
    ),
    "globe": (
        "地球仪",
        "study",
        "地理 世界 地图 geography map world",
        {"base": "55bbff", "secondary": "ffb83e", "leaf": "68c882"},
    ),
    "calculator": (
        "计算器",
        "study",
        "算术 数字 数学 math numbers",
        {"base": "83cbc2", "secondary": "125893", "accent": "ff6852"},
    ),
    "chalkboard": (
        "几何黑板",
        "study",
        "三角形 讲课 教室 blackboard geometry",
        {"base": "dd9757", "shade": "175858"},
    ),
    "desk_lamp": (
        "台灯",
        "study",
        "照明 阅读 reading light",
        {"base": "49b6b2", "secondary": "087781", "accent": "ff7646"},
    ),
    "open_book": (
        "翻开的书",
        "study",
        "阅读 图书 教科书 textbook reading library",
        {"base": "4275d1", "secondary": "9aceff", "accent": "ef4149"},
    ),
    "pencil": (
        "铅笔",
        "tools",
        "写作 橡皮 文具 writing eraser",
        {"base": "ffb92e", "secondary": "f37919", "shade": "303252"},
    ),
    "scissors": (
        "剪刀",
        "tools",
        "裁剪 手工 cut craft",
        {"base": "b4dbef", "secondary": "159fa2", "accent": "ff5c47"},
    ),
    "set_square": (
        "三角尺",
        "tools",
        "制图 测量 ruler geometry",
        {"base": "ffb228", "secondary": "d87628"},
    ),
    "pen": (
        "钢笔",
        "tools",
        "墨水 书写 fountain ink nib",
        {"base": "3178df", "secondary": "f7ac35"},
    ),
    "palette": (
        "调色板",
        "art",
        "绘画 美术 颜料 paint artist",
        {"base": "ffd58f", "secondary": "d69454", "accent": "f1445a"},
    ),
    "paintbrush": (
        "画笔",
        "art",
        "毛笔 油画 笔刷 brush paint",
        {"base": "ed5c4a", "secondary": "ffb23a", "shade": "624139"},
    ),
    "magnifier": (
        "放大镜",
        "tools",
        "搜索 放大 查看 search zoom inspect",
        {"base": "58cbe0", "secondary": "29498a", "accent": "f44e4e"},
    ),
}


def satchel(d):
    d.box("carry handle", "shade", 33, 8, 34, 21, 8)
    d.box("handle opening", "cream", 39, 14, 22, 13, 4)
    d.box("pocket", "secondary", 6, 49, 88, 32, 7)
    d.box("bag", "base", 13, 21, 74, 68, 12)
    d.line(
        "stitch",
        "20 73 Q20 83 30 83 70 83 Q80 83 80 73",
        1.3,
        "cream",
        purpose="ornament",
    )
    d.draw(
        "flap",
        "accent",
        "13 33 Q13 20 25 20 75 20 Q87 20 87 33 86 44 Q84 54 50 56 Q16 54 14 44",
    )
    for x in (26, 74):
        with d.group(x, 0, key=f"strap{x}"):
            d.box("strap", "secondary", -5, 34, 10, 36, 4)
            d.box("buckle", "shade", -7, 48, 14, 12, 3)
            d.box("clasp", "gold", -4, 51, 8, 6, 1)
    d.draw("apple", "gold", "50 65 C36 58 39 80 48 78 52 78 C61 80 64 58 50 65")
    d.line("leaf", "50 65 Q49 60 55 59", 2, "leaf", purpose="accent")


def graduation_cap(d):
    d.draw("band", "shade", "20 39 80 39 80 68 Q51 87 20 68")
    d.draw("crown", "base", "20 40 78 40 78 63 Q51 76 20 65")
    d.draw("board edge", "shade", "6 35 50 21 94 35 94 40 50 59 6 40")
    d.draw("board", "secondary", "6 35 50 16 94 35 50 54")
    d.line("cord", "50 35 86 44 86 66", 2.4, "gold", purpose="symbol")
    d.oval("button", "gold", 50, 35, 5, 3)
    d.draw("tassel", "gold", "83 64 Q80 69 79 81 Q86 85 93 81 89 64")
    d.oval("knot", "accent", 86, 64, 4)
    for x in (-2, 2):
        d.line("fringe", [(86 + x, 70), (86 + 1.5 * x, 80)], 0.85, purpose="ornament")


def diploma(d):
    with d.group(50, 46, -22, key="scroll"):
        d.draw("vellum", "base", "-36 -15 34 -15 C45 -15 45 15 34 15 -36 15")
        d.oval("rim", "secondary", -34, 0, 8, 15)
        d.oval("core", "cream", -34, 0, 5, 11)
        d.line("curl", "-34 10 Q-39 1 -34 -4 Q-31 -5 -32 2", 1.45)
        d.line("paper", "-27 -7 27 -7", 2, "cream", purpose="ornament")
        d.draw("ribbon", "accent", "-7 -15 7 -15 Q13 0 7 15 -7 15 Q-2 0 -7 -15")
        d.draw("left end", "accent", "0 6 -12 33 -4 30 0 36 6 8")
        d.draw("right end", "accent", "4 5 10 35 15 28 23 31 10 5")
        d.oval("seal", "gold", 4, 6, 10)
        d.draw(
            "stamp",
            "shade",
            "4 0 6 4 10 5 7 8 8 12 4 10 0 12 1 8 -2 5 2 4",
            purpose="symbol",
        )


def school_bus(d):
    for x in (27, 74):
        with d.group(x, 70, key=f"axle{x}"):
            d.oval("tire", "ink", 0, 0, 11)
            d.oval("hub", "cream", 0, 0, 6)
            d.oval("bolt", "shade", 0, 0, 2.6)
    d.draw(
        "coach",
        "base",
        "8 65 8 33 Q8 20 19 20 65 20 Q72 20 75 30 80 45 88 47 Q93 48 93 56 93 69 86 70 Q85 58 74 58 Q62 58 61 70 40 70 Q39 58 27 58 Q15 58 14 70 8 70",
    )
    for i in range(3):
        d.box("passenger window", "water", 14 + i * 14, 28, 11, 16, 2, material="glass")
    d.draw(
        "windscreen", "water", "56 28 67 28 Q69 28 70 32 74 44 56 44", material="glass"
    )
    d.line("rail", "9 50 78 50", 2.4, "shade")
    d.box("bumper", "shade", 85, 62, 10, 6, 2)
    d.box("lamp", "cream", 86, 52, 6, 6, 2)
    d.box("tail light", "accent", 8, 54, 6, 6, 2)
    d.line("grille", "46 56 54 56", 1.5)
    d.line("grille", "46 61 54 61", 1.5)


def alarm_clock(d, hour=10, minute=9):
    for side in (-1, 1):
        with d.group(50, 53, flip=side, key=f"bell{side}"):
            d.line("foot", "18 23 25 36", 5, "shade", purpose="structure")
            d.line("stem", "19 -25 29 -36", 4, "shade", purpose="structure")
            d.draw("bell", "secondary", "9 -33 C19 -55 49 -35 37 -14 9 -33")
    d.box("stop", "shade", 43, 8, 14, 10, 3)
    d.oval("body", "base", 50, 53, 35)
    d.oval("dial", "cream", 50, 53, 29)
    for angle in range(0, 360, 30):
        with d.group(50, 53, angle):
            d.line(
                "tick",
                [(0, -25), (0, -20 if angle % 90 == 0 else -23)],
                1.7,
                purpose="ornament",
            )
    for key, angle, length in [
        ("short", (hour + minute / 60) * 30, 14),
        ("long", minute * 6, 20),
    ]:
        with d.group(50, 53, angle, key=key):
            d.line("hand", [(0, 1), (0, -length)], 3.2, purpose="symbol")
    d.oval("pin", "accent", 50, 53, 3.5)


def globe(d):
    d.box("stand", "shade", 46, 74, 8, 14, 2)
    d.draw("foot", "secondary", "23 92 Q23 84 38 84 62 84 Q77 84 77 92")
    with d.group(48, 43, 24, key="planet"):
        d.line(
            "meridian", "0 -37 C51 -37 51 37 0 37", 4, "secondary", purpose="structure"
        )
        d.line("axis", "0 -39 0 39", 3.5, "shade", purpose="structure")
        d.oval("sea", "base", 0, 0, 31)
        d.draw(
            "west",
            "leaf",
            "-29 -8 Q-25 -22 -12 -27 -4 -25 -8 -17 0 -14 -9 -9 -11 -3 -18 1 -21 -6",
        )
        d.draw("south", "leaf", "-18 0 -6 0 0 7 -5 13 -6 23 Q-15 18 -15 10 -20 7")
        d.draw(
            "east",
            "leaf",
            "3 -16 15 -23 Q27 -15 29 -6 21 -7 17 1 13 -3 6 0 11 5 18 5 Q16 14 8 18 4 10 -2 6 0 -4 7 -9",
        )
        d.oval("isle", "leaf", 20, 15, 3, 2)


def calculator(d):
    with d.group(50, 50, -10, scale=0.94, key="case"):
        d.box("back", "shade", -32, -40, 64, 82, 8)
        d.box("case", "base", -32, -43, 64, 80, 8)
        d.box("display", "cream", -25, -35, 50, 19, 4, material="glass")
        for x in (5, 16):
            d.line(
                "zero",
                [(x - 3, -30), (x + 3, -30), (x + 3, -21), (x - 3, -21), (x - 3, -30)],
                1.65,
                purpose="symbol",
            )
        d.oval("dot", "ink", -3, -21, 1.2)
        for i in range(3):
            for j in range(3):
                d.box(
                    "key",
                    "cream" if i else "secondary",
                    -25 + 13 * j,
                    -9 + 14 * i,
                    10,
                    10,
                    2,
                    key=f"key-{i}-{j}",
                )
        d.box("plus", "accent", 15, -9, 11, 24, 3)
        d.line("cross", "17 3 24 3", 1.5, "cream", purpose="symbol")
        d.line("cross", "20.5 0 20.5 6", 1.5, "cream", purpose="symbol")
        d.box("enter", "gold", 15, 19, 11, 10, 3)


def chalkboard(d):
    for sign in (-1, 1):
        with d.group(50, 0, flip=sign):
            d.line("leg", "23 59 29 88", 5, "secondary", purpose="structure")
    d.box("frame", "base", 7, 12, 86, 61, 5)
    d.box("slate", "shade", 13, 18, 74, 48, 2)
    d.line("triangle", "23 56 23 28 52 56 23 56", 2.5, "cream", purpose="symbol")
    d.line("angle", "23 49 30 49 30 56", 1.3, "cream", purpose="symbol")
    d.oval("circle", "water", 68, 39, 11)
    d.line("radius", "68 39 77 33", 2, purpose="symbol")
    d.box("ledge", "secondary", 6, 69, 88, 6, 2)
    d.box("eraser", "accent", 61, 62, 16, 7, 1)
    d.box("chalk", "cream", 40, 65, 11, 4, 1)


def desk_lamp(d):
    d.oval("base", "shade", 34, 85, 27, 7)
    d.oval("foot", "base", 34, 81, 26, 7)
    d.box("switch", "accent", 42, 75, 8, 6, 2)
    d.line("arm", "29 79 19 41 55 19", 7, "secondary", purpose="structure")
    d.oval("joint", "base", 19, 41, 8)
    d.oval("screw", "ink", 19, 41, 3)
    with d.group(65, 32, -36, key="hood"):
        d.box("socket", "shade", -8, -24, 16, 16, 4)
        d.oval("bulb", "gold", 0, 12, 11)
        d.draw(
            "shade", "base", "-25 12 Q-20 6 -16 -5 Q-9 -19 0 -17 Q13 -18 17 -4 25 12"
        )
        d.box("rim", "secondary", -26, 10, 52, 5, 2)
        d.line("shine", "-10 -4 -13 3", 2, "glint", purpose="ornament")
    for x, y in [(66, 57), (77, 57), (85, 51)]:
        d.line(
            "ray",
            [(x, y), (x + (x - 63) * 0.26, y + 7 - (x - 63) * 0.14)],
            2.7,
            "gold",
            purpose="accent",
        )


def open_book(d):
    d.draw(
        "cover", "base", "6 25 Q27 17 50 29 Q73 17 94 25 94 82 Q71 76 50 87 Q28 76 6 82"
    )
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"page{side}"):
            d.draw("stack", "secondary", "0 32 Q19 18 40 24 40 76 Q20 72 0 81")
            d.draw("page", "cream", "0 27 Q16 15 37 20 37 70 Q19 66 0 78")
            for i in range(4):
                with d.group(0, 8 * i):
                    d.line(
                        "text", "7 35 Q19 29 30 30", 1.5, "shade", purpose="ornament"
                    )
    d.line("spine", "50 28 50 77", 1.2, "shade", purpose="structure")
    d.draw("bookmark", "accent", "23 19 Q29 18 34 20 34 48 28 43 23 48")


def pencil(d):
    with d.group(50, 50, 42):
        d.box("eraser", "blush", -13, -46, 26, 18, 6)
        d.draw("wood", "skin", "-13 19 13 19 2 47 Q0 51 -2 47")
        d.draw(
            "barrel",
            "base",
            "-13 -31 13 -31 13 25 Q7 19 4 25 Q0 20 -5 25 Q-9 21 -13 25",
        )
        d.draw("facet", "secondary", "4 -29 13 -29 13 25 Q9 20 4 25")
        d.line("highlight", "-7 -17 -7 14", 2.5, "glint", purpose="ornament")
        d.box("ferrule", "shade", -14, -33, 28, 11, 2)
        d.line("ridge", "-12 -28 12 -28", 1.5, "cream", purpose="ornament")
        d.draw("lead", "ink", "-5 39 Q0 37 5 39 2 47 Q0 51 -2 47", purpose="symbol")


def scissors(d):
    for s in (-1, 1):
        with d.group(50, 51, flip=s, key=f"blade{s}"):
            d.draw(
                "blade",
                "base",
                "-20 -39 Q-16 -46 -10 -32 8 -3 3 8 -5 3 Q-19 -25 -20 -39",
            )
            d.draw("handle", "secondary" if s < 0 else "accent", "0 4 5 -2 27 17 14 20")
            d.oval("grip", "secondary" if s < 0 else "accent", 22, 24, 15, 16)
            d.oval("hole", "cream", 22, 24, 8, 9)
    d.oval("joint", "shade", 50, 51, 7)
    d.oval("pin", "gold", 50, 51, 3)


def set_square(d):
    d.draw("back", "secondary", "10 13 89 84 89 90 10 90")
    d.draw("ruler", "base", "10 13 Q10 9 13 12 87 81 Q90 84 86 84 10 84")
    d.draw("opening", "cream", "27 44 55 70 27 70")
    d.line("rim", "27 44 55 70 27 70 27 44", 1.3, "ink", purpose="symbol")
    for i in range(1, 10):
        y = 12 + 7 * i
        d.line(
            "side tick",
            [(11, y), (19 if i % 2 == 0 else 15, y)],
            1.1,
            purpose="ornament",
        )
    for i in range(1, 10):
        x = 14 + 7 * i
        d.line(
            "tick", [(x, 83), (x, 75 if i % 2 == 0 else 79)], 1.1, purpose="ornament"
        )


def pen(d):
    with d.group(50, 50, 43):
        d.box("barrel", "base", -10, -45, 20, 66, 8)
        d.box("cap", "shade", -12, -47, 24, 33, 6)
        d.box("band", "gold", -12, -20, 24, 6, 1)
        d.line("clip", "-8 -39 -4 -39 -4 -24", 2.8, "gold", purpose="symbol")
        d.box("grip", "secondary", -10, 10, 20, 10, 2)
        d.draw("nib", "gold", "-8 20 8 20 11 35 0 50 -11 35")
        d.oval("vent", "ink", 0, 30, 2.7)
        d.line("split", "0 31 0 48", 1.5, purpose="symbol")


def palette(d):
    d.draw(
        "wood",
        "secondary",
        "20 28 C-8 56 15 92 41 90 C65 89 40 65 65 65 C107 65 91 26 73 19 Q41 4 20 28",
    )
    d.draw(
        "tray",
        "base",
        "20 23 C-8 51 15 87 41 85 C65 84 40 60 65 60 C107 60 91 21 73 14 Q41 1 20 23",
    )
    d.oval("hole", "cream", 40, 57, 7, 9)
    for x, y, c in [
        (28, 68, "accent"),
        (22, 46, "gold"),
        (34, 27, "leaf"),
        (56, 22, "water"),
        (76, 39, "shade"),
    ]:
        with d.group(x, y, key=f"paint-{c}"):
            d.draw(
                "paint",
                c,
                "-8 2 Q-7 -5 1 -8 C9 -10 10 4 5 7 Q-8 11 -8 2",
                purpose="accent",
            )
            d.oval("glint", "glint", -2, -2, 2, 1.6, purpose="ornament")


def paintbrush(d):
    with d.group(50, 50, -44):
        d.draw("handle", "base", "-8 -2 8 -2 Q8 15 3 45 Q0 53 -3 45 Q-8 15 -8 -2")
        d.draw(
            "bristles",
            "shade",
            "-11 -12 Q-21 -24 -8 -36 Q0 -43 -1 -51 C23 -33 16 -18 11 -12",
        )
        d.draw(
            "pigment",
            "water",
            "-15 -24 Q-15 -30 -8 -36 Q0 -43 -1 -51 Q13 -40 15 -29 Q9 -32 7 -24 Q4 -19 1 -26 Q-2 -32 -6 -26 Q-9 -22 -15 -24",
        )
        d.box("ferrule", "secondary", -11, -16, 22, 17, 2)
        for y in (-11, -5):
            d.line("band", [(-10, y), (10, y)], 1.5, purpose="ornament")
        d.line("gloss", "-3 6 -1 26", 1.4, "glint", purpose="ornament")


def magnifier(d):
    with d.group(40, 39, -44):
        d.box("stem", "secondary", -6, 24, 12, 19, 3)
        d.box("grip", "accent", -9, 35, 18, 34, 6)
        d.box("collar", "gold", -9, 36, 18, 7, 2)
        d.oval("rim", "shade", 0, 0, 32)
        d.oval("lens", "base", 0, 0, 26, material="glass")
        d.line("reflection", "-17 0 Q-17 -15 0 -17", 3.7, "glint", purpose="accent")
        d.oval("spark", "glint", 7, -15, 2.4)


def science_book(d):
    d.draw(
        "binding",
        "secondary",
        "8 19 Q33 13 50 23 69 12 92 19 92 82 Q67 76 50 87 30 76 8 82",
    )
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"leaf{side}"):
            d.draw("paper", "cream", "0 24 Q21 12 39 17 39 74 Q21 70 0 82")
            for y in (62, 68):
                d.line(
                    "writing",
                    [(7, y + 2), (17, y - 1), (32, y - 1)],
                    1.6,
                    "shade",
                    purpose="ornament",
                )
    d.line("fold", "50 24 50 81", 1.8, "shade")
    with d.group(30, 41, key="atom"):
        for a in (0, 60, 120):
            with d.group(angle=a):
                d.line(
                    "orbit",
                    "0 -16 C9 -16 9 16 0 16 C-9 16 -9 -16 0 -16",
                    1.23,
                    purpose="symbol",
                )
        d.oval("nucleus", "accent", 0, 0, 4)
    d.draw("flask", "water", "66 27 74 27 74 38 84 54 56 54 66 38")
    d.draw("liquid", "secondary", "64 44 76 44 82 53 58 53")
    d.line("rim", "64 27 76 27", 2.45)
    d.oval("bubble", "glint", 70, 48, 2)


def test_stand(d):
    d.box("stand", "secondary", 9, 84, 83, 8, 3)
    d.box("rod", "shade", 73, 9, 6, 77, 2)
    d.box("test tube", "base", 26, 16, 26, 63, 12, material="glass")
    d.draw(
        "liquid", "accent", "30 46 Q34 42 39 46 Q44 50 48 46 48 66 C48 78 30 78 30 66"
    )
    d.oval("bubble", "cream", 36, 56, 2.5)
    d.oval("bubble", "cream", 42, 64, 3.1)
    d.box("rim", "secondary", 22, 14, 34, 8, 4)
    d.box("bar", "shade", 43, 31, 45, 5, 2)
    d.box("sleeve", "gold", 23, 28, 32, 11, 4)
    d.oval("fastener", "accent", 76, 33, 7)
    d.line("slot", "74 35 78 31", 1.75)
    d.line("shine", "31 23 31 27", 1.7, "glint", purpose="ornament")
