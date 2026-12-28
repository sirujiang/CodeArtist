ID = "turtle_with_chick"
COLORS = {
    "base": "aec550",
    "leaf": "676526",
    "cream": "f7d594",
    "gold": "ffdf79",
    "accent": "e99620",
    "blush": "f9a28a",
    "ink": "29170c",
    "patch": "be771a",
}


def draw(d):
    d.scene["category"] = "animal"
    with d.group(key="far_legs"):
        d.draw(
            "far_back_leg",
            "base",
            "52.94 76.92 63.4 74.09 Q68.42 83.35 61.23 83.14 Q59.15 84.23 57.08 83.35 Q54.14 84.55 52.18 82.37",
        )
        d.line("toe", "57.08 83.35 57.19 82.37", 1.09, "ink", purpose="structure")
        d.line("toe", "61.23 83.14 61.12 82.37", 1.09, "ink", purpose="structure")
        d.draw(
            "far_foreleg",
            "base",
            "23.07 69.18 Q18.82 72.24 17.41 78.67 C14.25 81.28 15.34 85.86 18.93 84.77 Q20.13 86.73 23.18 85.75 Q30.16 87.71 31.14 79.21",
        )
        d.line(
            "toe",
            "18.93 84.66 Q18.61 83.14 19.7 82.59",
            1.09,
            "ink",
            purpose="structure",
        )
        d.line(
            "toe",
            "23.18 85.75 Q22.97 84.55 24.06 83.9",
            1.09,
            "ink",
            purpose="structure",
        )
    with d.group(key="near_leg_tail"):
        d.draw(
            "tail",
            "base",
            "81.39 67.77 Q87.06 68.75 89.46 65.91 C92.94 63.19 95.56 70.82 84.88 72.24",
        )
        d.draw(
            "near_back_leg",
            "base",
            "69.94 71.58 Q70.93 83.24 79.21 81.28 Q81.72 81.94 83.46 80.3 Q90.87 81.17 84.66 70.93",
        )
        d.line("toe", "79.21 81.28 78.99 79.32", 1.09, "ink", purpose="structure")
        d.line("toe", "83.46 80.3 83.13 78.23", 1.09, "ink", purpose="structure")
    with d.group(key="belly"):
        d.draw("plastron", "cream", "21.77 65.26 Q24.27 91.64 74.63 74.63 58.83 63.52")
        d.draw("neck", "base", "20.35 58.72 Q20.68 84.34 58.06 73.87 52.07 51.2")
    with d.group(key="carapace"):
        d.draw(
            "shell",
            "leaf",
            "19.04 70.49 C26.89 26.24 84.77 28.74 86.29 65.04 C80.52 77.36 52.18 75.62 40.62 62.43 Q29.18 64.17 20.24 72.89",
        )
        d.line(
            "seam",
            "44.66 45.53 Q50.76 45.31 53.92 46.84 60.13 39.75",
            1.09,
            "ink",
            purpose="structure",
        )
        d.line(
            "seam",
            "53.92 46.84 61.44 54.69 Q68.53 53.49 74.09 54.03 77.25 48.91 73.76 42.48",
            1.09,
            "ink",
            purpose="structure",
        )
        d.line("seam", "77.25 48.91 80.74 49.56", 1.09, "ink", purpose="structure")
        d.line(
            "seam",
            "74.2 54.03 Q78.23 60.46 76.92 68.2",
            1.09,
            "ink",
            purpose="structure",
        )
        d.line(
            "seam",
            "61.44 54.69 Q60.03 62.43 57.41 67.99",
            1.09,
            "ink",
            purpose="structure",
        )
        d.line("seam", "77.79 64.5 82.59 65.7", 1.09, "ink", purpose="structure")
        d.draw(
            "rim",
            "leaf",
            "40.3 59.37 Q43.24 55.89 47.05 59.59 C55.56 71.36 70.6 72.89 84.77 64.39 C88.04 61.77 91.64 67.55 86.08 71.26 C76.16 78.12 55.23 78.45 46.07 69.18 Q41.06 63.73 40.3 59.37",
        )
    with d.group(key="near_foreleg"):
        d.draw(
            "foreleg",
            "base",
            "41.06 63.63 Q45.53 70.82 52.07 73.65 52.83 84.66 Q52.4 88.59 48.25 87.82 Q45.64 89.68 42.8 88.04 Q37.14 88.91 37.46 83.35 Q37.24 75.62 39.53 72.34 42.69 68.2",
            material="mark",
        )
        d.line(
            "leg_contour",
            "40.84 62.53 Q45.75 70.82 52.07 73.65 52.83 84.66 Q52.4 88.59 48.25 87.82 Q45.64 89.68 42.8 88.04 Q37.14 88.91 37.46 83.35 Q37.24 75.62 39.53 72.34",
            1.42,
            "ink",
            purpose="structure",
        )
        d.line("toe", "42.8 88.04 43.02 85.43", 1.09, "ink", purpose="structure")
        d.line("toe", "48.25 87.82 47.71 85.21", 1.09, "ink", purpose="structure")
    with d.group(key="turtle_face"):
        d.draw(
            "head",
            "base",
            "8.36 47.6 C9.12 21.55 46.29 22.53 47.6 47.28 C49.23 70.82 6.07 73.22 8.36 47.6",
        )
        d.oval("cheek", "blush", 12.61, 50.76, 2.94, 2.29, material="mark")
        d.oval("cheek", "blush", 37.03, 52.94, 2.94, 2.29, material="mark")
        d.oval("eye", "ink", 16.53, 46.84, 2.29, 2.83, purpose="symbol")
        d.oval("eye", "ink", 33.43, 48.37, 2.29, 2.83, purpose="symbol")
        d.line(
            "smile",
            "20.35 51.63 Q21.22 54.25 23.73 52.62 Q26.02 54.91 27.87 52.29",
            1.31,
            "ink",
            purpose="symbol",
        )
    with d.group(key="chick"):
        d.draw(
            "foot",
            "accent",
            "57.95 38.88 60.24 39.54 Q62.32 42.48 59.81 42.48 58.72 41.93 Q57.08 43.35 56.43 41.93 Q56.21 40.74 57.95 39.97",
        )
        d.draw(
            "foot",
            "accent",
            "67.66 40.74 69.94 41.39 Q72.02 44.33 69.51 44.33 68.42 43.79 Q66.78 45.2 66.13 43.79 Q65.91 42.59 67.66 41.82",
        )
        d.draw(
            "chick",
            "gold",
            "53.59 22.75 Q55.12 12.94 65.48 12.72 Q67.11 9.56 68.53 12.18 Q70.71 10.11 70.82 12.94 Q73.21 12.5 71.69 15.01 C77.57 18.72 77.57 25.69 74.85 30.27 Q76.7 29.83 78.12 31.91 C81.28 28.96 82.59 33.43 80.41 35.07 Q81.06 38.99 78.34 38.56 C74.09 45.53 50.98 41.82 55.67 31.8 C52.18 30.6 49.56 24.82 53.59 22.75",
        )
        d.line(
            "wing",
            "69.18 35.72 C71.25 40.19 78.99 37.57 75.61 35.5 76.7 34.63",
            1.09,
            "patch",
            purpose="ornament",
        )
        d.oval("cheek", "blush", 54.58, 25.58, 2.07, 1.53, material="mark")
        d.oval("cheek", "blush", 69.07, 27.87, 2.07, 1.53, material="mark")
        d.oval("eye", "ink", 56.97, 23.4, 1.42, 1.53, purpose="symbol")
        d.oval("eye", "ink", 66.68, 24.93, 1.53, purpose="symbol")
        d.draw(
            "beak",
            "accent",
            "58.28 25.8 Q59.7 23.73 63.19 26.35 Q60.68 31.47 58.28 25.8",
        )
        d.line(
            "mouth", "58.5 25.8 Q60.68 27.87 63.08 26.46", 0.87, "ink", purpose="symbol"
        )
