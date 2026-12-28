"""Planning, collaboration and software authoring."""

import math

_MINT = {"base": "45beb4", "secondary": "188692", "accent": "fa615c", "shade": "123457"}
_SKY = {"base": "68adff", "secondary": "337ded", "shade": "1a3971", "accent": "fa673a"}
_INK = {"base": "a091ed", "secondary": "745bd2", "shade": "31205e", "accent": "ed4371"}
_GOLD = {"base": "ffb74b", "secondary": "f68542", "shade": "313659", "accent": "f14d50"}

CATALOG = {
    "lightbulb": ("灵感灯泡", "office", "想法 创意 点子 电灯 idea light bulb", _GOLD),
    "clipboard": (
        "任务清单",
        "office",
        "核对 待办事项 写字板 checklist tasks todo",
        _MINT,
    ),
    "blueprint": ("工程蓝图", "office", "设计 规划 齿轮 图纸 engineering plan", _SKY),
    "contract": ("签署合同", "office", "签字 签约 文件 签名 signature document", _INK),
    "tactics": ("策略规划", "office", "战术 路线 路径 目标 strategy route", _MINT),
    "workflow": (
        "工作流",
        "office",
        "流程图 自动化 分支 协作 automation branches",
        _SKY,
    ),
    "settings": (
        "软件设置",
        "software",
        "配置 齿轮 维修 扳手 preferences wrench gear",
        _MINT,
    ),
    "api_cloud": ("云端接口", "cloud", "API 云服务 接口 集成 cloud integration", _SKY),
    "languages": (
        "编程语言",
        "software",
        "编程 语言 开发 代码 JS C++ programming code",
        _INK,
    ),
    "eraser": ("清理页面", "software", "橡皮 清除 错误 缓存 clean clear browser", _SKY),
    "performance_chart": (
        "增长图表",
        "office",
        "柱状图 业绩 指标 增长 bars growth chart",
        _GOLD,
    ),
    "survey": (
        "满意度调查",
        "office",
        "评价 选择 反馈 表情 调查 feedback satisfaction",
        _MINT,
    ),
}


def _gear(d, x, y, r, key="gear", role="secondary"):
    with d.group(x, y, scale=r, key=key):
        pts = []
        for i in range(8):
            for a, rho in [(-22.5, 0.76), (-12, 0.76), (-9, 1), (9, 1), (12, 0.76)]:
                t = math.radians(i * 45 + a)
                pts.append((math.cos(t) * rho, math.sin(t) * rho))
        d.draw("cog", role, pts)
        d.oval("bearing", "cream", 0, 0, 0.44)
        d.oval("pivot", "shade", 0, 0, 0.22, purpose="symbol")


def _board(d):
    d.box("backing", "base", 17, 13, 66, 80, 8)
    d.box("page", "cream", 23, 20, 54, 66, 3)
    d.oval("hanger", "shade", 50, 15, 9)
    d.oval("opening", "cream", 50, 13, 3.6)
    d.box("clamp", "shade", 32, 14, 36, 12, 4)
    d.line("highlight", "39 19 60 19", 1.7, "glint", purpose="ornament")


def _window(d):
    d.box("frame", "base", 9, 15, 78, 64, 7)
    d.box("view", "cream", 13, 30, 70, 45, 3)
    for i, role in enumerate(("accent", "gold", "leaf")):
        d.oval("indicator", role, 18 + i * 8, 23, 2.3, purpose="accent")
    d.line("bar", "62 23 77 23", 1.8, "glint", purpose="ornament")


def _spark(d, x, y, s):
    with d.group(x, y, scale=s):
        d.draw(
            "spark",
            "gold",
            "0 -1 Q0.14 -0.18 1 0 Q0.21 0.15 0 1 Q-0.12 0.14 -1 0 Q-0.1 -0.19 0 -1",
            purpose="accent",
        )


