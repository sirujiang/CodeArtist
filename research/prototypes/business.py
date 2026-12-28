"""Business, payment and achievement symbols. All marks are drawn paths."""

from math import cos, radians, sin


def _colors(base, secondary, accent):
    return {
        "base": base,
        "secondary": secondary,
        "accent": accent,
        "ink": "222440",
        "gold": "ffb626",
        "cream": "fff0ba",
        "shade": "2c376c",
        "skin": "ffd1a0",
        "leaf": "2eb17e",
    }


CATALOG = {
    "coin_hourglass": (
        "时间价值",
        "finance",
        "沙漏 倒计时 金币 时效 时间 time value timer sand clock",
        _colors("66cabe", "207970", "f68841"),
    ),
    "insurance": (
        "财富保障",
        "finance",
        "保险 雨伞 风控 风险 防护 umbrella protection risk cover",
        _colors("ff8378", "ca3c59", "39aacc"),
    ),
    "mobile_payment": (
        "手机支付",
        "finance",
        "转账 付款 交易 成功 钱包 phone pay transaction cashless",
        _colors("837be8", "5543af", "3bc899"),
    ),
    "deposit": (
        "投币储蓄",
        "finance",
        "存款 存钱 储蓄罐 储钱罐 猪 savings piggy bank money",
        _colors("ff9dba", "ef5572", "d62c63"),
    ),
    "money_tree": (
        "摇钱树",
        "finance",
        "投资 回报 盈利 花盆 萌芽 investment returns sprout plant",
        _colors("ed8046", "cb503f", "50bd83"),
    ),
    "money_bag": (
        "钱袋滑板",
        "finance",
        "快赚 现金 钱袋子 流转 cash sack skateboard transfer",
        _colors("f9bf65", "209785", "e95b55"),
    ),
    "crown_coin": (
        "财富之冠",
        "finance",
        "皇冠 金币 会员 尊享 金牌 crown VIP premium rich",
        _colors("715de1", "f4aa38", "e54265"),
    ),
    "coin_hands": (
        "捧起金币",
        "finance",
        "双手 理财 募资 托管 捐款 donation hands support funding",
        _colors("60b1ce", "355eaf", "eb653a"),
    ),
    "tax_puzzle": (
        "税务拼图",
        "finance",
        "百分比 预算 税率 拼块 拼图 比例 taxation percentage budget pieces",
        _colors("54bfb0", "5661bd", "f78441"),
    ),
    "strategy": (
        "商业策略",
        "growth",
        "国际象棋 骑士 马 战略 决策 博弈 chess knight tactics",
        _colors("6c8ce4", "334ba6", "f06551"),
    ),
    "marketing": (
        "营销推广",
        "growth",
        "扩音器 喇叭 广告 获客 传播 megaphone campaign promotion",
        _colors("f26454", "c63e58", "337ac9"),
    ),
    "growth_chart": (
        "营收增长",
        "growth",
        "业绩 盈利 上涨 柱状图 趋势 箭头 revenue growth bars profit",
        _colors("4fb9c4", "375baf", "ef7343"),
    ),
    "trophy": (
        "冠军奖杯",
        "growth",
        "获胜 比赛 荣誉 奖励 winner prize championship cup",
        _colors("f5a138", "7043b4", "e74c45"),
    ),
    "target": (
        "命中目标",
        "growth",
        "飞镖 靶心 目标 业绩 精准 靶子 bullseye dart goal aim",
        _colors("ec5358", "c23a55", "3c79d4"),
    ),
    "pie_chart": (
        "占比分析",
        "growth",
        "饼图 统计 占比 数据 分析 份额 analytics statistics shares",
        _colors("48b7c7", "4a51b9", "f76d4b"),
    ),
    "medal": (
        "荣誉勋章",
        "growth",
        "奖章 金牌 奖牌 奖励 认证 成就 achievement award honor badge",
        _colors("5483df", "3b47a8", "fa5858"),
    ),
}


def _start(d):
    d.scene["category"] = "business"


