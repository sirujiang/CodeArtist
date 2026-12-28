"""Interactive devices, software concepts and the web."""

import math

_SEA = {"base": "48b8bf", "secondary": "118b96", "accent": "ff6855", "shade": "143e61"}
_PLUM = {"base": "a698f3", "secondary": "7651ce", "accent": "fb505c", "shade": "362e64"}
_SUN = {"base": "ffbe43", "secondary": "fa7455", "accent": "f44363", "shade": "273765"}
_SKY = {"base": "7bbafa", "secondary": "2663d7", "accent": "f75465", "shade": "253f67"}
CATALOG = {
    "brain_bulb": ("思维灯泡", "ideas", "大脑 灵感 智慧 lightbulb intelligence", _PLUM),
    "code_test": ("代码测试", "software", "审查 检验 质量 review QA check", _SKY),
    "code_monitor": (
        "代码显示器",
        "software",
        "编程 代码 显示屏 programming desktop",
        _SKY,
    ),
    "developer": ("程序员", "software", "开发 电脑 工程师 coder programmer", _PLUM),
    "cloud_code": ("云开发", "cloud", "服务器 代码 云计算 cloud computing", _SEA),
    "bug_report": ("程序漏洞", "software", "虫子 软件 错误 debug insect", _SUN),
    "mobile_alert": (
        "手机警报",
        "devices",
        "错误 手机 警告 warning notification",
        _PLUM,
    ),
    "browser_update": ("网页更新", "software", "进度 刷新 refresh loading", _SEA),
    "not_found": ("页面丢失", "software", "404 错误 网页 error missing", _SKY),
    "speedometer": ("性能仪表", "software", "优化 加速 speed performance gauge", _SUN),
    "mobile_code": ("移动开发", "devices", "手机 编程 app coding phone", _SKY),
    "graphics_tablet": ("绘图板", "devices", "设计 画笔 数位板 stylus design", _PLUM),
    "cloud_sync": ("云同步", "cloud", "同步 交换 备份 refresh backup", _SKY),
    "database": ("数据库", "cloud", "存储 节点 server network storage", _SEA),
    "qa_chat": ("问答气泡", "cloud", "帮助 对话 消息 chat question help", _PLUM),
    "api_chip": ("接口芯片", "software", "API 处理器 连接 processor chip", _SKY),
    "code_review": ("代码审查", "software", "查找 源码 二进制 audit inspect", _PLUM),
    "web_search": ("网页搜索", "software", "网站 检索 放大镜 browser find SEO", _SEA),
    "file_lock": ("加密文件夹", "cloud", "隐私 锁 安全 secure folder privacy", _SUN),
    "user_rating": ("用户评价", "cloud", "反馈 评分 星星 review stars feedback", _PLUM),
    "chatbot": ("对话助手", "cloud", "智能 机器人 AI 聊天 chat assistant", _SEA),
    "download_box": (
        "软件安装",
        "software",
        "开箱 设置 包裹 package install settings",
        _SUN,
    ),
    "data_filter": ("数据筛选", "software", "漏斗 过滤 分类 funnel", _SEA),
    "web_design": ("网站设计", "software", "排版 窗口 图片 page layout", _SKY),
    "analytics": ("数据看板", "software", "分析 统计 看板 dashboard chart", _PLUM),
    "typing": ("敲击键盘", "devices", "输入 手指 打字 keyboard input", _SEA),
}


def _code(d, x, y, s=1, ink="ink"):
    with d.group(x, y, scale=s, key="code"):
        d.line(
            "bracket",
            "-10 -7 -18 0 -10 7",
            3.2,
            ink,
            purpose="symbol",
            scale_width=True,
            key="left",
        )
        d.line(
            "slash",
            "3 -10 -3 10",
            3.2,
            "gold" if ink == "cream" else "accent",
            purpose="symbol",
            scale_width=True,
        )
        d.line(
            "bracket",
            "10 -7 18 0 10 7",
            3.2,
            ink,
            purpose="symbol",
            scale_width=True,
            key="right",
        )


