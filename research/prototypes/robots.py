"""Expressive service, play and clockwork robots in local 100-unit space."""

from math import cos, pi, sin


def _palette(base, secondary, accent):
    return {
        "base": base,
        "secondary": secondary,
        "accent": accent,
        "shade": "344060",
        "cream": "fff6dd",
        "ink": "23223c",
        "gold": "ffbb36",
    }


CATALOG = {
    "mail_bot": (
        "邮递机器人",
        "bots_service",
        "邮差 信封 信件 快递 messenger envelope mailman postman",
        _palette("8acbc7", "157e87", "ff7455"),
    ),
    "parcel_bot": (
        "搬运机器人",
        "bots_service",
        "包裹 物流 仓库 送货 box delivery carrier shipping",
        _palette("70c88f", "307b77", "f97b59"),
    ),
    "detective_bot": (
        "侦探机器人",
        "bots_service",
        "放大镜 检查 检索 search inspector magnifier",
        _palette("ffcd5a", "f58b30", "2668ba"),
    ),
    "alarm_bot": (
        "广播机器人",
        "bots_service",
        "扩音器 喇叭 通知 播报 megaphone announcement loudspeaker",
        _palette("9ecbe8", "457cbd", "f95847"),
    ),
    "repair_bot": (
        "维修机器人",
        "bots_service",
        "修理 工程师 扳手 工具 mechanic wrench fix",
        _palette("fa804a", "cc424b", "ffbf38"),
    ),
    "warning_bot": (
        "提示机器人",
        "bots_service",
        "举牌 感叹号 报错 警告 注意 error alert sign caution",
        _palette("899cdd", "504f91", "fab145"),
    ),
    "reader_bot": (
        "阅读机器人",
        "bots_service",
        "读书 图书馆 学习 book library study",
        _palette("fa9891", "cc4464", "27aa92"),
    ),
    "phone_bot": (
        "通信机器人",
        "bots_service",
        "通话 手机 客服 对讲机 电话 call radio mobile support",
        _palette("98d4de", "4f85a6", "f26654"),
    ),
    "sleepy_bot": (
        "打盹机器人",
        "bots_play",
        "睡觉 待机 休息 nap sleep rest standby",
        _palette("97dac3", "37847b", "ef8c63"),
    ),
    "scout_bot": (
        "侦察飞碟",
        "bots_play",
        "旋翼 无人机 望远镜 飞行 drone rotor flying saucer telescope UFO",
        _palette("ffab56", "dc5d40", "428baf"),
    ),
    "drummer_bot": (
        "小鼓手机器人",
        "bots_play",
        "打鼓 乐队 音乐 percussion band drum music",
        _palette("83c6ea", "4565c3", "f45d51"),
    ),
    "music_bot": (
        "耳机机器人",
        "bots_play",
        "听歌 音乐 耳麦 DJ dance headphones sound",
        _palette("af9af7", "6754b2", "f96891"),
    ),
    "bee_bot": (
        "蜜蜂机器人",
        "bots_play",
        "蜂蜜 翅膀 昆虫 花 bumblebee insect flower wings",
        _palette("ffcd4b", "303555", "fa8f36"),
    ),
    "skater_bot": (
        "滑板机器人",
        "bots_play",
        "运动 滑行 skateboard sport skating",
        _palette("78d79a", "347e78", "ff634d"),
    ),
    "windup_bot": (
        "发条机器人",
        "bots_retro",
        "上弦 钥匙 机械 玩具 clockwork toy key",
        _palette("e8bd80", "b87352", "60a8c3"),
    ),
    "bulb_bot": (
        "灵感机器人",
        "bots_retro",
        "灯泡 眼镜 创意 idea lightbulb glasses genius",
        _palette("9fcae5", "5a8aae", "f07348"),
    ),
    "spring_bot": (
        "弹簧机器人",
        "bots_retro",
        "弹跳 时钟 仪表 spring bounce jumper clock",
        _palette("f4cf98", "cf7556", "dd5951"),
    ),
    "orbit_bot": (
        "太空机器人",
        "bots_retro",
        "圆头 太空 探险 宇航员 astronaut space orbit",
        _palette("84bcca", "3a6b8f", "ff7952"),
    ),
    "plug_bot": (
        "充电机器人",
        "bots_service",
        "插头 电源 能量 plug charge power electricity",
        _palette("93dbd1", "356c94", "fb7d34"),
    ),
    "tripod_bot": (
        "三脚机器人",
        "bots_retro",
        "三腿 三足 导航 tripod navigator probe",
        _palette("abd7d3", "4a7c9c", "ff8a43"),
    ),
    "coil_bot": (
        "电波机器人",
        "bots_retro",
        "卷线 天线 接收器 antenna coil signal",
        _palette("cbb6ee", "694997", "ec7076"),
    ),
    "page_bot": (
        "记事机器人",
        "bots_service",
        "笔记本 记录 日历 notebook memo calendar",
        _palette("b6ddfb", "325792", "eb795c"),
    ),
    "crown_bot": (
        "皇冠机器人",
        "bots_play",
        "国王 皇室 王冠 三轮 king royal crown",
        _palette("ba946e", "784d3e", "e64f48"),
    ),
    "wheel_bot": (
        "独轮机器人",
        "bots_play",
        "独轮车 平衡 骑行 unicycle balance wheel",
        _palette("b5dfed", "496d9a", "fd7947"),
    ),
    "visor_bot": (
        "扫描机器人",
        "bots_service",
        "雷达 扫描 传感器 眼睛 radar scanner visor",
        _palette("ccd8fc", "6c62c0", "ff7769"),
    ),
    "glass_bot": (
        "透明舱机器人",
        "bots_retro",
        "穹顶 驾驶舱 探测 dome pilot capsule",
        _palette("92d2de", "267374", "f68d4f"),
    ),
    "screen_bot": (
        "对话机器人",
        "bots_service",
        "屏幕 说话 聊天 电视 消息 chat message display TV",
        _palette("a3c2e6", "536ea3", "ec6153"),
    ),
    "tank_bot": (
        "履带机器人",
        "bots_retro",
        "履带 探索 仪表盘 探测 rover tread tracks explorer",
        _palette("80aede", "40588a", "ff944d"),
    ),
}


def _start(d):
    d.scene["category"] = "mechanical"


