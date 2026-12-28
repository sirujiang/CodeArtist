ID = "winter_penguin"
COLORS = {
    "patch": "272640",
    "base": "3385c2",
    "secondary": "19548a",
    "water": "83d7ee",
    "gold": "ffb530",
    "cream": "fff8e9",
}


def draw(d):
    d.scene["category"] = "animal"
    d.draw("wing", "patch", "29 54 C20 54 11 35 6 43 C0 51 15 68 28 68")
    d.draw("wing", "patch", "71 54 C81 53 90 34 95 43 C100 51 85 68 72 68")
    d.draw(
        "body",
        "patch",
        "22 42 C22 11 78 11 78 42 Q78 48 75 54 C88 86 69 92 50 92 C29 92 12 86 25 54 Q22 49 22 42",
    )
    d.draw(
        "bib", "cream", "31 58 C35 51 65 51 69 58 C82 83 63 89 50 89 C35 89 20 82 31 58"
    )
    d.draw(
        "mask",
        "cream",
        "50 39 C40 22 25 37 29 48 C32 61 68 61 71 48 C75 36 60 23 50 39",
    )
    d.oval("eye", "ink", 40, 44, 2.85, 3.65)
    d.oval("eye", "ink", 60, 44, 2.85, 3.65)
    d.oval("cheek", "blush", 34, 49, 3.35, 2.1)
    d.oval("cheek", "blush", 66, 49, 3.35, 2.1)
    d.draw("beak", "gold", "45 49 Q50 43 55 49 Q50 56 45 49", purpose="symbol")
    d.line("smile", "46 49 Q50 50.6 54 49", 1.1, "ink")
    with d.group(key="cap", angle=8, x=51, y=26):
        d.draw("hat", "base", "-27 5 C-25 -17 -5 -20 15 -17 Q26 -9 27 5")
        d.line("seam", "-13 -5 Q-10 -14 0 -16", 1.65, "secondary")
        d.line("seam", "4 -5 Q6 -13 11 -16", 1.65, "secondary")
        d.draw(
            "pom",
            "cream",
            "12 -15 Q7 -18 12 -21 Q12 -25 17 -23 Q21 -26 23 -21 Q28 -20 25 -16 Q27 -12 22 -12 Q21 -8 17 -11 Q11 -9 12 -15",
        )
        d.draw(
            "brim",
            "secondary",
            "-29 4 Q-30 -2 -25 -3 Q0 -10 25 -3 Q30 -2 29 5 Q29 9 25 7 Q0 0 -25 7 Q-29 9 -29 4",
        )
        d.line("knit", "-20 -2 -21 4", 2.8, "base")
        d.line("knit", "-7 -4 -8 2", 2.8, "base")
        d.line("knit", "7 -4 6 2", 2.8, "base")
        d.line("knit", "20 -2 19 4", 2.8, "base")
    d.draw("tail", "secondary", "59 59 Q70 57 70 63 70 75 Q65 78 58 75 Q60 68 59 59")
    d.line("stripe", "60 69 Q64 71 69 70", 2.6, "water")
    d.line("tassel", "60 75 59 79", 2, "secondary")
    d.line("tassel", "64 76 64 80", 2, "secondary")
    d.line("tassel", "68 75 69 79", 2, "secondary")
    d.draw("scarf", "base", "24 52 Q50 61 76 52 Q81 55 76 62 Q50 71 24 62 Q20 58 24 52")
    d.line("stripe", "32 56 31 63", 3.4, "secondary")
    d.line("stripe", "44 58 43 65", 3.4, "secondary")
    d.line("stripe", "56 58 55 65", 3.4, "secondary")
    d.line("stripe", "68 56 67 63", 3.4, "secondary")
    d.draw(
        "foot",
        "gold",
        "25 87 Q22 82 27 82 Q29 78 32 81 Q37 79 38 88 Q39 95 31 93 Q24 92 25 87",
    )
    d.draw(
        "foot",
        "gold",
        "75 87 Q78 82 73 82 Q71 78 68 81 Q63 79 62 88 Q61 95 69 93 Q76 92 75 87",
    )
