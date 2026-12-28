"""Business, collaboration, and creative thinking motifs in a 100-unit frame."""

from math import cos, radians, sin

from .core import eye


def _star(d, x, y, r=4):
    with d.group(x, y, scale=r / 5):
        d.draw(
            "spark",
            "gold",
            "0 -5 Q1 -1 5 0 Q1 1 0 5 Q-1 1 -5 0 Q-1 -1 0 -5",
            purpose="accent",
        )


def _tick(d, x, y, r):
    with d.group(x, y, scale=r / 13, key="check"):
        d.oval("disc", "leaf", 0, 0, 13)
        d.line(
            "tick", "-6 0 -2 4 6 -5", 2.9, "cream", purpose="symbol", scale_width=True
        )


def handshake(d):
    d.scene["category"] = "people"
    _tick(d, 51, 21, 13)
    for a in [(-1, 33, 11), (1, 69, 11)]:
        s, x, y = a
        with d.group(x, y, flip=s):
            d.line("ray", "0 5 5 2", 1.8, "gold", purpose="ornament")
            d.line("ray", "0 11 7 12", 1.8, "gold", purpose="ornament")
    d.draw(
        "palm",
        "skin",
        "19 56 30 45 Q37 38 46 44 55 48 72 65 Q75 69 68 70 Q69 76 62 76 Q60 82 54 81 Q52 87 45 82 30 68 18 65",
    )
    d.draw(
        "hand",
        "cream",
        "80 51 69 43 Q59 38 52 41 38 51 C33 58 42 61 50 55 55 52 69 67 83 58",
    )
    for i in range(4):
        with d.group(29 + 5 * i, 66 + 4.7 * i, 39, key=f"finger{i}"):
            d.box("finger", "cream", -3.4, -6, 6.8, 12, 3.4)
    for x, y in [(68, 70), (62, 76), (54, 81)]:
        d.line("fold", [(x, y), (x - 7, y - 6)], 1.05, purpose="line")
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"cuff{side}"):
            d.draw("shirt", "cream", "10 41 17 37 36 60 28 67")
            d.draw(
                "jacket",
                "base" if side == 1 else "secondary",
                "16 36 27 28 Q43 37 44 53 33 62",
            )
            d.oval("button", "gold", 33, 51, 2.25, purpose="accent")


def _grip(d, skin="skin"):
    d.draw(
        "palm", skin, "30 84 Q32 68 26 62 23 50 29 31 66 38 65 61 Q62 70 60 74 60 84"
    )
    for i, (x, y) in enumerate(((31, 32), (40, 25), (49, 24), (58, 28))):
        with d.group(x, y, -8, key=f"finger{i}"):
            d.box("finger", skin, -4, -1, 9, 24 if i in (1, 2) else 21, 4.3)
            d.line("crease", "-1 12 2 12", 0.78, purpose="ornament")
    d.draw(
        "thumb", skin, "24 55 Q22 45 29 44 45 38 C53 36 56 46 49 49 39 53 Q47 57 45 63"
    )
    d.line("crease", "24 55 Q24 67 32 72", 1.25)
    d.box("cuff", "base", 24, 75, 42, 16, 4)
    d.oval("button", "gold", 57, 83, 3)


def flag_holder(d):
    d.scene["category"] = "people"
    with d.group(0, 9, scale=0.91, key="grip"):
        _grip(d)
    with d.group(49, 31, 26, key="flag"):
        d.box("pole", "shade", -2, -23, 4, 43, 2)
        d.oval("cap", "gold", 0, -23, 3.2)
        d.draw("flag", "accent", "1 -20 C13 -37 21 -12 36 -25 36 2 C20 14 14 -7 1 5")
        _star(d, 18, -10, 6)
    _star(d, 81, 64)
    _star(d, 70, 72, 2.8)


def rising_fist(d):
    d.scene["category"] = "people"
    d.draw(
        "bolt",
        "secondary",
        "31 63 52 40 61 47 76 26 65 23 91 9 91 38 84 32 64 64 56 58 40 73",
    )
    _grip(d)
    for x, y, u, v in [
        (32, 21, 27, 14),
        (41, 17, 40, 8),
        (50, 17, 54, 11),
        (18, 34, 11, 30),
    ]:
        d.line("ray", [(x, y), (u, v)], 2.3, "accent", purpose="ornament")