def _face(d, x, y, gap=10, mood="smile", size=1):
    """Small groups translate, tilt and scale with the enclosing shell."""
    with d.group(x, y, scale=size, key="expression"):
        for sign in (-1, 1):
            with d.group(sign * gap, 0, flip=sign, key="left" if sign < 0 else "right"):
                if mood in ("sleep", "laugh") or (mood == "wink" and sign > 0):
                    dy = 4 if mood == "sleep" else -4
                    d.line(
                        "eye",
                        [(-3, 0), (0, dy * 0.46), (3, 0)],
                        1.8,
                        purpose="symbol",
                        scale_width=True,
                    )
                else:
                    d.oval("eye", "ink", 0, 0, 1.85, 2.65, purpose="symbol")
                if mood in ("laugh", "wink", "smile", "sleep"):
                    d.oval("cheek", "blush", 2, 4.1, 2.35, 1.2, purpose="accent")
        if mood == "oh":
            d.oval("mouth", "ink", 0, 3, 2.2, 2.6, purpose="symbol")
        elif mood == "sleep":
            d.line("mouth", "-2 3 2 3", 1.45, purpose="symbol")
        else:
            d.line("smile", "-3 1 Q0 6.5 3 1", 1.65, purpose="symbol", scale_width=True)


def _arm(d, points, width=4.5, role="secondary", key="left"):
    d.line("arm", points, width, role, key=key, purpose="structure", scale_width=True)


def _claw(d, x, y, angle=0, scale=1, key="hand"):
    with d.group(x, y, angle, scale=scale, key=key):
        d.oval("wrist", "accent", 0, -1, 3.8)
        d.draw("claw", "shade", "-5 10 Q-10 -1 0 0 Q10 -1 5 10 2 7 2 4 -2 4 -2 7")


def _boots(d, x, gap, top, bottom=90):
    for side in (-1, 1):
        with d.group(
            x + side * gap, bottom, flip=side, key="legL" if side < 0 else "legR"
        ):
            d.box("leg", "shade", -3.4, top - bottom, 6.8, bottom - top - 4, 2)
            d.draw(
                "shoe",
                "secondary",
                "-7 -1 -6 -8 Q-6 -11 1 -10 Q11 -9 11 -3 Q11 1 6 1 -4 1 Q-7 1 -7 -1",
            )
            d.line("welt", "-4 -2 8 -2", 0.95, "cream", purpose="ornament")


def _treads(d, x, y, count=4, scale=1):
    with d.group(x, y, scale=scale, key="tracks"):
        w = count * 12 + 5
        d.box("track", "shade", -w / 2, -8, w, 16, 8)
        for i in range(count):
            with d.group((i - (count - 1) * 0.5) * 12, 0, key=f"wheel{i}"):
                d.oval("wheel", "cream", 0, 0, 5)
                d.oval("hub", "secondary", 0, 0, 2.35, purpose="accent")


def _meter(d, x, y, r=1):
    with d.group(x, y, scale=r, key="meter"):
        d.draw(
            "gauge",
            "water",
            "-12 2 C-12 -14 12 -14 12 2 Q12 4 10 4 -10 4 Q-12 4 -12 2",
            material="inlay",
        )
        for i in range(5):
            a = 0.15 * pi + i * 0.175 * pi
            d.line(
                "tick",
                [(8 * cos(a), 1 - 8 * sin(a)), (9.5 * cos(a), 1 - 9.5 * sin(a))],
                1,
                "ink",
                purpose="ornament",
                key=f"tick{i}",
            )
        d.line("needle", "0 1 5.5 -4.5", 1.6, purpose="symbol")
        d.oval("pivot", "accent", 0, 1, 1.84)


def _heart(d, x, y, r=1):
    with d.group(x, y, scale=r, key="heart"):
        d.draw(
            "heart",
            "accent",
            "0 7 C-4 4 -10 -1 -6 -5 Q-3 -8 0 -4 Q3 -8 6 -5 C10 -1 4 4 0 7",
            material="mark",
        )


def _coil(d, x, y, length, key):
    with d.group(x, y, key=key):
        d.line("spindle", [(0, 0), (0, length)], 2.6, "shade", purpose="structure")
        for i in range(3):
            yy = (i + 1) * length / 4
            d.line(
                "rib",
                [(-4, yy - 1), (4, yy + 1)],
                2.1,
                "secondary",
                key=f"ring{i}",
                purpose="structure",
            )


def mail_bot(d):
    _start(d)
    _boots(d, 42, 12, 65)
    _arm(d, "24 46 Q9 52 13 67")
    _claw(d, 13, 66, -10, 0.86)
    _arm(d, "57 46 Q78 52 78 30", 5, key="right")
    d.box("neck", "shade", 35, 32, 13, 14, 4)
    d.draw(
        "torso",
        "base",
        "21 45 Q23 39 35 39 56 39 Q63 39 63 47 64 66 Q63 72 55 72 27 72 Q20 71 20 66",
    )
    d.oval("dial", "secondary", 50, 59, 7.4)
    d.line("slot", "49 55 51 63", 2, "cream")
    d.line("strap", "55 40 Q56 54 33 67", 4.6, "gold", purpose="structure")
    with d.group(26, 69, 8, key="satchel"):
        d.box("bag", "secondary", -13, -9, 26, 18, 5)
        d.draw(
            "flap",
            "gold",
            "-13 -6 Q-13 -10 -8 -10 9 -10 Q13 -10 13 -6 Q12 1 7 1 -8 1 Q-12 1 -13 -6",
        )
        d.box("buckle", "accent", -3, -1, 6, 5, 1.3)
    with d.group(40, 25, -5, key="head"):
        d.box("receiver", "secondary", -24, -4, 48, 10, 4)
        d.box("shell", "base", -20, -12, 40, 25, 9)
        _face(d, 0, 2, 10)
        d.draw("cap", "secondary", "-19 -6 Q-17 -17 1 -17 Q18 -16 19 -6")
        d.box("peak", "accent", -21, -7, 42, 4, 2)
        d.oval("badge", "gold", 0, -11, 3)
    with d.group(76, 23, 14, key="mail"):
        d.box("letter", "gold", -14, -10, 28, 20, 3)
        d.line("fold", "-12 -7 -2 1 Q0 3 2 1 12 -7", 1.6, purpose="symbol")
        d.oval("seal", "accent", 0, 1.5, 2.7)
        d.oval("mitt", "shade", 3, 10, 4, 3.3)


def parcel_bot(d):
    _start(d)
    _treads(d, 50, 82, 4, 1.06)
    for side in (-1, 1):
        with d.group(50, 0, flip=side, key=f"arm{side}"):
            _arm(d, "20 58 Q45 48 30 25", 6)
            d.oval("joint", "shade", 36, 39, 4.8)
    d.draw(
        "case",
        "base",
        "22 68 23 56 C24 28 74 26 77 56 78 68 Q78 78 65 78 35 78 Q22 78 22 68",
    )
    d.box("belt", "secondary", 22, 61, 56, 6, 3)
    d.oval("lens ring", "accent", 50, 49, 11)
    d.oval("lens", "shade", 50, 49, 7.7, material="glass")
    d.oval("eye", "glint", 48, 47, 3.6, purpose="symbol")
    for x in (44, 50, 56):
        d.oval("diode", "gold", x, 72, 1.4)
    with d.group(50, 22, 4, key="parcel"):
        d.draw("crate", "gold", "-28 -6 -17 -14 27 -14 28 7 18 14 -28 14")
        d.draw("side", "accent", "18 -6 27 -14 28 7 18 14")
        d.line("lid", "-27 -6 18 -6", 1.2)
        d.draw("tape", "cream", "-9 -6 2 -14 9 -14 -2 -6 -2 3 -6 1 -9 3")
        d.box("label", "cream", 4, 3, 10, 7, 1)
        d.line("code", "6 6 11 6", 1.2, purpose="ornament")
        for i in (-1, 1):
            d.oval("grip", "secondary", i * 28, 4, 4, 6)


