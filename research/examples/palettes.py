"""Print one set of six icons in six Office hues using the built-in tonal renderer."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render import render

SUBJECTS = ('satchel', 'planet', 'reader_bot', 'plant_cell', 'penguin', 'blueprint')
INKS = {215: 'Blue', 0: 'Red', 80: 'Green', 265: 'Purple', 192: 'Aqua', 26: 'Orange'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/palettes"))
    parser.add_argument("--size", type=int, default=384)
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    if args.size < 1 or args.seed < 0:
        parser.error("Provide a positive size and a nonnegative seed")
    for hue, name in INKS.items():
        folder = args.out / str(hue)
        folder.mkdir(parents=True, exist_ok=True)
        for key in SUBJECTS:
            icon = render(key, args.size, "tonal", seed=args.seed, hue=hue)
            icon.save(folder / f"{key}.png")
        print(name, folder)


if __name__ == "__main__":
    main()