def _person(d):
    d.draw("jacket", "base", "16 92 Q15 74 35 70 50 67 65 70 Q85 74 84 92")
    d.draw("shirt", "cream", "35 70 50 92 65 70")
    d.draw("tie", "accent", "45 74 55 74 52 80 55 86 50 92 45 86 48 80")
    d.box("neck", "skin", 43, 53, 14, 22, 4)
    d.draw("lapel", "secondary", "34 69 41 67 49 90 33 81 37 77 29 75")
    d.draw("lapel", "secondary", "66 69 59 67 51 90 67 81 63 77 71 75")


def _portrait(d, x=50, y=48):
    with d.group(x, y, key="head"):
        for side in (-1, 1):
            d.oval("ear", "skin", 19 * side, 1, 4, 6)
        d.draw(
            "face",
            "skin",
            "-19 0 Q-19 -19 0 -19 Q21 -19 19 1 Q17 20 0 21 Q-17 19 -19 0",
        )
        d.draw(
            "hair",
            "shade",
            "-19 1 C-28 -11 -14 -27 -2 -23 Q18 -29 24 -17 20 -16 Q24 -6 18 0 13 -12 Q-7 -5 -14 -10",
        )
        for xx in (-8, 8):
            eye(d, xx, 0, 2.05)
        d.line("smile", "-4 8 Q0 12 5 7", 1.4, purpose="symbol")


def leader(d):
    d.scene["category"] = "people"
    _person(d)
    _portrait(d)
    with d.group(47, 26, -10, key="crown"):
        d.draw("crown", "gold", "-20 -9 -9 -3 0 -15 9 -3 20 -9 16 6 -16 6")
        for x, y in [(-20, -9), (0, -15), (20, -9)]:
            d.oval("pearl", "secondary", x, y, 2.7)
        d.draw("ruby", "accent", "0 -7 4 -2 0 2 -4 -2", purpose="accent")
        d.box("band", "secondary", -17, 4, 34, 5, 2)
    _star(d, 83, 28, 5)
    _star(d, 17, 48, 4)


def _bulb(d):
    d.draw(
        "bulb",
        "gold",
        "-10 17 C-9 5 -23 3 -22 -12 C-21 -39 21 -39 22 -12 C23 3 9 5 10 17",
    )
    d.box("cap", "shade", -10, 15, 20, 11, 3)
    d.line("thread", "-9 20 9 20", 1.6, "cream", purpose="ornament")
    d.draw(
        "filament",
        "secondary",
        "-11 -6 Q-5 -20 0 -8 Q6 -20 11 -6 Q10 0 0 4 Q-11 0 -11 -6",
    )
    d.line("wire", "-4 14 -8 -3 0 2 8 -3 4 14", 1.5)
    d.line("shine", "-15 -12 Q-15 -21 -7 -23", 2.8, "cream", purpose="accent")


def bulb_suit(d):
    d.scene["category"] = "people"
    _person(d)
    with d.group(50, 42, key="bulb"):
        _bulb(d)
    for angle in [0, 26, 53, 127, 154, 180]:
        a = radians(angle)
        d.line(
            "ray",
            [(50 + r * cos(a), 33 - r * sin(a) * 0.8) for r in (31, 39)],
            2.5,
            "secondary",
            purpose="ornament",
        )


def idea_exchange(d):
    d.scene["category"] = "people"
    _person(d)
    _portrait(d)
    d.draw("bowl", "secondary", "29 34 Q50 39 71 34 70 26 30 26")
    d.oval("rim", "cream", 50, 26, 21, 5)
    for i in [-1, 1]:
        with d.group(50, 0, flip=i):
            d.line("orbit", "4 15 Q33 1 35 21 Q37 36 25 39", 2.1, "shade")
            d.draw("arrow", "accent", "24 32 18 41 31 44", purpose="symbol")
            d.oval("idea", "gold", 10, 13, 5.3)
    d.draw("diamond", "accent", "50 19 56 25 50 31 44 25")