def detective_bot(d):
    _start(d)
    for side in (-1, 1):
        with d.group(59 + side * 13, 81, key=f"wheel{side}"):
            d.box("tire", "shade", -9, -10, 18, 20, 7)
            for y in (-4, 1, 6):
                d.line("tread", [(-5, y), (5, y)], 1.4, "cream", purpose="ornament")
    _arm(d, "41 57 Q24 55 26 47")
    _arm(d, "77 56 Q91 61 87 73", 4, key="right")
    d.oval("ball", "secondary", 87, 74, 5)
    d.box("neck", "shade", 51, 37, 14, 17, 3)
    d.draw(
        "body",
        "base",
        "34 68 Q36 46 48 46 68 46 Q81 46 82 68 Q82 75 74 75 41 75 Q33 74 34 68",
    )
    d.draw("tie", "accent", "53 47 64 47 60 52 64 62 58 67 52 62 56 52")
    for x in (41, 46, 70, 75):
        d.line("vent", [(x, 64), (x, 69)], 1.5, purpose="ornament")
    with d.group(59, 29, 3, key="head"):
        d.box("ears", "secondary", -26, -2, 52, 11, 5)
        d.box("head", "base", -22, -13, 44, 28, 11)
        _face(d, 0, 0, 10, "oh")
        d.draw("hat", "shade", "-17 -10 Q-17 -20 -10 -20  9 -20 Q15 -20 16 -10")
        d.box("brim", "secondary", -22, -13, 44, 5, 2)
    with d.group(21, 29, -17, key="lens"):
        d.box("handle", "accent", -3.3, 11, 6.6, 19, 3)
        d.oval("rim", "shade", 0, 0, 13)
        d.oval("lens", "cream", 0, 0, 9.5, material="glass")
        d.line("reflection", "-6 1 Q-5 -5 1 -6", 2.1, "water", purpose="symbol")
        d.oval("grip", "secondary", 0, 22, 5.4, 4.8)


def alarm_bot(d):
    _start(d)
    _boots(d, 60, 11, 63)
    _arm(d, "45 53 Q28 67 24 51", 5)
    _arm(d, "75 57 Q88 55 86 37", 4, key="right")
    _claw(d, 86, 39, 178, 0.84)
    d.box("neck", "shade", 53, 32, 13, 15, 4)
    d.box("body", "base", 42, 43, 35, 29, 8)
    d.box("panel", "cream", 49, 50, 21, 15, 4)
    for i, h in enumerate([4, 9, 6, 3]):
        x = 53 + 4 * i
        d.line(
            "sound",
            [(x, 57 - h / 2), (x, 57 + h / 2)],
            1.8,
            "ink",
            key=f"db{i}",
            purpose="symbol",
        )
    with d.group(58, 29, -4, key="head"):
        d.box("ears", "secondary", -23, -4, 46, 11, 4)
        d.draw(
            "head",
            "base",
            "-19 8 -15 -7 Q-12 -15 0 -15 Q13 -15 16 -7 19 8 Q19 12 13 12 -13 12 Q-19 12 -19 8",
        )
        _face(d, 0, 0, 9, "oh")
        d.box("siren", "accent", -6, -21, 12, 9, 4)
        d.line("siren base", "-7 -13 7 -13", 2.5, "shade")
    with d.group(22, 40, 12, key="speaker"):
        d.box("grip", "shade", -1, 1, 6, 17, 3)
        d.oval("hand", "secondary", 2, 14, 5, 4)
        d.box("motor", "secondary", 6, -6, 9, 12, 3)
        d.draw("horn", "accent", "-9 -13 Q0 -7 10 -5 10 5 Q-2 8 -9 13")
        d.oval("bell", "cream", -9, 0, 4.6, 13)
        d.oval("opening", "shade", -9, 0, 2.3, 8)
    d.line("wave", "13 19 10 14", 2, "accent", purpose="accent")
    d.line("wave", "20 21 22 15", 2, "accent", purpose="accent")


def repair_bot(d):
    _start(d)
    _treads(d, 45, 82, 4)
    _arm(d, "27 54 Q16 58 14 44")
    _arm(d, "64 53 Q74 60 80 48", 4.5, key="right")
    _claw(d, 14, 45, 187, 0.96)
    d.box("body", "secondary", 22, 40, 46, 36, 8)
    d.box("chest", "base", 26, 40, 38, 31, 6)
    _meter(d, 45, 60, 1.16)
    with d.group(44, 28, -5, key="helmet"):
        d.box("ears", "accent", -26, -3, 52, 12, 5)
        d.box("head", "cream", -21, -10, 42, 25, 8)
        _face(d, 0, 2, 10, "wink")
        d.draw("helmet", "gold", "-21 -5 C-20 -22 20 -22 21 -5")
        d.box("ridge", "accent", -3, -19, 6, 13, 2)
        d.box("visor", "base", -24, -8, 48, 6, 3)
    with d.group(83, 34, 8, key="tool"):
        d.draw(
            "wrench",
            "shade",
            "-4 20 -4 1 C-11 -3 -10 -12 -4 -15 -4 -7 0 -4 4 -7 4 -15 C10 -11 10 -2 4 1 4 20 Q0 26 -4 20",
            purpose="body",
        )
        d.oval("grip", "secondary", 0, 13, 6, 5)
    d.draw(
        "spark",
        "gold",
        "13 13 15 20 21 22 15 24 13 31 11 24 6 22 11 20",
        purpose="accent",
    )