def _window(d, x=10, y=13, w=80, h=65, glass=False):
    d.box("frame", "base", x, y, w, h, 7)
    d.box(
        "page",
        "cream",
        x + 4,
        y + 14,
        w - 8,
        h - 18,
        3,
        material="glass" if glass else None,
    )
    for i, c in enumerate(("accent", "gold", "leaf")):
        d.oval(
            "status", c, x + 9 + 7 * i, y + 7, 2.15, key=f"light-{c}", purpose="accent"
        )
    d.line(
        "title",
        [(x + w - 22, y + 7), (x + w - 9, y + 7)],
        1.8,
        "glint",
        purpose="ornament",
    )


def _monitor(d):
    d.draw("pedestal", "secondary", "40 67 60 67 Q59 80 66 84 34 84 Q41 80 40 67")
    d.box("base plate", "shade", 27, 82, 46, 6, 3)
    d.box("case", "shade", 7, 13, 86, 61, 7)
    _window(d, 7, 11, 86, 57)
    d.oval("power", "glint", 50, 71, 1.5)


def _phone(d, x=24):
    d.box("case", "shade", x, 7, 51, 86, 9)
    d.box("screen", "base", x + 4, 11, 43, 71, 6, material="glass")
    d.box("speaker", "shade", x + 16, 9, 19, 6, 3)
    d.oval("button", "cream", x + 25, 87.5, 2.6)


def _cloud(d):
    d.draw(
        "cloud",
        "base",
        "23 64 C0 64 3 35 21 34 C19 21 32 12 44 21 C59 1 83 18 80 33 C99 35 97 64 78 64",
    )
    d.line("gleam", "49 26 Q59 15 70 25", 2.7, "glint", purpose="ornament")


def _lens(d):
    d.line("handle", "69 69 86 87", 9, "accent", purpose="structure")
    d.oval("frame", "shade", 61, 60, 20)
    d.oval("lens", "water", 61, 60, 15, material="glass")
    d.line("reflection", "50 60 Q51 51 60 49", 2, "glint", purpose="accent")


def _gear(d, x, y, r):
    with d.group(x, y, scale=r / 20, key="gear"):
        for a in (0, 45, 90, 135):
            with d.group(angle=a):
                d.box("cog", "secondary", -4, -20, 8, 40, 1.4)
        d.oval("rim", "secondary", 0, 0, 15.8)
        d.oval("bore", "cream", 0, 0, 7.7)


def code_monitor(d):
    _monitor(d)
    for y, w in [(32, 27), (40, 17), (48, 23), (56, 11)]:
        d.line(
            "snippet",
            [(19, y), (19 + w * 0.83, y)],
            2.45,
            "secondary",
            purpose="symbol",
        )
    _code(d, 65, 44, 0.91)


def developer(d):
    d.draw(
        "hair",
        "shade",
        "15 60 Q6 50 15 41 C6 29 20 5 38 9 Q61 8 64 36 Q65 46 71 54 64 65",
    )
    d.draw("sweater", "base", "8 85 Q5 59 25 55 51 54 Q71 58 69 87")
    d.box("neck", "skin", 30, 41, 15, 20, 7)
    d.oval("face", "skin", 38, 33, 17, 19)
    d.draw(
        "fringe", "shade", "18 34 Q15 15 34 14 Q54 10 58 33 48 27 44 21 Q39 32 18 34"
    )
    for x in [31, 46]:
        d.oval("eye", "ink", x, 36, 1.6, 2.1)
    d.line("smile", "36 42 Q39 45 42 42", 1.4)
    d.draw(
        "speech",
        "shade",
        "62 16 Q63 10 69 10 89 10 Q95 10 94 18 94 29 Q94 35 88 35 76 35 68 42 69 35 Q62 35 62 29",
    )
    _code(d, 78, 22, 0.61, "cream")
    d.box("computer", "secondary", 29, 52, 59, 35, 5)
    d.oval("logo", "cream", 59, 69, 5)
    d.box("hinge", "shade", 23, 84, 70, 6, 3)


