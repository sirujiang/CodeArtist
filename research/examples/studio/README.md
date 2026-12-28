# The Little Painter

The dog, the easel and the landscape on the canvas are one editable drawing. The reference guided the reconstruction. The program never needs the original image or a rendered background.

Run these commands from the repository root after installing `research/requirements.txt`.

```sh
python research/examples/studio/artist.py --all --width 1440
python research/examples/studio/artist.py --style tonal --hue 218 --out out/blue
python research/examples/studio/artist.py --style paper_gouache
python research/examples/studio/artist.py --config research/examples/studio/juniper.json --out out/juniper
```

Open `out/studio/` for the eight built-in editions and the custom gouache example. The blue and Juniper runs have separate folders. A width of 1440 yields a 1440 × 960 PNG. The gallery uses compressed WebP previews.

## What to edit

- [artist.py](artist.py) assembles the objects, assigns material roles and selects a medium. [drawing.py](drawing.py) turns paths and groups into drawing operations.
- [painter.py](painter.py) draws the dog, brush and palette. [easel.py](easel.py) draws the frame and landscape. [materials.py](materials.py) adds the books, rolled paper and supplies.
- [edition.py](edition.py) adjusts brush sizes for an illustration with many small parts. The eight built-in renderers draw the 126 main shapes. A [detail pass](../../detail.py) handles 904 finer marks with the medium’s pigments, clipping and occlusion. A narrow ink line can lose a small highlight that survives in watercolor.
- [Paper Gouache](paper_gouache.py) is a separate worked example with its own [brush and palette](paper_gouache.json). [Juniper](juniper.json) changes its colors.

To verify the drawing independently, copy only the Python and JSON files under `research/` into an empty working directory, preserving their paths. With the dependencies installed, run the first command there. It needs no website assets, network connection or reference files. For a different subject, use the [redraw skill](../../../skills/codeartist-research-redraw/SKILL.md) to author a new scene first.