def warning_bot(d):
    _start(d)
    _treads(d, 39, 80, 4)
    d.draw(
        "pod", "base", "14 66 15 40 C15 10 59 9 62 39 64 66 Q64 77 40 77 Q14 77 14 66"
    )
    d.box("belly", "secondary", 14, 52, 50, 17, 6)
    for i in (42, 48, 54):
        d.line("grill", [(i, 58), (i, 63)], 1.8, "cream", purpose="ornament")
    d.oval("headset", "secondary", 18, 37, 7.5)
    d.oval("cap", "accent", 18, 37, 3.5)
    d.box("screen", "cream", 26, 24, 32, 25, 10, material="glass")
    _face(d, 42, 35, 8, "oh")
    _arm(d, "20 54 Q19 76 32 68", 4.8)
    _claw(d, 31, 69, -110, 0.85)
    _arm(d, "61 50 Q77 59 77 41", 5, key="right")
    with d.group(77, 23, 6, key="placard"):
        d.box("stick", "shade", -2, 9, 4, 24, 2)
        d.box("board", "gold", -14, -14, 28, 28, 4)
        d.box("alert", "ink", -2, -9, 4, 12, 1.9, purpose="symbol")
        d.oval("punctuation", "ink", 0, 8, 2.2, purpose="symbol")
        d.oval("grip", "secondary", 0, 22, 5.5, 5)


def reader_bot(d):
    _start(d)
    _boots(d, 46, 12, 66)
    d.box("neck", "secondary", 39, 30, 14, 19, 5)
    d.draw("coat", "secondary", "24 75 Q19 43 36 40 56 40 Q73 44 69 75 Q48 82 24 75")
    with d.group(44, 29, 5, key="head"):
        d.line("aerial", "-9 -9 -16 -19", 2)
        d.oval("light", "accent", -16, -19, 3)
        d.box("helmet", "base", -23, -13, 46, 27, 9)
        d.box("faceplate", "cream", -18, -8, 36, 19, 7)
        for side in (-1, 1):
            d.oval("lens", "water", side * 8, 1, 6.4, 6.6)
            d.oval("eye", "ink", side * 8, 2, 2, 2.7, purpose="symbol")
        d.line("bridge", "-2 1 Q0 -1 2 1", 1.6)
        d.line("smile", "-3 6 Q0 9 3 6", 1.4, purpose="symbol")
    _arm(d, "25 47 Q5 60 29 67", 5)
    _arm(d, "68 52 Q88 52 77 65", 5, key="right")
    with d.group(54, 63, -3, key="book"):
        d.draw("pages", "cream", "-23 5 -23 -16 Q-9 -19 0 -11 Q9 -18 23 -16 23 6 0 13")
        d.draw(
            "binding",
            "accent",
            "-25 -14 Q-13 -15 0 -8 Q10 -14 25 -14 25 11 Q10 10 0 17 Q-13 9 -25 10",
        )
        d.line("spine", "0 -8 0 16", 1.8, purpose="structure")
        d.draw("bookmark", "gold", "12 -11 18 -13 18 -2 15 -4 12 -1")
        for s in (-1, 1):
            d.oval("hand", "gold", s * 24, 0, 4.8, 6.5)


def phone_bot(d):
    _start(d)
    _boots(d, 43, 11, 66)
    _arm(d, "26 48 Q11 48 13 64")
    _claw(d, 13, 63, 0, 0.88)
    _arm(d, "61 51 C78 65 86 53 83 38", 5, key="right")
    d.box("accordion", "secondary", 28, 60, 30, 16, 6)
    for y in [68, 72]:
        d.line("rib", [(31, y), (55, y)], 1, "cream", purpose="ornament")
    d.box("case", "base", 22, 38, 42, 28, 6)
    for s in (-1, 1):
        x = 43 + 9 * s
        d.oval("dial", "water", x, 50, 6)
        d.line("needle", [(x, 51), (x + s * 3, 47)], 1.4)
        d.oval("lamp", "accent", x, 60, 2, purpose="accent")
    with d.group(42, 27, key="panel"):
        for s in (-1, 1):
            d.line("mast", [(s * 8, -8), (s * 9, -17)], 1.8)
            d.oval("node", "accent", s * 9, -17, 2.6)
        d.box("receiver", "secondary", -23, -4, 46, 12, 5)
        d.draw(
            "dome",
            "base",
            "-18 11 -18 1 C-18 -20 18 -21 18 1 18 11 Q18 14 14 14 -14 14 Q-18 14 -18 11",
        )
        _face(d, 0, 1, 9)
    with d.group(81, 29, 8, key="radio"):
        d.line("antenna", "4 -10 4 -20", 2.6)
        d.box("case", "secondary", -10, -14, 20, 28, 3.2)
        d.box("readout", "cream", -6.5, -10, 13, 8, 1.6, material="glass")
        for x in (-4, 0, 4):
            for y in (2, 7):
                d.oval("key", "cream", x, y, 1.28, purpose="ornament")
        d.oval("thumb", "accent", 8, 10, 4)
    d.line("wave", "64 12 Q68 13 69 17", 1.8, "accent", purpose="accent")
    d.line("wave", "68 7 Q73 9 74 14", 1.8, "accent", purpose="accent")


def sleepy_bot(d):
    _start(d)
    with d.group(46, 60, 7, key="pod"):
        d.draw("seat", "secondary", "-22 3 -22 13 Q-18 23 6 21 Q24 20 24 8 20 -5")
        d.box("body", "base", -23, -14, 46, 28, 8)
        d.box("belt", "gold", -15, -6, 30, 12, 4)
        for x in (-8, 0, 8):
            d.oval("rivet", "shade", x, 0, 2.3)
    for s in (-1, 1):
        with d.group(46 + s * 17, 78, s * 17, key=f"leg{s}"):
            d.box("shin", "shade", -6, -9, 12, 15, 4)
            d.box("foot", "accent", -8, -4, 16, 16, 6)
            d.line("welt", "-4 6 4 6", 1, "cream", purpose="ornament")
    _arm(d, "25 52 Q14 59 19 73")
    _arm(d, "67 56 Q80 65 72 78", 4, key="right")
    _claw(d, 19, 72, -10, 0.72)
    _claw(d, 72, 77, 25, 0.72, key="right hand")
    with d.group(45, 35, 12, key="head"):
        d.line("mast", "-7 -11 -14 -20", 2.3)
        d.oval("beacon", "accent", -14, -20, 3)
        d.box("case", "base", -25, -15, 50, 31, 8)
        d.box("display", "cream", -20, -10, 40, 21, 6, material="glass")
        _face(d, 0, 0, 10, "sleep")
    for i, (x, y, n) in enumerate([(74, 24, 6), (81, 10, 10)]):
        d.line(
            "sleep",
            [(x, y), (x + n, y), (x, y + n), (x + n, y + n)],
            2.3,
            "secondary",
            purpose="symbol",
            key=f"zz{i}",
        )