def _coin(d, x, y, r, key, angle=0):
    with d.group(x, y, angle, scale=r / 10, key=key):
        d.oval("edge", "gold", 0, 0, 10)
        d.oval("mint", "cream", 0, 0, 7.72, material="inlay")
        d.line(
            "currency",
            "2.8 -3 Q1 -4 -1 -3.7 C-4.4 -3 -3.2 -0.3 0 0 C4 0.6 4.4 3.9 0 3.9 Q-2 4 -3 3",
            1.34,
            "ink",
            purpose="symbol",
            scale_width=True,
        )
        d.line("stem", "0 -5.5 0 5.5", 0.95, "ink", purpose="line", scale_width=True)


def _star(d, x, y, r, key, role="gold"):
    with d.group(x, y, scale=r / 10, key=key):
        d.draw(
            "sparkle",
            role,
            "0 -10 Q2 -2 9 0 Q2 2 0 10 Q-2 2 -9 0 Q-2 -2 0 -10",
            purpose="accent",
        )


def _five(d, x, y, r, role):
    points = []
    for i in range(10):
        a = radians(36 * i - 90)
        v = r if i % 2 == 0 else r * 0.49
        points.append((x + v * cos(a), y + v * sin(a)))
    d.draw("star", role, points, material="mark")


def _pct(d, x, y, r):
    with d.group(x, y, scale=r, key="percent"):
        d.line("slash", "-6 7 6 -7", 2.4, "ink", purpose="symbol", scale_width=True)
        for i in (-1, 1):
            d.oval("dot", "ink", 5 * i, 5 * i, 2.3, purpose="symbol")


def coin_hourglass(d):
    _start(d)
    with d.group(50, 50, -14, key="frame"):
        d.draw(
            "glass",
            "water",
            "-24 -31 24 -31 C24 -4 6 -9 6 0 C6 9 24 5 24 31 -24 31 C-24 6 -6 9 -6 0 C-6 -9 -24 -4 -24 -31",
            material="glass",
        )
        d.draw(
            "sand",
            "gold",
            "-19 -19 Q-8 -16 2 -18 Q12 -20 19 -18 Q18 -13 6 -8 Q0 -5 1 0 -1 0 Q-1 -5 -8 -8 Q-17 -12 -19 -19",
        )
        d.line("stream", "0 0 0 16", 1.75, "accent", purpose="structure")
        d.draw(
            "pile", "gold", "-21 30 Q-22 23 -11 19 Q-5 17 0 13 Q7 18 14 20 Q22 23 21 30"
        )
        for s in (-1, 1):
            d.box("frame", "base", -30, 34 * s - 5, 60, 10, 4, key=f"base{s}")
            d.line(
                "rim",
                [(-21, 34 * s), (21, 34 * s)],
                1.35,
                "cream",
                purpose="ornament",
                key=f"rim{s}",
            )
        d.line(
            "reflection", "-18 -10 Q-14 -6 -10 -5", 1.65, "cream", purpose="ornament"
        )
    _coin(d, 70, 73, 17, "coin", 12)
    _star(d, 77, 22, 6, "gleam")


def insurance(d):
    _start(d)
    with d.group(50, 43, -10, key="umbrella"):
        d.line("rod", "0 -29 0 33", 3.1, "shade", purpose="structure")
        d.line(
            "hook", "0 24 0 37 C0 49 17 48 17 36", 5.3, "secondary", purpose="structure"
        )
        d.draw(
            "canopy",
            "base",
            "-40 7 C-40 -36 40 -36 40 7 Q32 -1 20 7 Q11 -2 0 7 Q-10 -2 -20 7 Q-29 -1 -40 7",
        )
        d.draw(
            "panel",
            "secondary",
            "-20 7 Q-18 -17 0 -25 Q18 -17 20 7 Q11 -2 0 7 Q-10 -2 -20 7",
        )
        d.line("seam", "0 -22 0 5", 1.5, "cream", purpose="ornament")
        d.oval("cap", "gold", 0, -25, 3.2)
    _coin(d, 26, 72, 16, "protected")
    for i, (x, y) in enumerate([(14, 25), (25, 16), (69, 12), (83, 19)]):
        d.draw(
            "drop",
            "water",
            [
                (x, y - 5),
                (x + 2.6, y),
                (x + 2, y + 2),
                (x, y + 2.8),
                (x - 2, y + 2),
                (x - 2.6, y),
            ],
            key=f"rain{i}",
            purpose="accent",
        )