def lightbulb(d):
    d.scene["category"] = "office"
    for i in range(-2, 3):
        with d.group(50, 43, i * 42, key=f"ray{i}"):
            d.line("ray", "0 -30 0 -36", 2.5, "accent", purpose="structure")
    d.draw(
        "bulb",
        "gold",
        "37 70 Q36 63 30 57 C15 40 29 19 50 19 C72 19 84 42 70 57 Q64 63 63 70",
    )
    d.line(
        "filament",
        "44 70 40 45 46 50 50 44 54 50 60 45 56 70",
        2.6,
        "ink",
        purpose="symbol",
    )
    d.line("reflection", "32 42 Q32 32 44 28", 2.7, "glint", purpose="ornament")
    d.oval("contact", "shade", 50, 85, 8, 6)
    d.box("screw", "base", 35, 68, 30, 17, 5)
    for y in (75, 81):
        d.line("thread", [(36, y), (64, y - 3)], 1.65, "ink")
    _spark(d, 15, 63, 5)
    _spark(d, 85, 61, 6)


def clipboard(d):
    d.scene["category"] = "office"
    _board(d)
    for i in range(3):
        y = 39 + i * 17
        with d.group(36, y, key=f"task{i}"):
            d.box("status", "secondary" if i < 2 else "water", -7, -6, 13, 13, 3)
            if i < 2:
                d.line("tick", "-4 0 0 4 9 -7", 2.6, "ink", purpose="symbol")
            d.line("title", "13 -2 32 -2", 2.3, "shade")
            d.line("detail", "13 3 26 3", 1.5, "ink")


def blueprint(d):
    d.scene["category"] = "office"
    d.draw("paper", "base", "15 13 76 13 Q85 13 85 22 85 87 21 87 Q10 87 10 77 10 19")
    d.line("frame", "30 24 75 24 75 77 30 77 30 24", 1.25, "glint", purpose="ornament")
    for i in range(1, 5):
        y = 24 + i * 10.6
        x = 30 + i * 9
        d.line("ruling", [(30, y), (75, y)], 0.7, "cream", purpose="ornament")
        d.line("ruling", [(x, 24), (x, 77)], 0.7, "cream", purpose="ornament")
    d.draw("roll", "secondary", "10 78 10 19 Q10 9 19 9 Q28 9 28 19 28 78")
    d.oval("roll lip", "cream", 19, 78, 9, 8)
    d.oval("core", "shade", 19, 78, 4)
    d.line("guide", "42 47 42 65 66 65 66 36", 2, "shade")
    for x, y in [(42, 65), (66, 65), (66, 36)]:
        d.oval("node", "blush", x, y, 4)
    _gear(d, 47, 37, 19, role="gold")


def contract(d):
    d.scene["category"] = "office"
    with d.group(42, 49, -12, key="copy"):
        d.box("folder", "secondary", -29, -35, 58, 70, 5)
        d.box("file", "water", -24, -32, 50, 64, 3)
    d.draw("page", "cream", "27 20 67 20 82 35 82 90 27 90")
    d.draw("fold", "base", "67 20 67 35 82 35")
    d.box("heading", "base", 35, 30, 23, 6, 2)
    for y, w in [(44, 29), (51, 33), (58, 17)]:
        d.line("line", [(35, y), (35 + w, y)], 1.6)
    d.line(
        "signature",
        "35 75 C59 58 43 65 40 74 Q39 82 49 73 Q51 71 51 76 57 74",
        1.7,
        "shade",
        purpose="symbol",
    )
    d.line("underline", "35 82 72 82", 1.25)
    with d.group(74, 52, 31, key="pen"):
        d.box("cap", "accent", -5, -25, 10, 12, 3)
        d.box("barrel", "secondary", -5, -19, 10, 36, 2)
        d.draw("nib", "gold", "-5 16 5 16 0 27")
        d.line("slit", "0 21 0 26", 1.3)
        d.line("shine", "-2 -13 -2 9", 1.25, "glint")