def scout_bot(d):
    _start(d)
    for x, y in [(26, 75), (51, 78), (76, 75)]:
        d.oval("pad", "secondary", x, y, 7, 6)
    d.draw("hull", "base", "10 67 Q12 52 42 49 Q84 47 90 67 C94 83 5 83 10 67")
    d.line("shaft", "50 31 50 15", 2.8)
    with d.group(50, 16, -7, key="rotor"):
        for side in (-1, 1):
            with d.group(flip=side, key=f"blade{side}"):
                d.draw("paddle", "water", "1 -2 Q23 -7 31 -3 Q36 2 26 3 2 2")
        d.oval("hub", "accent", 0, 0, 5)
    d.draw("dome", "secondary", "27 55 C20 14 77 14 73 55 Q48 65 27 55")
    d.oval("scope", "shade", 53, 43, 12.5)
    d.oval("lens", "water", 53, 43, 9.5, material="glass")
    d.oval("eye", "ink", 55, 43, 6, purpose="symbol")
    d.oval("catchlight", "glint", 57, 40.5, 2)
    for i in range(5):
        d.oval(
            "lamp",
            "accent" if i % 2 else "gold",
            23 + i * 13.5,
            68 - abs(i - 2) * 1.8,
            2.6,
            purpose="accent",
        )
    _arm(d, "30 60 Q17 57 15 43", 3.8)
    _claw(d, 15, 44, 175, 0.84)
    _arm(d, "70 60 Q84 55 84 39", 3.8, key="right")
    _claw(d, 84, 40, 185, 0.84, key="right hand")


def drummer_bot(d):
    _start(d)
    _boots(d, 50, 14, 61, 91)
    d.box("body", "secondary", 30, 36, 40, 36, 10)
    with d.group(50, 26, -3, key="head"):
        d.box("ears", "accent", -26, -3, 52, 13, 5)
        d.box("head", "base", -21, -10, 42, 26, 9)
        _face(d, 0, 3, 10, "laugh")
        d.draw("cap", "secondary", "-18 -7 -17 -16 Q0 -20 17 -16 18 -7")
        d.box("visor", "accent", -21, -10, 42, 5, 2.4)
        d.oval("insignia", "gold", 0, -11, 4.2)
    with d.group(50, 64, 4, key="drum"):
        d.box("barrel", "accent", -23, -8, 46, 22, 4)
        d.oval("base", "secondary", 0, 13, 23, 4)
        d.line(
            "laces",
            "-21 -5 -14 11 -7 -3 0 12 7 -3 14 11 21 -5",
            1.8,
            "cream",
            purpose="structure",
        )
        d.oval("rim", "gold", 0, -8, 24, 6.8)
        d.oval("skin", "cream", 0, -9, 20, 4.4)
    for s in (-1, 1):
        with d.group(50, 49, flip=s, key=f"arm{s}"):
            _arm(d, "18 -7 Q37 -7 32 6")
            d.line(
                "stick",
                "34 6 14 0" if s == 1 else "34 6 38 -15",
                2.8,
                "shade",
                purpose="structure",
            )
            d.oval("mallet", "gold", 14 if s == 1 else 38, 0 if s == 1 else -15, 3.6)
            d.oval("hand", "gold", 32, 6, 5.5)
    d.line("sound ray", "79 29 85 24", 2.3, "accent", purpose="accent")
    d.line("sound ray", "81 36 91 36", 2.3, "accent", purpose="accent")


def _note(d, x, y, angle, key):
    with d.group(x, y, angle, key=key):
        d.line("stem", "0 0 0 -12 6 -9", 2.45, "accent", purpose="symbol")
        d.oval("note", "accent", -3, 0, 4.2, 3.4, purpose="accent")


def music_bot(d):
    _start(d)
    _note(d, 14, 37, -9, "low")
    _note(d, 84, 23, 11, "high")
    _arm(d, "33 58 Q19 67 16 52", 4.2)
    _arm(d, "67 58 Q82 61 85 42", 4.2, key="right")
    _claw(d, 16, 53, 172, 0.82)
    _claw(d, 85, 42, 200, 0.86, key="right hand")
    d.oval("wheel", "shade", 50, 80, 12.5)
    d.oval("hub", "accent", 50, 82, 6.3)
    d.oval("bolt", "gold", 50, 82, 2.5)
    d.draw("body", "secondary", "31 48 Q47 43 69 48 68 65 C66 81 34 81 32 66")
    d.box("equalizer", "cream", 36, 52, 28, 16, 5)
    for i, h in enumerate((4, 9, 12, 6, 9)):
        x = 40 + 5 * i
        d.line(
            "level",
            [(x, 65), (x, 65 - h)],
            2.4,
            "accent" if i % 2 else "shade",
            purpose="symbol",
            key=f"bar{i}",
        )
    with d.group(49, 33, -8, key="head"):
        d.line("band", "-27 0 C-26 -33 26 -33 27 0", 4.4, "shade", purpose="structure")
        d.box("head", "base", -24, -16, 48, 32, 13)
        d.box("mask", "shade", -20, -10, 40, 21, 9, material="glass")
        for s in (-1, 1):
            with d.group(flip=s, key=f"ear{s}"):
                d.box("earmuff", "accent", 21, -7, 9, 18, 4)
                d.line("eye", "6 1 Q10 -6 14 1", 2.2, "glint", purpose="symbol")
        d.line("smile", "-3 3 Q0 7 3 3", 1.6, "glint", purpose="symbol")


def bee_bot(d):
    _start(d)
    with d.group(51, 48, 9, key="flight"):
        for s in (-1, 1):
            with d.group(flip=s, key=f"wing{s}"):
                d.draw(
                    "upper wing",
                    "water",
                    "14 7 C30 -19 48 -21 39 -1 Q35 9 14 11",
                    material="glass",
                )
                d.draw(
                    "lower wing",
                    "cream",
                    "16 11 Q42 5 37 20 Q28 31 16 11",
                    material="glass",
                )
                d.line("vein", "22 6 34 -6", 1.2, "shade", purpose="ornament")
                d.line("mast", "10 -20 Q12 -28 17 -36", 2.3)
                d.oval("bead", "secondary", 17, -36, 3.5)
        d.draw("stinger", "shade", "-6 31 0 42 7 31")
        d.draw("abdomen", "base", "-19 -3 Q-28 34 0 36 Q28 34 19 -3")
        d.draw("band", "secondary", "-21 9 Q0 13 21 9 20 17 Q0 21 -20 17")
        d.draw(
            "band", "secondary", "-17 24 Q0 28 17 24 Q13 31 10 31 -10 31 Q-15 29 -17 24"
        )
        _heart(d, 0, 14, 0.66)
        d.box("head", "base", -25, -28, 50, 33, 14)
        d.box("panel", "cream", -21, -21, 42, 22, 9)
        _face(d, 0, -11, 11, "wink")
        d.oval("hand", "accent", -18, 5, 4.5)
        d.oval("hand", "accent", 18, 5, 4.5)