def mobile_payment(d):
    _start(d)
    with d.group(44, 48, -9, key="phone"):
        d.box("case", "secondary", -26, -38, 52, 76, 9)
        d.box("screen", "cream", -22, -34, 44, 65, 6, material="glass")
        d.box("speaker", "shade", -9, -36, 18, 5, 2.5)
        d.oval("indicator", "accent", 0, -12, 13)
        d.line("check", "-7 -12 -2 -7 7 -17", 3.2, "ink", purpose="symbol")
        d.line("title", "-13 7 13 7", 1.3, "ink", purpose="ornament")
        d.line("title", "-13 12 4 12", 1.3, "ink", purpose="ornament")
        d.box("button", "base", -14, 18, 28, 8, 4)
    _coin(d, 73, 75, 16, "coin", 9)
    _star(d, 80, 31, 6, "star")
    _star(d, 87, 43, 3.6, "spark", "base")


def deposit(d):
    _start(d)
    for s in (-1, 1):
        with d.group(49 + s * 18, 82, flip=s, key=f"foot{s}"):
            d.box("leg", "secondary", -7, -10, 14, 17, 4)
    d.line(
        "curl",
        "78 52 C94 54 96 39 87 41 C79 45 89 56 93 37",
        2.4,
        "secondary",
        purpose="line",
    )
    d.draw(
        "bank",
        "base",
        "20 49 Q28 33 54 34 C72 35 84 44 83 57 Q82 82 53 83 Q26 84 18 68 12 67 Q7 66 7 61 7 56 Q7 52 13 51",
    )
    d.draw("ear", "secondary", "24 45 Q17 24 29 30 40 38 36 45")
    d.oval("snout", "blush", 14, 60, 7, 9)
    d.oval("nostril", "ink", 12, 60, 1.6, 3, purpose="symbol")
    d.oval("eye", "ink", 29, 53, 2.6, 3.1, purpose="symbol")
    d.line("smile", "22 64 Q26 70 32 64", 1.9, purpose="symbol")
    d.line("slot", "43 40 67 40", 3.1, "shade", purpose="line")
    _coin(d, 55, 20, 12, "saving", -12)
    _star(d, 63, 61, 10, "side")
    _star(d, 78, 18, 5, "spark")


def money_tree(d):
    _start(d)
    d.line("trunk", "50 68 50 26", 3.4, "shade", purpose="structure")
    d.line(
        "branch", "25 46 Q45 43 50 59 Q57 40 76 37", 2.9, "shade", purpose="structure"
    )
    d.draw("leaf", "leaf", "49 43 Q27 43 28 25 Q44 23 49 43")
    d.draw("leaf", "leaf", "53 61 Q59 46 76 50 Q68 66 53 61")
    d.draw("leaf", "leaf", "47 60 Q34 48 25 58 Q39 68 47 60")
    _coin(d, 51, 20, 12.4, "top")
    _coin(d, 19, 43, 11, "left", -16)
    _coin(d, 79, 31, 12, "right", 16)
    d.draw("pot", "base", "26 66 74 66 69 86 Q68 92 62 92 38 92 Q32 92 31 86")
    d.box("rim", "secondary", 23, 62, 54, 10, 4)
    for x in (41, 59):
        d.oval("eye", "ink", x, 79, 2, 2.5, purpose="symbol")
    d.line("smile", "46 81 Q50 87 54 81", 1.8, purpose="symbol")


def money_bag(d):
    _start(d)
    with d.group(52, 76, -8, key="skate"):
        for i in (-1, 1):
            d.oval("wheel", "shade", i * 21, 7.6, 5.8)
            d.oval("hub", "cream", i * 21, 7.6, 2.45)
        d.draw(
            "board",
            "secondary",
            "-40 -6 Q-35 -3 -29 -3 29 -3 Q35 -3 40 -7 Q41 2 30 4 -30 4 Q-40 3 -40 -6",
        )
    with d.group(49, 43, 9, key="sack"):
        d.draw(
            "sack",
            "base",
            "-12 -15 Q-12 -11 -23 0 C-39 22 -20 35 0 32 Q32 30 31 15 Q31 1 13 -14 15 -24 Q21 -33 13 -32 5 -28 Q1 -37 -7 -32 -19 -32 Q-23 -30 -16 -24",
        )
        d.box("tie", "accent", -15, -21, 30, 6, 3)
        d.line("cord", "12 -18 Q25 -23 28 -12", 2.6, "accent", purpose="structure")
        d.line("crease", "-6 -14 -10 -8", 1.4, purpose="ornament")
        _coin(d, 2, 10, 15, "badge", -9)
    d.line("speed", "8 56 16 55", 1.9, "secondary", purpose="accent")
    d.line("speed", "9 63 16 62", 1.9, "secondary", purpose="accent")