def cloud_code(d):
    for x, y in ((22, 81), (50, 86), (78, 81)):
        d.line("cable", [(x, 56), (x, y)], 2.6, "shade", purpose="structure")
        d.oval("node", "accent" if x == 50 else "secondary", x, y, 6)
    _cloud(d)
    _code(d, 50, 43, 1.19)


def bug_report(d):
    _window(d)
    for x, y in [(36, 38), (63, 38)]:
        d.line("antenna", [(50, 53), (x, y)], 2.6, purpose="symbol")
    for side in (1, -1):
        with d.group(50, 62, flip=side, key=f"side{side}"):
            for y in (-9, 1, 11):
                d.line(
                    "leg", [(9, y), (22, y), (27, y + y * 0.5)], 3.3, purpose="symbol"
                )
    d.oval("head", "ink", 50, 50, 13, 10)
    d.oval("carapace", "accent", 50, 67, 18, 20)
    d.line("split", "50 49 50 86", 2.6, purpose="symbol")
    for x in (42, 58):
        d.oval("spot", "ink", x, 63, 3)
        d.oval("spot", "ink", x, 74, 2.6)


def mobile_alert(d):
    with d.group(49, 50, -10, scale=0.93), d.group(-50, -50):
        _phone(d, 20)
        for x in (36, 53):
            d.oval("eye", "ink", x, 36, 2.6, 4)
        d.line("mouth", "36 53 Q43 44 51 53", 2.6, purpose="symbol")
    d.draw(
        "warning",
        "gold",
        "50 77 67 45 Q71 39 75 45 92 77 Q95 83 88 83 54 83 Q47 83 50 77",
    )
    d.line("exclamation", "71 54 71 67", 4.4, purpose="symbol")
    d.oval("dot", "ink", 71, 75, 2.6, purpose="symbol")


def browser_update(d):
    _window(d, 8, 12, 80, 60)
    d.box("track", "water", 19, 34, 56, 11, 5)
    d.box("progress", "leaf", 20, 35, 34, 9, 4)
    d.oval("badge", "shade", 70, 69, 21)
    for a in (0, 180):
        with d.group(70, 69, a):
            d.line(
                "refresh", "-11 0 C-11 -10 2 -16 10 -6", 2.75, "cream", purpose="symbol"
            )
            d.draw("arrow", "cream", "11 -12 12 -2 3 -4", purpose="symbol")


def not_found(d):
    _window(d, 7, 16, 86, 68)
    for x in (18, 65):
        with d.group(x, 40, key=f"digit{x}"):
            d.line("four", "10 0 0 19 19 19", 3.8, purpose="symbol")
            d.line("stem", "14 7 14 29", 3.8, purpose="symbol")
    d.oval("zero", "accent", 50, 55, 11, 15)
    d.oval("opening", "cream", 50, 55, 6, 10)


def speedometer(d):
    d.draw("housing", "shade", "7 69 C7 0 93 0 93 69 Q93 77 85 77 15 77 Q7 77 7 69")
    d.draw("dial", "cream", "14 68 C14 11 86 11 86 68")
    for i in range(7):
        a = math.pi * (i + 0.6) / 7.2
        d.line(
            "tick",
            [(50 + r * math.cos(a), 65 - r * math.sin(a)) for r in (26, 33)],
            2.7,
            "secondary",
            purpose="symbol",
        )
    d.draw("needle", "accent", "44 61 72 38 55 69")
    d.oval("hub", "base", 50, 65, 9)
    d.oval("cap", "ink", 50, 65, 4)


def mobile_code(d):
    _phone(d, 12)
    d.box("panel", "secondary", 35, 24, 58, 48, 7)
    d.box("canvas", "cream", 39, 34, 50, 34, 4)
    _code(d, 64, 50, 1.02)
    for x in (42, 48, 54):
        d.oval("port", "gold", x, 29, 1.5)