def skater_bot(d):
    _start(d)
    with d.group(52, 80, -6, key="board"):
        for s in (-1, 1):
            d.oval("wheel", "shade", s * 21, 6, 5.3)
            d.oval("axle", "gold", s * 21, 6, 2)
        d.draw(
            "deck",
            "accent",
            "-37 -5 Q-27 -1 -20 -2 22 -2 Q32 -2 38 -8 Q42 -1 31 3 -28 3 Q-39 1 -37 -5",
        )
    d.line("leg", "40 57 30 68 37 78", 6, "shade", purpose="structure")
    d.line("leg", "53 56 64 66 65 74", 6, "shade", purpose="structure")
    d.box("shoe", "gold", 27, 71, 17, 9, 4)
    d.box("shoe", "gold", 57, 68, 18, 8, 3)
    _arm(d, "34 44 Q18 48 14 58")
    _claw(d, 14, 57, 5, 0.86)
    _arm(d, "62 42 Q81 45 83 29", 5, key="right")
    _claw(d, 83, 31, 198, 0.91, key="right hand")
    with d.group(46, 47, -12, key="rider"):
        d.box("body", "secondary", -17, -10, 34, 26, 6)
        d.draw("flash", "gold", "-1 -6 8 -6 2 1 8 1 -6 13 -2 5 -8 5", material="mark")
        d.box("ears", "accent", -26, -24, 52, 12, 5)
        d.box("head", "base", -21, -32, 42, 25, 8)
        _face(d, 0, -19, 10)
        d.draw("helmet", "accent", "-22 -23 Q-21 -38 0 -38 Q21 -38 22 -23")
        d.box("visor", "gold", -28, -27, 49, 5, 2)


def windup_bot(d):
    _start(d)
    _boots(d, 50, 13, 68)
    d.line("key", "50 24 50 13", 2.8, "shade", key="spindle")
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"arm{s}"):
            _arm(d, "20 54 Q43 56 35 38")
            _claw(d, 35, 39, 160, 1)
            d.oval("shoulder", "secondary", 22, 54, 5.5)
            d.oval("bow", "accent", 6.4, 13, 6.5)
            d.oval("cutout", "cream", 6.4, 13, 3.1)
    d.box("neck", "shade", 43, 35, 14, 17, 3)
    d.box("cabinet", "base", 25, 43, 50, 30, 6)
    d.box("inset", "cream", 31, 49, 24, 18, 3, material="inlay")
    _heart(d, 43, 58, 0.94)
    for i in range(3):
        d.oval(
            "switch",
            "accent" if i == 0 else "shade",
            64,
            51 + i * 7,
            2.25,
            purpose="accent",
        )
    with d.group(50, 32, key="head"):
        d.box("receivers", "secondary", -23, -5, 46, 10, 4)
        d.box("head", "base", -19, -11, 38, 23, 5)
        _face(d, 0, -1, 10)


def bulb_bot(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50 + s * 19, 83, key=f"caster{s}"):
            d.box("shin", "shade", -3, -14, 6, 12, 2)
            d.oval("wheel", "secondary", 0, 1, 7)
            d.oval("hub", "gold", 0, 1, 3)
    d.box("baseplate", "secondary", 22, 63, 56, 13, 5)
    d.box("shell", "base", 18, 33, 64, 38, 10)
    with d.group(50, 19, key="idea"):
        d.box("socket", "shade", -5, 8, 10, 9, 2)
        d.draw(
            "bulb",
            "gold",
            "-6 10 C-6 6 -11 6 -11 -1 C-11 -15 11 -15 11 -1 C11 6 6 6 6 10",
        )
        d.line("filament", "-2 9 -4 -2 0 1 4 -2 2 9", 1.3, purpose="symbol")
        for i in (-1, 1):
            d.line("glow", [(i * 15, -6), (i * 20, -10)], 2, "accent", purpose="accent")
            d.line("glow", [(i * 15, 3), (i * 22, 4)], 2, "accent", purpose="accent")
    d.line("bridge", "35 52 Q50 45 65 52", 3, "shade")
    for s in (-1, 1):
        with d.group(50 + s * 17, 51, key=f"lens{s}"):
            d.oval("rim", "shade", 0, 0, 14)
            d.oval("lens", "cream", 0, 0, 11.2, material="glass")
            d.oval("eye", "ink", -s, 0, 3, 3.9, purpose="symbol")
            d.oval("catchlight", "glint", -s - 1, -1.4, 1.1)
    d.line("smile", "46 59 Q50 65 54 59", 1.8, purpose="symbol")


def spring_bot(d):
    _start(d)
    with d.group(48, 66, key="spring"):
        d.box("foot", "secondary", -15, 19, 30, 7, 3)
        d.line(
            "spring",
            "0 0 C18 1 15 10 0 9 C-14 8 -15 1 1 3 C17 5 17 17 0 16 C-15 15 -14 8 0 10 C16 12 14 20 0 21",
            2.65,
            "shade",
            purpose="structure",
        )
    _arm(d, "35 39 17 46 22 60", 3.7)
    d.oval("elbow", "accent", 17, 46, 3.7)
    _claw(d, 22, 59, -24, 0.91)
    _arm(d, "63 38 80 47 85 32", 3.7, key="right")
    d.oval("elbow", "accent", 80, 47, 3.7)
    _claw(d, 85, 33, 188, 0.91, key="right hand")
    d.box("body", "base", 31, 30, 35, 38, 7)
    d.oval("dial", "cream", 48.5, 50, 13.5, material="inlay")
    for i in range(8):
        a = i * pi / 4
        d.oval(
            "tick",
            "ink",
            48.5 + 10.5 * cos(a),
            50 + 10.5 * sin(a),
            0.88,
            purpose="ornament",
            key=f"tick{i}",
        )
    d.line("hands", "48.5 42 48.5 50 54 54", 2, purpose="symbol")
    d.oval("axis", "accent", 48.5, 50, 2.3)
    with d.group(48, 22, 5, key="head"):
        d.box("receiver", "secondary", -24, -5, 48, 10, 4)
        d.box("head", "base", -20, -11, 40, 23, 7)
        _face(d, 0, 0, 10, "laugh")


def tank_bot(d):
    _start(d)
    _treads(d, 46, 80, 5, 1.11)
    _arm(d, "26 48 Q10 49 14 64")
    _claw(d, 14, 63, -5, 0.87)
    _arm(d, "67 44 Q89 42 86 22", 5, key="right")
    _claw(d, 86, 24, 180, 0.94, key="right hand")
    for sign in (-1, 1):
        with d.group(46, 32, flip=sign, key=f"sensor{sign}"):
            d.line("mast", "11 -9 16 -21", 2.2)
            d.oval("bead", "accent", 16, -21, 3.2)
    d.draw("dome", "base", "24 38 C24 6 68 6 68 38")
    _face(d, 46, 26, 10)
    d.box("cabinet", "secondary", 20, 34, 52, 38, 6)
    d.box("grid", "water", 25, 41, 20, 23, 2, material="glass")
    for j in (1, 2):
        x = 25 + j * 6.67
        y = 41 + j * 7.67
        d.line(
            "grille",
            [(x, 42), (x, 63)],
            1.1,
            "shade",
            key=f"col{j}",
            purpose="ornament",
        )
        d.line(
            "grille",
            [(26, y), (44, y)],
            1.1,
            "shade",
            key=f"row{j}",
            purpose="ornament",
        )
    _meter(d, 58, 49, 0.75)
    for i in range(3):
        d.oval(
            "button",
            "accent" if i == 0 else "cream",
            52 + i * 6,
            60,
            2.1,
            purpose="accent",
        )


