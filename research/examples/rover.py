ID = "rover"
COLORS = {
    "base": "8bbdf2",
    "secondary": "4c79c5",
    "cream": "fff4d9",
    "shade": "203863",
    "ink": "172947",
    "accent": "f56846",
    "gold": "ffc245",
    "water": "74dce6",
    "patch": "283c57",
}


def draw(d):
    d.scene["category"] = "mechanical"
    with d.group(key="receiver"):
        d.draw("socket", "secondary", "64 45 68 30 74 30 78 45")
        d.line("support", "62 15 83 17 89 36", 1.05, "shade")
        d.line("strut", "72 27 83 17", 1.7, "shade")
        d.draw("dish", "base", "62 14 Q69 26 90 36 Q54 44 62 14")
        d.line("edge", "62 14 Q69 26 90 36", 1.7, "shade")
        d.oval("feed", "accent", 83, 17, 2.8)
        d.line("ping", "84 11.8 Q88 12 88.4 16", 1.2, "accent")
        d.line("echo", "84 7.5 Q92.3 8 92.6 16", 1.2, "accent")
    d.draw("mast", "secondary", "29 44 30 30 38 30 40 44")
    d.box("collar", "gold", 25, 39, 19, 6, 1.7)
    with d.group(key="camera", x=33, y=23, angle=-7):
        d.box("hinge", "accent", 17, -5.6, 8, 11.5, 2)
        d.box("housing", "cream", -21, -11, 42, 22, 5)
        with d.group(key="left_lens", x=-8.6):
            d.oval("rim", "water", 0, 0, 6.95)
            d.oval("eye", "ink", 0, 0, 5.25, purpose="symbol")
            d.oval("catchlight", "glint", -1.6, -1.6, 1.65, purpose="ornament")
        with d.group(key="right_lens", x=8.6):
            d.oval("rim", "water", 0, 0, 6.95)
            d.oval("eye", "ink", 0, 0, 5.25, purpose="symbol")
            d.oval("catchlight", "glint", -1.6, -1.6, 1.65, purpose="ornament")
    d.draw("gearbox", "shade", "19 56 83 56 74 69 29 69")
    d.draw(
        "rocker",
        "secondary",
        "17 78 30 60 70 60 84 78 78 80 66 67 53 67 53 79 47 79 47 67 34 67 22 80",
    )
    d.draw(
        "chassis",
        "gold",
        "12 43 89 43 Q93 43 91 47 86 59 Q85 62 81 62 21 62 Q18 62 16 59 9 47 Q7 43 12 43",
    )
    d.line("lip", "11 47 90 47", 1.15, "shade")
    d.box("panel", "secondary", 21, 50.6, 16, 7.3, 1.7)
    d.line("grid", "25 51 25 57.4", 0.85, "cream", purpose="ornament")
    d.line("grid", "29 51 29 57.4", 0.85, "cream", purpose="ornament")
    d.line("grid", "33 51 33 57.4", 0.85, "cream", purpose="ornament")
    d.line("vent", "47 51 45 57", 1.45, "ink")
    d.line("vent", "52 51 50 57", 1.45, "ink")
    d.line("vent", "57 51 55 57", 1.45, "ink")
    d.oval("status", "accent", 76, 54, 3.7)
    d.oval("lamp", "cream", 76, 54, 1.7, purpose="symbol")
    for x in (19, 50, 81):
        with d.group(x, 78, key=f"wheel_{x}"):
            d.draw(
                "tire",
                "patch",
                "11.65 0.0 12.37 1.39 12.14 2.77 11.0 3.85 10.5 5.05 10.54 6.62 9.73 7.76 8.24 8.24 7.26 9.11 6.62 10.54 5.4 11.22 3.85 11.0 2.59 11.36 1.39 12.37 0.0 12.45 -1.3 11.58 -2.59 11.36 -4.11 11.75 -5.4 11.22 -6.2 9.86 -7.26 9.11 -8.8 8.8 -9.73 7.76 -9.86 6.2 -10.5 5.05 -11.75 4.11 -12.14 2.77 -11.58 1.3 -11.65 0.0 -12.37 -1.39 -12.14 -2.77 -11.0 -3.85 -10.5 -5.05 -10.54 -6.62 -9.73 -7.76 -8.24 -8.24 -7.26 -9.11 -6.62 -10.54 -5.4 -11.22 -3.85 -11.0 -2.59 -11.36 -1.39 -12.37 -0.0 -12.45 1.3 -11.58 2.59 -11.36 4.11 -11.75 5.4 -11.22 6.2 -9.86 7.26 -9.11 8.8 -8.8 9.73 -7.76 9.86 -6.2 10.5 -5.05 11.75 -4.11 12.14 -2.77 11.58 -1.3",
            )
            d.oval("rim", "base", 0, 0, 7.7)
            d.oval("hub", "gold", 0, 0, 4)
            d.oval("lug", "shade", 0, 0, 1.75, purpose="ornament")