def graphics_tablet(d):
    d.box("rim", "shade", 8, 17, 81, 70, 9)
    d.box("display", "cream", 14, 23, 69, 53, 4, material="glass")
    d.oval("sun", "gold", 30, 38, 8)
    d.draw("mountains", "base", "14 68 38 44 48 55 65 36 83 58 83 76 14 76")
    d.oval("button", "glint", 48, 81, 2.1)
    with d.group(73, 33, 36, key="stylus"):
        d.box("barrel", "accent", -5, -27, 10, 48, 4)
        d.draw("nib", "ink", "-5 17 5 17 0 30")
        d.line("band", "-5 -19 5 -19", 2, "cream")


def cloud_sync(d):
    _cloud(d)
    d.oval("sync badge", "shade", 50, 65, 26)
    for a in [20, 200]:
        with d.group(50, 65, a):
            d.line("arc", "-15 1 C-15 -13 2 -20 13 -8", 3.5, "cream", purpose="symbol")
            d.draw("arrow", "gold", "15 -16 16 -1 3 -5", purpose="symbol")


def database(d):
    d.line("fork", "17 82 17 68 83 68 83 82", 2.5, purpose="structure")
    d.line("trunk", "50 47 50 85", 2.5, purpose="structure")
    for x in (17, 50, 83):
        d.box("client", "accent" if x == 50 else "base", x - 9, 76, 18, 15, 3)
    for i in (2, 1, 0):
        with d.group(50, 17 + i * 15, key=f"tier{i}"):
            d.draw(
                "disk",
                "secondary" if i % 2 else "base",
                "-32 0 32 0 32 11 C32 22 -32 22 -32 11",
            )
            d.oval("plate", "cream", 0, 0, 32, 9)
            for x in (-23, -16):
                d.oval("status", "ink", x, 11, 1.7)


def qa_chat(d):
    d.draw(
        "question",
        "base",
        "8 24 Q8 13 19 13 57 13 Q67 13 67 24 67 46 Q67 55 57 55 31 55 17 67 18 55 Q8 55 8 46",
    )
    d.line(
        "question mark", "27 30 C28 16 50 21 43 32 Q36 36 36 40", 3.5, purpose="symbol"
    )
    d.oval("dot", "ink", 36, 47, 2.1)
    d.draw(
        "reply",
        "shade",
        "46 49 Q46 41 55 41 85 41 Q93 41 93 50 93 72 Q93 79 84 79 84 90 71 79 55 79 Q46 79 46 71",
    )
    d.line("check", "58 60 66 67 81 51", 4, "cream", purpose="symbol")


def api_chip(d):
    for a in range(0, 360, 90):
        with d.group(50, 50, a, key=f"side{a}"):
            for x in (-16, 0, 16):
                d.line("pin", [(x, 21), (x, 38)], 2.4, "shade", purpose="structure")
                d.oval("node", "gold" if x else "accent", x, 39, 4)
    d.box("chip", "base", 21, 21, 58, 58, 9)
    d.box("core", "shade", 28, 28, 44, 44, 6)
    for i, path in enumerate(
        (
            "34 57 39 42 44 57",
            "36 51 42 51",
            "49 57 49 43 54 43 C60 43 60 51 54 51 49 51",
            "64 43 64 57",
        )
    ):
        d.line("letter", path, 2.6, "cream", purpose="symbol", key=f"glyph{i}")


def code_review(d):
    _window(d, 7, 12, 75, 63)
    for i, bits in enumerate(("10101", "011", "10")):
        for j, bit in enumerate(bits):
            with d.group(20 + j * 11, 36 + i * 13, key=f"bit{i}-{j}"):
                if bit == "1":
                    d.line("one", "-2 -2 0 -4 0 4", 1.8, purpose="symbol")
                else:
                    d.line(
                        "zero",
                        "-3 0 C-3 -6 3 -6 3 0 C3 6 -3 6 -3 0",
                        1.6,
                        purpose="symbol",
                    )
    _lens(d)
    d.line("check", "54 59 60 65 69 55", 2.6, purpose="symbol")


def web_search(d):
    _monitor(d)
    d.line("url", "18 34 61 34", 1.6, "secondary")
    for x in (17, 26, 35):
        with d.group(x, 42, scale=0.87):
            d.line("www", "0 0 2 8 4 4 6 8 8 0", 1.5, purpose="symbol")
    _lens(d)
    d.line("result", "54 59 68 59", 1.9)
    d.line("result", "54 65 64 65", 1.9)