def orbit_bot(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50 + s * 11, 82, key=f"wheel{s}"):
            d.box("shin", "accent", -4, -15, 8, 15, 2)
            d.oval("tire", "shade", 0, 1, 9)
            d.oval("hub", "secondary", 0, 1, 5)
            d.oval("nut", "cream", 0, 1, 2.1)
    _arm(d, "32 48 Q17 51 14 64", 5.5, "accent")
    _arm(d, "67 47 Q79 47 85 57", 5.5, "accent", key="right")
    _claw(d, 14, 63, 15, 0.89)
    _claw(d, 85, 56, -8, 0.89, key="right")
    d.box("torso", "base", 29, 42, 42, 30, 7)
    d.box("panel", "secondary", 34, 50, 32, 16, 3)
    _meter(d, 46, 60, 0.83)
    for y in (55, 61):
        d.oval("switch", "gold", 61, y, 1.85)
    with d.group(50, 27, -7, key="helmet"):
        d.box("headset", "secondary", -31, -6, 62, 15, 6)
        d.oval("shell", "base", 0, 0, 27, 20)
        d.oval("visor", "shade", 0, 0, 21, 14.5, material="glass")
        for s in (-1, 1):
            d.oval("eye", "glint", s * 10, 1, 2.3, 3, purpose="symbol")
        d.line("smile", "-4 3 Q0 8 4 3", 1.9, "glint", purpose="symbol")
        d.line("glare", "-14 -6 Q-9 -11 -4 -10", 1.5, "glint", purpose="ornament")


def plug_bot(d):
    _start(d)
    _treads(d, 42, 81, 5, 1.02)
    _arm(d, "20 47 Q10 49 11 68", 4.7)
    d.box("mitt", "secondary", 7, 63, 10, 11, 4)
    _arm(d, "66 47 Q87 51 84 30", 5, key="right")
    with d.group(84, 24, 8, key="plug"):
        for x in (-4, 4):
            d.box("pin", "shade", x - 1.45, -15, 2.9, 13, 1.2)
        d.box("casing", "accent", -8, -6, 16, 12, 4)
        d.box("flange", "secondary", -9, -7, 18, 4, 1.8)
        d.box("sleeve", "shade", -3.5, 5, 7, 6, 1.8)
    d.box("body", "base", 18, 25, 50, 50, 12)
    d.box("screen", "cream", 23, 29, 40, 19, 7, material="glass")
    _face(d, 43, 37, 10, "wink")
    d.box("battery", "shade", 27, 53, 29, 15, 3.5)
    d.box("terminal", "shade", 55, 57, 4.5, 7, 1.8)
    for x in [30, 38, 46]:
        d.box("charge", "glint", x, 56, 6, 9, 1.8, purpose="symbol")
    d.draw("flash", "gold", "41 7 50 7 44 14 50 14 36 25 39 17 34 17", material="mark")


def tripod_bot(d):
    _start(d)
    for i, dx in enumerate((-23, 0, 23)):
        with d.group(50 + dx, 55, -dx * 0.34, key=f"spring{i}"):
            d.draw("leg", "base", "-5 0 5 0 3 21 0 25 -3 21")
            for y in (9, 14, 19):
                d.line("rib", [(-3, y), (3, y)], 1.3, "ink", purpose="ornament")
            d.oval("wheel", "shade", 0, 25, 5.2)
            d.oval("hub", "accent", 0, 25, 2.3)
    for s in (-1, 1):
        with d.group(50, 36, flip=s, key=f"ear{s}"):
            d.line(
                "spring",
                "28 0 C38 0 38 9 34 9 C27 8 31 -7 41 0",
                2.25,
                "shade",
                purpose="structure",
            )
            d.oval("cap", "accent", 41, 0, 3.2)
    d.box("cabin", "base", 21, 16, 58, 43, 12)
    d.box("mask", "cream", 28, 24, 44, 28, 8, material="glass")
    _face(d, 50, 39, 12, "wink", 1.15)
    d.box("bumper", "secondary", 18, 53, 64, 9, 4)
    for x in (25, 75):
        d.oval("lamp", "gold", x, 57, 2.75, purpose="accent")


def coil_bot(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"side{s}"):
            d.box("leg", "shade", 6, 64, 8, 19, 3)
            d.box("boot", "secondary", 4, 79, 14, 11, 4)
            d.line(
                "lead",
                "24 22 C26 14 31 14 31 19 C31 24 39 24 39 16",
                2.2,
                "shade",
                purpose="structure",
            )
            d.oval("bead", "accent", 39, 14, 3.9)
            _arm(d, "17 47 Q31 48 36 58")
            _claw(d, 36, 58, -12, 0.82)
    d.box("neck", "shade", 42, 28, 16, 19, 4)
    d.draw(
        "body",
        "base",
        "28 66 31 47 Q32 41 39 41 61 41 Q68 41 69 47 72 66 Q72 71 67 71 33 71 Q28 71 28 66",
    )
    d.box("speaker", "cream", 36, 48, 28, 15, 3, material="inlay")
    for i in range(4):
        d.line("slot", [(41 + 3.4 * i, 52), (41 + 3.4 * i, 59)], 1.4)
    d.oval("dial", "accent", 58, 55, 3.4)
    d.box("head", "base", 23, 13, 54, 23, 7)
    d.box("visor", "shade", 28, 17, 44, 15, 5, material="glass")
    for x in (37, 63):
        d.oval("lamp", "glint", x, 24, 2.1, 3, purpose="symbol")
    d.line("smile", "47 25 Q50 30 53 25", 1.65, "glint", purpose="symbol")