def crown_coin(d):
    _start(d)
    _coin(d, 53, 62, 31, "coin", 9)
    with d.group(44, 24, -10, key="crown"):
        d.draw("crown", "base", "-23 13 -28 -10 -12 0 0 -13 12 0 28 -10 23 13")
        d.box("band", "gold", -24, 9, 48, 8, 3)
        d.draw("jewel", "accent", "0 -5 6 1 0 7 -6 1")
        for i, (x, y) in enumerate([(-27, -9), (0, -13), (27, -9)]):
            d.oval("pearl", "gold", x, y, 3, key=f"pearl{i}")
    _star(d, 85, 26, 6, "gleam", "accent")
    _star(d, 12, 55, 5, "glint", "base")


def coin_hands(d):
    _start(d)
    _coin(d, 50, 35, 25, "funds")
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"palm{s}"):
            d.draw(
                "hand",
                "water",
                "3 78 Q0 66 11 60 22 52 C26 49 30 53 27 57 19 64 Q27 60 30 53 34 34 C35 29 41 30 41 36 40 58 Q40 66 29 74 24 82",
            )
            d.line("crease", "17 65 23 61", 1.3, purpose="ornament")
            d.draw("cuff", "base", "1 74 26 77 26 91 0 88")
            d.oval("button", "gold", 7, 81, 2)
            d.line("spark", "30 21 36 15", 2.4, "accent", purpose="accent")


def tax_puzzle(d):
    _start(d)
    d.draw(
        "piece",
        "water",
        "53 16 90 16 90 51 78 51 C83 64 60 64 65 51 53 51 53 40 C40 45 40 22 53 27",
    )
    d.draw(
        "piece",
        "leaf",
        "12 53 24 53 C18 40 42 40 36 53 49 53 49 65 C62 60 62 82 49 77 49 89 12 89",
    )
    d.draw(
        "piece",
        "gold",
        "52 54 62 54 C60 68 83 68 81 54 90 54 90 89 52 89 52 80 C65 82 65 60 52 62",
    )
    with d.group(74, 75, key="tax"):
        _pct(d, 0, 0, 1)
    with d.group(23, 23, -8, key="floating"):
        d.draw(
            "puzzle",
            "accent",
            "-15 -15 15 -15 15 -5 C2 -12 2 12 15 5 15 15 5 15 C11 2 -11 2 -5 15 -15 15",
        )
    _star(d, 47, 10, 4.4, "spark", "accent")


def strategy(d):
    _start(d)
    d.draw("mane", "shade", "42 15 Q21 19 13 47 21 44 14 58 24 56 18 71 39 65 53 26")
    d.draw(
        "knight",
        "base",
        "20 71 C34 58 31 39 33 34 Q16 35 22 26 30 18 34 8 42 15 Q52 13 58 22 75 35 Q80 43 73 49 68 53 Q65 56 59 52 46 43 Q42 52 56 64 63 70",
    )
    d.oval("eye", "ink", 49, 28, 2.5, 2.8, purpose="symbol")
    d.oval("nostril", "ink", 69, 42, 1.9, purpose="symbol")
    d.line("jaw", "47 43 Q42 43 39 39", 1.7, purpose="line")
    d.draw("base", "secondary", "19 69 60 69 67 83 12 83")
    d.box("cap", "base", 16, 67, 47, 7, 3)
    d.box("plinth", "shade", 9, 80, 62, 9, 4)
    _coin(d, 73, 75, 17, "coin", 12)
    _star(d, 75, 17, 6, "spark")