def tactics(d):
    d.scene["category"] = "office"
    _board(d)
    for x, y in ((38, 38), (55, 53), (65, 73)):
        with d.group(x, y, key=f"mark{x}"):
            d.line("cross", "-4 -4 4 4", 2.55, "ink", purpose="symbol")
            d.line("cross", "-4 4 4 -4", 2.55, "ink", purpose="symbol")
    d.line(
        "route",
        "37 72 Q24 51 44 62 C65 75 83 48 59 37",
        3.1,
        "secondary",
        purpose="structure",
    )
    d.draw("arrow", "secondary", "58 46 49 33 65 34", purpose="symbol")
    d.oval("origin", "accent", 38, 73, 7)
    d.oval("dot", "cream", 38, 73, 3)


def workflow(d):
    d.scene["category"] = "office"
    d.line("branch", "19 63 19 56 Q19 51 24 51 76 51 Q81 51 81 56 81 63", 2.8, "shade")
    d.line("hub", "50 35 50 65", 2.8, "shade")
    _gear(d, 50, 26, 19, "driver", "base")
    for i, role in enumerate(("blush", "water", "leaf")):
        with d.group(19 + 31 * i, 75, key=f"step{i}"):
            d.box("card", role, -12, -12, 24, 24, 5)
            if i == 0:
                d.line("plus", "-6 0 6 0", 2.4, purpose="symbol")
                d.line("plus", "0 -6 0 6", 2.4, purpose="symbol")
            elif i == 1:
                d.line("next", "-3 -6 4 0 -3 6", 2.45, purpose="symbol")
            else:
                d.line("check", "-6 0 -1 5 7 -5", 2.45, purpose="symbol")


def settings(d):
    d.scene["category"] = "electronic"
    _window(d)
    _gear(d, 34, 51, 16, "drive", "gold")
    _gear(d, 58, 42, 11, "idler", "secondary")
    with d.group(65, 68, -43, key="wrench"):
        d.box("handle", "shade", -6, -13, 12, 41, 5)
        d.draw(
            "jaw",
            "base",
            "-7 -7 C-17 -14 -13 -25 -6 -28 -6 -17 0 -14 6 -17 6 -28 C15 -24 17 -13 8 -7 6 3 -6 3",
        )
        d.oval("hanging hole", "cream", 0, 21, 3)


def api_cloud(d):
    d.scene["category"] = "electronic"
    d.line("bus", "18 76 18 52 82 52 82 76", 2.6)
    d.line("lead", "50 56 50 79", 2.6)
    d.draw(
        "cloud",
        "base",
        "22 60 C2 60 2 34 17 32 C15 20 28 13 38 18 C48 3 74 9 76 27 C98 27 101 60 77 60",
    )
    d.line("shine", "44 21 Q57 9 67 23", 2, "glint")
    d.box("interface", "cream", 26, 31, 48, 34, 6)
    d.line("A", "33 56 38 40 43 56", 2.2, purpose="symbol")
    d.line("bar", "35 51 41 51", 2, purpose="symbol")
    d.line("P", "49 56 49 40 54 40 C61 40 61 49 54 49 49 49", 2.2, purpose="symbol")
    d.line("I", "65 40 65 56", 2.4, purpose="symbol")
    for i, role in enumerate(("accent", "gold", "leaf")):
        x = 18 + i * 32
        y = 77 if i != 1 else 83
        d.oval("node", role, x, y, 7)
        d.oval("port", "cream", x, y, 2.7)