def page_bot(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"side{s}"):
            _coil(d, 10, 70, 15, "leg")
            _arm(d, "14 52 Q31 54 32 72", 4.8)
            _claw(d, 32, 71, 0, 0.87)
    d.draw(
        "stand",
        "secondary",
        "25 89 Q28 82 44 82 56 82 Q71 82 75 89 Q76 92 72 92 28 92 Q24 92 25 89",
    )
    d.box("chest", "secondary", 33, 39, 34, 34, 6)
    d.oval("dial", "cream", 50, 58, 10)
    d.line("task", "44 57 49 62 57 53", 2.3, "leaf", purpose="symbol")
    d.box("ears", "accent", 18, 24, 64, 14, 5)
    d.box("back", "base", 23, 12, 54, 32, 6)
    d.box("paper", "cream", 26, 15, 48, 27, 4)
    d.line("rule", "27 23 72 23", 1.6, "water", purpose="ornament")
    for i in range(6):
        d.box("ring", "shade", 29 + 7.7 * i, 8, 3.3, 11, 1.65, key=f"ring{i}")
    _face(d, 50, 31, 12)


def crown_bot(d):
    _start(d)
    for i, x in enumerate((29, 50, 71)):
        with d.group(x, 83, key=f"wheel{i}"):
            d.box("leg", "secondary", -3, -19, 6, 19, 2)
            d.oval("tire", "shade", 0, 0, 9.25)
            d.oval("hub", "gold", 0, 0, 5.9)
            d.oval("nut", "accent", 0, 0, 2.2)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"arm{s}"):
            _arm(d, "22 55 Q35 60 36 42", 3.9)
            _claw(d, 36, 42, 188, 0.83)
    d.box("cabinet", "base", 25, 43, 50, 27, 4)
    for x in (32, 39, 46):
        d.line("grill", [(x, 49), (x, 65)], 2, "shade", purpose="ornament")
    _heart(d, 60, 55, 0.93)
    d.box("head", "base", 29, 21, 42, 24, 7)
    for s in (-1, 1):
        d.oval("ear", "secondary", 50 + s * 21, 33, 5.5)
        d.oval("ear cap", "gold", 50 + s * 21, 33, 2.1)
    _face(d, 50, 33, 10)
    d.draw("crown", "gold", "36 24 33 11 43 17 50 7 57 17 67 11 64 24")
    d.draw("gem", "accent", "46 19 50 15 54 19 50 23")


def wheel_bot(d):
    _start(d)
    d.box("tyre", "shade", 37, 65, 26, 27, 12)
    d.oval("rim", "cream", 50, 80, 8)
    d.oval("axle", "accent", 50, 80, 4.4)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"arm{s}"):
            _arm(d, "22 50 C33 50 37 44 37 33")
            _claw(d, 37, 34, 187, 0.91)
    d.line("mast", "50 24 50 12", 2.6)
    d.oval("beacon", "accent", 50, 11, 3.6)
    d.box("ears", "secondary", 24, 25, 52, 13, 5)
    d.box("head", "base", 29, 19, 42, 25, 7)
    _face(d, 50, 30, 10, "laugh")
    d.box("body", "secondary", 25, 42, 50, 29, 6)
    d.draw("panel", "base", "25 62 25 48 Q25 42 31 42 62 42 Q66 42 68 44")
    for y in (51, 57, 63):
        d.box("indicator", "gold", 63, y, 5, 3.4, 1, purpose="accent")
    d.draw("play", "cream", "42 53 42 66 54 59", material="mark", purpose="symbol")


def visor_bot(d):
    _start(d)
    _treads(d, 50, 82, 4)
    _coil(d, 50, 60, 17, "stem")
    _arm(d, "30 46 C14 46 13 55 13 64", 4.3)
    _claw(d, 13, 64, 0, 0.84)
    _arm(d, "70 44 Q87 40 86 23", 4.3, key="right")
    _claw(d, 86, 24, 177, 0.87, key="right")
    for s in (-1, 1):
        d.line("aerial", [(50 + s * 11, 23), (50 + s * 16, 11)], 1.9)
        d.oval("node", "accent", 50 + s * 16, 11, 3.4)
    d.draw("roof", "base", "26 38 C25 8 76 8 74 38")
    d.box("visor", "shade", 25, 26, 50, 13, 6, material="glass")
    for x in (39, 61):
        d.oval("eye", "glint", x, 32.5, 2, 3, purpose="symbol")
    d.line("smile", "47 33 Q50 37 53 33", 1.6, "glint", purpose="symbol")
    d.box("body", "base", 25, 38, 50, 25, 6)
    d.box("display", "cream", 31, 43, 24, 15, 3, material="inlay")
    d.line("scan", "34 52 39 52 41 46 45 55 48 50 52 50", 1.5, "ink", purpose="symbol")
    for y in (46, 54):
        d.oval("switch", "accent", 65, y, 2.6)


def glass_bot(d):
    _start(d)
    for s in (-1, 1):
        with d.group(50, 0, flip=s, key=f"piston{s}"):
            _coil(d, 13, 66, 18, "ankle")
            d.box("foot", "accent", 6, 82, 15, 8, 4)
            d.line("arm", "20 46 33 48 36 66", 4, "secondary", purpose="structure")
            d.oval("joint", "accent", 31, 47, 5)
            _claw(d, 36, 66, -4, 0.8)
    d.draw("dome", "water", "31 41 31 30 C31 2 69 2 69 30 69 41", material="glass")
    d.oval("pilot", "cream", 50, 30, 13, 12)
    _face(d, 50, 29, 6, "smile", 0.84)
    d.box("rim", "secondary", 28, 37, 44, 7, 3)
    d.box("shell", "base", 24, 43, 52, 27, 7)
    _meter(d, 39, 58, 0.9)
    for i in range(4):
        d.line(
            "vent",
            [(54 + 4 * i, 50), (54 + 4 * i, 63)],
            1.8,
            "shade",
            purpose="ornament",
        )


def screen_bot(d):
    _start(d)
    _treads(d, 49, 82, 5)
    _arm(d, "24 56 Q10 53 13 39", 4.5)
    _claw(d, 13, 40, 195, 0.84)
    _arm(d, "74 54 Q88 52 87 39", 4.5, key="right")
    _claw(d, 87, 39, 172, 0.86, key="right")
    d.line("aerial", "43 30 34 15", 2.4)
    d.oval("bead", "gold", 34, 14, 3.4)
    d.box("tv", "secondary", 21, 26, 57, 49, 9)
    d.box("screen", "cream", 25, 32, 49, 30, 6, material="glass")
    _face(d, 50, 47, 11, "wink", 1.27)
    for i in range(3):
        d.oval("button", "accent" if i == 0 else "gold", 33 + i * 8, 68, 2)
    for y in (66, 70):
        d.line("grill", [(59, y), (70, y)], 1.3, "cream", purpose="ornament")
    with d.group(69, 18, 6, key="chat"):
        d.draw(
            "bubble",
            "base",
            "-15 -6 Q-15 -10 -10 -10 11 -10 Q16 -10 16 -5 16 4 Q16 9 11 9 0 9 -7 15 -6 9 -11 9 Q-15 9 -15 4",
        )
        for x in (-8, 0, 8):
            d.oval("dot", "ink", x, 0, 1.95, purpose="symbol")