def marketing(d):
    _start(d)
    with d.group(44, 45, -16, key="horn"):
        d.draw("handle", "shade", "-19 8 -5 8 -2 28 Q0 34 -4 34 -14 34")
        d.box("motor", "secondary", -34, -12, 20, 24, 7)
        d.draw("trumpet", "base", "-19 -13 Q3 -13 26 -28 26 27 Q4 14 -19 13")
        d.line("highlight", "-13 -8 Q0 -8 13 -14", 2, "cream", purpose="ornament")
        d.box("collar", "gold", -23, -14, 8, 28, 4)
        d.oval("rim", "accent", 26, 0, 12, 29)
        d.oval("speaker", "cream", 28, 0, 8, 23)
        d.oval("cone", "shade", 26, 0, 5, 9)
    _coin(d, 78, 82, 10.8, "coin", 10)
    _coin(d, 56, 83, 8.0, "bonus", -15)
    d.line("wave", "83 25 90 19", 2, "accent", purpose="accent")
    d.line("wave", "85 35 93 34", 2, "accent", purpose="accent")


def growth_chart(d):
    _start(d)
    d.box("column", "secondary", 11, 63, 19, 24, 3)
    d.box("bar", "base", 35, 49, 19, 38, 3)
    d.draw("arrow", "accent", "61 87 61 32 52 32 73 8 93 32 84 32 84 87")
    d.line("baseline", "9 88 91 88", 3.4, "shade", purpose="structure")
    for j in range(3):
        y = 58 + j * 8
        d.line(
            "tick", [(68, y), (77, y)], 1.6, "cream", key=f"tick{j}", purpose="ornament"
        )
    _coin(d, 29, 27, 18, "revenue", -10)
    _star(d, 48, 12, 4, "spark", "base")


def trophy(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"handle{s}"):
            d.draw(
                "handle",
                "secondary",
                "23 23 41 23 Q46 51 12 58 13 50 Q33 44 34 30 23 30",
            )
    d.draw(
        "stem", "base", "44 51 56 51 55 61 Q55 72 68 74 68 77 32 77 32 74 Q45 72 45 61"
    )
    d.draw("bowl", "gold", "24 19 76 19 Q76 60 50 60 Q24 60 24 19")
    d.box("lip", "base", 20, 14, 60, 9, 4.4)
    _five(d, 50, 39, 14, "accent")
    d.line("glint", "31 29 Q32 38 35 43", 2.1, "cream", purpose="ornament")
    d.box("plinth", "shade", 25, 75, 50, 14, 3)
    d.box("plaque", "cream", 36, 78, 28, 8, 1.5)
    _star(d, 11, 13, 5, "star")
    _star(d, 85, 59, 6.5, "flash", "accent")


def target(d):
    _start(d)
    d.oval("depth", "secondary", 44, 57, 36)
    for i, (r, role) in enumerate(
        [(36, "base"), (29, "cream"), (21, "accent"), (14, "cream"), (7, "accent")]
    ):
        d.oval("ring", role, 46, 53, r, key=f"ring{i}")
    d.line("dart", "46 53 82 17", 4, "shade", purpose="line")
    d.draw("feather", "gold", "67 30 66 19 80 6 82 18 94 20 80 33")
    d.line("shaft", "67 32 82 17", 2.2, purpose="symbol")
    _star(d, 13, 19, 6, "gleam", "gold")


def pie_chart(d):
    _start(d)

    def sector(key, cx, cy, r, a, b, role):
        arc = [
            (cx + r * cos(t), cy + r * sin(t))
            for t in (radians(a + (b - a) * i / 56) for i in range(57))
        ]
        d.draw("slice", role, [(cx, cy), *arc], key=key)

    sector("income", 46, 47, 37, 144, 270, "base")
    sector("capital", 54, 47, 37, 270, 375, "accent")
    sector("cost", 48, 55, 36, 15, 144, "secondary")
    with d.group(30, 40, -12, key="share"):
        _pct(d, 0, 0, 0.97)
    d.line("detail", "65 68 Q57 78 43 80", 2.1, "cream", purpose="ornament")
    _coin(d, 73, 33, 12, "coin", 7)


def medal(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"ribbon{s}"):
            d.draw("strap", "base" if s > 0 else "secondary", "-11 42 9 8 36 8 12 48")
            d.line("stripe", "6 40 25 9", 3.4, "cream", purpose="structure")
    d.box("link", "accent", 37, 31, 26, 14, 6)
    d.oval("rim", "gold", 50, 63, 29)
    d.oval("face", "cream", 50, 63, 23)
    _five(d, 50, 63, 18, "accent")
    _star(d, 17, 51, 7, "spark", "gold")
    _star(d, 84, 76, 6, "shine", "base")