def heart_plant(d):
    d.scene["category"] = "people"
    d.line("stem", "52 66 Q55 46 48 30", 3.3, "leaf", purpose="structure")
    d.draw("leaf", "leaf", "53 55 Q54 35 76 40 Q73 55 53 55")
    d.draw("leaf", "water", "52 60 Q36 39 23 45 Q31 62 52 60")
    d.draw("heart", "accent", "50 39 C10 22 40 -4 50 15 C61 -5 90 22 50 39")
    d.line("shine", "35 21 Q35 16 40 15", 2, "cream", purpose="ornament")
    d.draw("soil", "shade", "31 69 Q37 58 46 62 Q61 52 74 69")
    d.draw(
        "hand",
        "skin",
        "13 68 Q22 64 31 63 57 68 C65 69 63 75 57 76 69 73 84 65 C94 61 98 69 85 76 63 88 Q49 93 26 82 15 82",
    )
    d.line("fold", "35 72 Q44 77 57 76", 1.15)
    d.box("cuff", "base", 7, 61, 15, 27, 3)
    d.oval("button", "gold", 14, 80, 2.5)
    _star(d, 17, 33, 4)
    _star(d, 81, 22, 5)


def _brain(d):
    d.draw(
        "cortex",
        "blush",
        "-28 8 Q-43 2 -34 -11 Q-36 -23 -23 -23 Q-16 -37 -5 -30 Q5 -40 16 -27 Q28 -28 28 -17 Q44 -11 36 2 Q38 16 25 17 Q19 31 7 24 0 22 -17 10",
    )
    d.draw("brainstem", "secondary", "-19 8 Q-6 -1 6 12 13 28 3 31 Q0 20 -16 19")
    d.draw(
        "lobe", "base", "-31 6 C-34 -9 -14 -13 -11 0 C2 -4 4 16 -12 18 Q-31 22 -31 6"
    )
    for crease in [
        "-19 3 Q-12 8 -16 14",
        "-23 -23 Q-24 -11 -14 -14 Q-8 -14 -10 -20",
        "-5 -30 Q1 -25 -1 -15 Q-3 -9 4 -9",
        "16 -27 Q8 -25 10 -18",
        "28 -17 Q18 -17 17 -6 Q14 2 7 -3",
        "25 17 Q29 5 17 9",
        "36 2 Q27 5 26 -3",
    ]:
        d.line("sulcus", crease, 1.6, purpose="line")


def brain_bolt(d):
    d.scene["category"] = "people"
    d.draw("bolt", "gold", "6 92 23 60 33 68 80 16 69 47 47 59 52 60")
    with d.group(49, 51, -8, scale=0.94, key="brain"):
        _brain(d)
    d.draw(
        "flash",
        "gold",
        "45 47 64 18 68 25 90 8 79 28 86 29 58 55 62 41",
        purpose="accent",
    )


def brain_search(d):
    d.scene["category"] = "people"
    with d.group(41, 40, -8, scale=0.89, key="brain"):
        _brain(d)
    with d.group(62, 60, -42, key="lens"):
        d.box("handle", "base", -5, 15, 10, 26, 4)
        d.box("cuff", "gold", -6, 19, 12, 6, 2)
        d.oval("rim", "shade", 0, 0, 21)
        d.oval("glass", "cream", 0, 0, 16, material="glass")
    d.line(
        "question", "55 54 C55 44 72 46 69 55 Q67 58 62 61 62 64", 2.8, purpose="symbol"
    )
    d.oval("dot", "ink", 62, 69, 1.8, purpose="symbol")


def sprout_mind(d):
    d.scene["category"] = "people"
    d.draw(
        "hair",
        "shade",
        "23 45 Q25 25 50 29 Q78 27 80 53 Q80 63 92 70 Q99 85 78 88 Q51 92 21 88 Q2 87 9 74 Q24 68 23 45",
    )
    d.draw("shirt", "base", "24 92 Q24 73 50 74 Q75 73 76 92")
    d.box("neck", "skin", 43, 65, 14, 16, 6)
    d.draw("face", "skin", "29 58 Q40 54 47 41 Q56 55 71 55 Q68 76 50 76 Q32 76 29 58")
    for x in (40, 60):
        eye(d, x, 58, 2.3)
    d.line("smile", "46 67 Q50 71 54 67", 1.5, purpose="symbol")
    d.line("stem", "50 34 Q50 27 57 21", 3.2, "leaf", purpose="structure")
    d.draw("leaf", "leaf", "52 28 Q55 8 76 8 Q75 28 52 28")
    d.draw("leaf", "water", "51 29 Q47 9 29 12 Q32 30 51 29")
    _star(d, 15, 34)
    _star(d, 83, 25, 5)