def file_lock(d):
    d.draw(
        "folder",
        "secondary",
        "8 78 8 23 Q8 16 15 16 37 16 46 25 81 25 Q88 25 88 32 88 80",
    )
    for i, a in enumerate((-12, 4)):
        with d.group(48 + i * 3, 44, a):
            d.box("document", "cream", -28, -20, 56, 40, 3)
            d.line("text", "-18 -12 12 -12", 1.6)
    d.draw("front", "base", "8 46 92 40 87 80 Q87 85 81 85 17 85 Q12 85 12 80")
    d.line(
        "shackle",
        "41 62 41 53 C41 38 59 38 59 53 59 62",
        4,
        "shade",
        purpose="structure",
    )
    d.box("lock", "water", 35, 56, 30, 22, 4, purpose="body")
    d.oval("pin", "ink", 50, 65, 3.6, purpose="symbol")
    d.line("keyway", "50 65 50 72", 3, purpose="symbol")


def _star(d, x, y, r):
    with d.group(x, y, scale=r / 10):
        d.draw(
            "star",
            "gold",
            "0 -10 3 -3 10 -3 5 2 6 9 0 6 -6 9 -5 2 -10 -3 -3 -3",
            purpose="accent",
        )


def user_rating(d):
    d.box("case", "shade", 12, 50, 76, 38, 8)
    d.draw("lid", "base", "12 72 23 45 77 45 88 72 Q88 77 81 77 18 77 Q12 77 12 72")
    d.oval("button", "cream", 50, 69, 6, 3)
    d.draw(
        "reply",
        "shade",
        "9 23 Q9 12 20 12 80 12 Q91 12 91 23 91 38 Q91 48 80 48 47 48 30 59 32 48 20 48 Q9 48 9 38",
    )
    for x in (26, 50, 74):
        _star(d, x, 30, 10 if x != 50 else 13)


def chatbot(d):
    for side in (-1, 1):
        with d.group(43, 70, flip=side):
            d.oval("arm", "secondary", 26, -4, 6, 13)
    d.draw(
        "body",
        "base",
        "20 62 Q20 53 30 53 56 53 Q68 53 66 65 Q64 91 43 91 Q22 91 20 62",
    )
    d.line("antenna", "36 24 31 11", 2.6, "shade")
    d.oval("beacon", "accent", 31, 11, 5)
    d.box("head", "base", 13, 19, 59, 37, 17)
    d.box("visor", "shade", 19, 24, 47, 26, 12, material="glass")
    for x in (32, 53):
        d.oval("lamp", "glint", x, 35, 2.6, 4)
    d.line("smile", "38 40 Q43 46 48 40", 1.8, "cream")
    for x in (34, 43, 52):
        d.oval("led", "accent", x, 65, 2)
    d.draw(
        "speech",
        "secondary",
        "59 15 Q59 9 65 9 88 9 Q94 9 94 15 94 28 Q94 34 87 34 80 34 72 41 72 34 64 34 Q59 34 59 28",
    )
    _code(d, 76, 21, 0.66, "cream")


def download_box(d):
    d.draw("inside", "shade", "18 40 50 30 82 40 82 74 50 89 18 74")
    _gear(d, 50, 27, 21)
    d.draw("carton", "base", "18 40 50 52 82 40 82 75 50 90 18 75")
    d.draw("side", "secondary", "50 52 82 40 82 75 50 90")
    for s in (-1, 1):
        with d.group(50, 52, flip=s):
            d.draw("flap", "gold", "0 0 32 -12 43 1 12 15")
    d.line("label", "25 68 37 73", 2.2)


def data_filter(d):
    d.draw("funnel", "base", "9 32 91 32 61 66 61 84 39 93 39 66")
    d.oval("rim", "secondary", 50, 32, 41, 11)
    d.oval("inlet", "shade", 50, 31, 34, 7)
    for i, (x, y, a) in enumerate(((31, 22, 15), (52, 14, -15), (69, 24, 25))):
        with d.group(x, y, a):
            d.box("block", ("accent", "gold", "water")[i], -6, -6, 12, 12, 2)
    d.line("reflection", "31 48 45 65 45 77", 2.7, "glint", purpose="ornament")


