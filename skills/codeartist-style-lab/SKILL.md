---
name: codeartist-style-lab
description: Develop and validate a reusable CodeArtist style from a user-provided painting. Use codeartist to create artwork with existing styles.
---

# Develop a painting style

Follow AGENTS.md in a writable checkout and install the engine in editable mode. The developer may study the user's reference outside the checkout. Rendering must work without that file. Never embed a thumbnail, pixel array, image path, encoded picture or reconstructive spatial map.

## Observe and scaffold

1. Record three transferable traits and visible failure signs. Compare shadow and light families, edge hierarchy, mark length and direction, layering and texture at thumbnail and full size. Separate motifs from the painting method.
2. Choose a unique lowercase ID. Run the following from the checkout root, substituting the user's external file and your chosen name.

```sh
python skills/codeartist-style-lab/templates/new_style.py amber_dusk "/path/outside/repo/painting.jpg" --name "Amber Dusk"
python -m artstyle describe amber_dusk
```

The scaffold fits 32 aggregated Lab clusters, builds native pigments and a semantic policy under engine/src/artstyle/profiles/<id>/ and creates engine/src/artstyle/media/gallery/<id>.py. The gallery discovers the ID in a fresh process. The default brush is a starting point. It does not infer a complete painting method from a palette.

## Implement the medium

3. Edit the generated paint(p) function. Return an H by W by 3 RGB array in 0–255. Respect flat.get() for diagnostics. Inspect media/gallery/expressive.py for the shared Painter. Use p.rgb as the planned base, p.direction for edge tangents, p.dist for boundary protection, p.sky, p.water, p.lights and p.graphics for material response. p.u is width / 960. Use p.rng and p.noise for reproducible marks. p.strokes accepts a base, angle field in radians, length, width, density, angular spread and contrast. Tune pigment roles, direction fields, mark layers, edge preservation and texture to the observed traits. Avoid rules tied to a subject, specific object ID, scene name or fixed layout.
4. Follow the painting skill to render two unrelated procedural scenes and a motion sample. Keep time, seed and geometry fixed for comparisons. Inspect contours, accents, small objects and temporal stability. Compare scene.render(style, painterly=False) against the painted frame. Refine and repeat.
5. Verify from a fresh process with no access to reference files. Retain only the three JSON files and the new Python medium. Add its ID to the README list if shipping. Deliver file paths, preview, commands and limitations. Never delete or modify the user's reference.