def languages(d):
    d.scene["category"] = "electronic"
    d.draw(
        "dialog",
        "gold",
        "9 18 Q9 11 16 11 56 11 Q63 11 63 18 63 43 Q63 49 56 49 33 49 18 62 20 49 16 49 Q9 49 9 43",
    )
    d.line("J", "31 20 31 35 Q31 43 25 41 Q21 41 21 36", 2.9, purpose="symbol")
    d.line("S", "50 23 C45 15 32 26 44 30 C57 34 44 47 38 38", 2.9, purpose="symbol")
    d.draw(
        "dialog",
        "water",
        "39 50 Q39 43 46 43 84 43 Q92 43 92 50 92 74 Q92 81 84 81 81 81 82 92 68 81 46 81 Q39 81 39 74",
    )
    d.line("C", "59 56 C53 50 46 55 46 62 C46 72 55 75 59 69", 2.8, purpose="symbol")
    for x in (68, 81):
        d.line("plus", [(x - 4, 62), (x + 4, 62)], 2.5, purpose="symbol")
        d.line("plus", [(x, 58), (x, 66)], 2.5, purpose="symbol")
    _spark(d, 79, 24, 9)
    _spark(d, 24, 78, 7)


def eraser(d):
    d.scene["category"] = "electronic"
    _window(d)
    d.box("warning", "accent", 26, 37, 7, 19, 3, purpose="symbol")
    d.oval("dot", "accent", 29.5, 64, 3.5, purpose="symbol")
    d.line("sweep", "38 60 Q60 66 79 55", 2.3, "base")
    with d.group(70, 63, 36, key="rubber"):
        d.box("eraser", "blush", -14, -24, 28, 48, 6)
        d.box("paper sleeve", "secondary", -14.5, -20, 29, 29, 3)
        d.line("stripe", "-10 -12 10 -12", 2, "cream")
        d.line("stripe", "-10 -6 5 -6", 2, "cream")
    d.line("crumb", "37 85 43 88", 3)
    d.line("crumb", "51 89 55 89", 3)
    _spark(d, 44, 42, 7)


def performance_chart(d):
    d.scene["category"] = "office"
    for i, (y, role) in enumerate(((60, "base"), (43, "gold"), (25, "secondary"))):
        x = 10 + i * 21
        d.box("bar", role, x, y, 17, 85 - y, 2.5, key=f"series{i}")
        d.line(
            "top", [(x + 4, y + 5), (x + 13, y + 5)], 1.6, "cream", purpose="ornament"
        )
    d.line("trend", "11 42 29 23 41 27 59 12", 3.4, "shade")
    d.draw("arrow", "blush", "47 8 67 7 63 25")
    d.line("axis", "8 85 78 85", 2.1)
    d.draw(
        "palm",
        "skin",
        "72 78 C69 67 60 69 60 61 Q60 57 65 58 72 62 72 36 C72 31 80 31 80 37 80 50 Q89 49 90 56 92 69 88 79",
    )
    d.box("cuff", "accent", 69, 77, 22, 13, 3)
    d.oval("button", "cream", 84, 83, 2.3)
    d.line("palm crease", "73 62 Q78 65 77 70", 1.2, "ink")


def survey(d):
    d.scene["category"] = "office"
    for i, (x, y, role) in enumerate(
        ((21, 41, "blush"), (50, 23, "water"), (79, 41, "leaf"))
    ):
        with d.group(x, y, key=f"rating{i}"):
            d.oval("face", role, 0, 0, 14.5)
            for side in (-1, 1):
                d.oval("eye", "ink", side * 5, -4, 1.65, 2.25)
            d.line("mouth", f"-6 5 Q0 {5 + (i - 1) * 7} 6 5", 2.2, purpose="symbol")
    d.line("path", "21 64 Q49 82 79 64", 2.1, "shade")
    with d.group(55, 64, -23, scale=0.95, key="pointer"):
        d.draw(
            "hand",
            "skin",
            "-11 20 C-15 11 -24 9 -21 3 Q-19 0 -15 2 -8 8 -8 -18 C-8 -24 1 -24 1 -18 1 -5 Q5 -9 10 -4 Q16 -6 20 1 19 13 14 20",
        )
        d.box("cuff", "base", -13, 17, 29, 10, 3)
        for x in (1, 9):
            d.line("crease", [(x, -4), (x, 3)], 1.2)