def web_design(d):
    with d.group(50, 50, -8), d.group(-50, -50):
        _window(d, 11, 14, 78, 70)
        d.box("photo", "water", 20, 34, 31, 38, 3)
        d.oval("sun", "gold", 29, 44, 5)
        d.draw("hills", "leaf", "20 62 30 52 37 58 44 47 51 57 51 72 20 72")
        for y, w in [(38, 19), (46, 15), (54, 19)]:
            d.line("text", [(58, y), (58 + w, y)], 2.2, "ink")
        d.box("button", "accent", 57, 62, 20, 9, 4)


def analytics(d):
    _monitor(d)
    for x, h, c in [
        (24, 12, "base"),
        (38, 22, "accent"),
        (52, 15, "gold"),
        (66, 28, "secondary"),
    ]:
        d.box("bar", c, x, 58 - h, 9, h, 1.5)
    d.line("baseline", "19 58 81 58", 2.2)
    d.line("wire", "68 70 Q95 67 87 84", 1.6)
    d.oval("mouse", "accent", 84, 84, 7, 10)
    d.line("scroll", "84 76 84 82", 1.5)


def typing(d):
    d.box("back", "shade", 9, 11, 82, 60, 6)
    d.box("screen", "cream", 14, 15, 72, 35, 4, material="glass")
    _code(d, 50, 32, 1.12)
    d.draw("deck", "secondary", "10 54 90 54 94 74 6 74")
    for i in range(9):
        for j in range(2):
            d.box("key", "cream", 15 + i * 8, 57 + 6 * j, 6, 4, 0.8, key=f"key{i}-{j}")
    d.box("space", "shade", 38, 69, 24, 4, 1)
    for side in (1, -1):
        with d.group(50, 0, flip=side, key=f"hand{side}"):
            d.draw(
                "hand",
                "skin",
                "15 85 7 76 Q5 72 9 70 15 73 12 60 C11 55 17 55 18 59 19 66 20 57 C21 52 26 53 26 57 26 64 Q28 57 31 58 Q34 58 34 65 Q40 62 39 69 36 84",
            )
            d.box("cuff", "accent", 13, 81, 26, 10, 3)


def brain_bulb(d):
    d.box("contact", "shade", 40, 76, 20, 18, 8)
    d.draw(
        "bulb",
        "gold",
        "36 78 Q35 67 25 57 C7 36 20 7 50 7 C80 7 93 36 75 57 Q65 67 64 78",
    )
    for side in (-1, 1):
        with d.group(50, 36, flip=side, key=f"half{side}"):
            d.draw(
                "lobe",
                "blush" if side < 0 else "accent",
                "1 -12 C1 -21 14 -23 16 -12 Q26 -10 23 0 C29 7 21 15 15 15 C9 23 1 17 1 12",
            )
            d.line("fold", "7 -4 Q14 -6 16 -12", 2, purpose="symbol")
            d.line("fold", "8 5 Q16 5 16 14", 2, purpose="symbol")
            d.line("lead", "3 36 Q4 26 11 20", 2.5)
    for y in (74, 81):
        d.box("thread", "base", 34, y, 32, 6, 3)


def code_test(d):
    _window(d, 7, 11, 80, 61)
    for y in (35, 50):
        d.box("mark", "leaf", 17, y - 5, 11, 11, 3)
        d.line("pass", [(19, y), (22, y + 3), (29, y - 6)], 2.4, purpose="symbol")
        d.line("rule", [(35, y), (64 if y == 35 else 43, y)], 2.2, "secondary")
    d.line("handle", "72 72 87 87", 8, "accent", purpose="structure")
    d.oval("rim", "shade", 62, 62, 22)
    d.oval("lens", "cream", 62, 62, 17, material="glass")
    _code(d, 62, 62, 0.71)
