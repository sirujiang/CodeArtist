---
name: codeartist
description: Create original stills, storyboards and animation with CodeArtist, or compare styles on one authored scene. Use codeartist-style-lab for new styles.
---

# Paint with CodeArtist

Follow the setup in the repository AGENTS.md. If installed separately, locate the checkout via CODEARTIST_ROOT or the user's workspace. Use paths relative to that root. Read the request for subject, action, mood, aspect ratio and duration. Choose a style from README.md when unspecified. Verify IDs with `python -m artstyle styles`.

## Author a scene

Write a new Python file in work/. This minimal static example illustrates the interface. Replace its content with original geometry for the request.

```python
from artstyle import Scene

def build_scene(t, *, size, seed, color_weight):
    s = Scene(size=size, t=t, seed=seed, color_weight=color_weight)
    with s.object("environment", "sky", "sky", object_id="sky"):
        s.rect(0, 0, 1000, 562.5, "#26356f", id="sky/base")
    with s.object("lighting", "moon", "glass", object_id="moon", surface="light"):
        s.ell(710, 150, 65, 65 * .5625 * size[0] / size[1], "#ffe4a5", id="moon/disc")
    with s.object("landscape", "hill", "stone", object_id="ridge", surface="ground"):
        s.poly([(0,310),(360,235),(790,410),(1000,290),(1000,563),(0,563)],
               "#425961", id="ridge/front")
    return s
```

The world is 1000 by 562.5 units. Compensate vertical radii and offsets for other aspect ratios as above. Layer background, far shapes, subjects, then details. Also use s.line(points, width, color, id=...) and s.text_box(text, box, color, id=..., font=path). Use unique stable operation IDs and semantic surfaces such as sky, water, vegetation, ground, architecture, character, cloth, metal, food, glass, graphic and light. Use color_role="eye", "contour", "shadow" or "highlight" on groups when needed. Reduce object color_weight for identity-critical details. Keep style decisions out of scene code.

For motion, use t in seconds. Parent limbs and props to shared pivots. Keep contacts, stable geometry IDs, deterministic seeds and occlusions coherent. Inspect start, middle, end and contact frames. For loops use a periodic phase and exclude the duplicate endpoint.

## Render and review

For the example saved as work/scene.py use these commands.

```sh
python -m artstyle create work/scene.py --style starry_night --size 640x360 --output work/proof.png
python -m artstyle create work/scene.py --style all --size 384x216 --output "work/proofs/{style}.png"
python -m artstyle create work/scene.py --style lashley --time 1 --size 1920x1080 --output work/frame.png
python -m artstyle create work/scene.py --style lashley --size 1280x720 --duration 4 --fps 24 --workers 2 --output work/clip.mp4
```

Animate the geometry before exporting video. MP4 is silent and needs even dimensions. Preview first and adjust silhouette, contrast and composition. For comparisons keep scene, time, size and seed fixed. Always inspect before delivery. Do not embed reference artwork or bypass the selected renderer.