def stop_dominoes(d):
    d.scene["category"] = "people"
    for x, height, a in [(14, 35, 13), (32, 53, 8), (51, 69, 0)]:
        with d.group(x, 86, a, key=f"tile{x}"):
            d.box(
                "tile", "base" if x != 32 else "secondary", -7, -height, 14, height, 2
            )
            d.line("divide", [(-7, -height * 0.5), (7, -height * 0.5)], 1.2)
            for y in (-height * 0.75, -height * 0.25):
                d.oval("pip", "cream", 0, y, 2.4)
    d.draw(
        "hand",
        "skin",
        "65 81 Q68 73 65 63 Q60 55 61 48 61 19 Q64 14 68 20 70 11 Q75 6 77 13 Q79 8 83 15 85 38 Q92 29 93 36 88 59 Q88 70 84 75 84 81",
    )
    for x in [69, 77]:
        d.line("crease", [(x, 19), (x + 2, 42)], 1.3)
    d.line("thumb", "85 38 Q77 46 79 53", 1.45)
    d.box("cuff", "accent", 61, 78, 27, 14, 3)
    d.oval("button", "gold", 81, 85, 2.6)


def support_agent(d):
    d.scene["category"] = "people"
    with d.group(4, -5, scale=0.9, key="portrait"):
        _person(d)
        _portrait(d, 50, 43)
        d.line(
            "headset",
            "27 43 Q26 15 50 15 Q75 15 73 43",
            3,
            "water",
            purpose="structure",
        )
        for x in (28, 72):
            d.box("earpiece", "accent", x - 4, 36, 8, 16, 3)
        d.line("boom", "72 49 Q71 58 57 57", 1.8)
        d.oval("mic", "shade", 56, 57, 4, 2.3)
    d.box("screen", "base", 20, 57, 60, 29, 4, material="glass")
    d.box("base", "shade", 14, 84, 72, 6, 3)
    for i, h in enumerate((2.5, 5, 8, 4, 6, 2)):
        x = 35 + 6 * i
        d.line("sound", [(x, 71 - h), (x, 71 + h)], 2.6, "cream", purpose="symbol")
    d.draw(
        "bubble",
        "secondary",
        "73 12 Q73 8 77 8 89 8 Q94 8 94 13 94 23 Q94 27 89 27 80 27 74 32 74 27 Q73 27 73 23",
    )
    for y in (15, 21):
        d.line("text", [(78, y), (89, y)], 1.5, purpose="ornament")
    _star(d, 14, 40, 6)
    _star(d, 18, 25, 3)


CATALOG = {
    "handshake": (
        "握手合作",
        "people",
        "合作 信任 确认 合同 agreement partnership trust",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "flag_holder": (
        "举旗",
        "people",
        "旗帜 团队 胜利 目标 victory goal flag",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "rising_fist": (
        "奋进",
        "people",
        "拳头 增长 上升 动力 power fist growth",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "idea_exchange": (
        "思维交流",
        "ideas",
        "交换 头脑风暴 灵感 brainstorming discussion",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "heart_plant": (
        "爱心萌芽",
        "people",
        "公益 爱心 手心 慈善 care donation",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "leader": (
        "领袖",
        "people",
        "领导 皇冠 冠军 团队 crown leadership",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "brain_bolt": (
        "思维闪电",
        "ideas",
        "大脑 创意 闪电 灵感 mind lightning",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "brain_search": (
        "探索思维",
        "ideas",
        "放大镜 研究 疑问 思考 curiosity research",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "bulb_suit": (
        "灵感先生",
        "ideas",
        "灯泡 西装 创意 明灯 idea lightbulb",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "sprout_mind": (
        "成长思维",
        "ideas",
        "发芽 女孩 生长 创意 growth seedling",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "stop_dominoes": (
        "阻止连锁反应",
        "people",
        "风险 管理 控制 多米诺骨牌 domino risk",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
    "support_agent": (
        "客服专员",
        "people",
        "客服 耳机 服务 回访 技术支持 support chat hotline",
        {
            "base": "5687df",
            "secondary": "ffb64c",
            "skin": "f3be8e",
            "cream": "ffe7c1",
            "ink": "251920",
            "shade": "243958",
        },
    ),
}
