# CodeArtist agent entry point

## CodeArtist Research · Illustrations and icons

Work from the repository root with Python 3.10+ and `python -m pip install -r research/requirements.txt` in a virtual environment. Use the bundled skill files directly.

- For text prompts, read [codeartist-research-draw](skills/codeartist-research-draw/SKILL.md). Use known IDs directly. For uncertain subjects, search with `python -X utf8 research/render.py --search satellite` before building new geometry.
- For a subject reference, read [codeartist-research-redraw](skills/codeartist-research-redraw/SKILL.md). Write one editable Python draw(d) function and reuse it for each style. Only run trusted Python files.
- For a medium reference, read [codeartist-research-style](skills/codeartist-research-style/SKILL.md). Develop and test the brush and palette separately from the subject.

Try `python research/render.py robot laptop panda --style tonal --hue 218`. Render only the requested subjects and styles. Inspect the final PNGs. Keep new .py drawings and export library Python source on request. Use `illustrate.py --proof` only for diagnostics. Keep private references out of the repository. Use [the examples](research/README.md) for multi-panel figures and detailed illustration. Only publish with explicit authorization.

## CodeArtist · Paintings and films

Work from the repository root. If the user simply asks you to set up CodeArtist, install it, list the styles and report readiness. For a creative request, proceed through rendering without making the user run commands.

1. Read [the painting skill](skills/codeartist/SKILL.md) for stills, video and style comparisons. Read [the style lab](skills/codeartist-style-lab/SKILL.md) to learn a new style or change its brushwork. For both, develop first, then render.
2. Use Python 3.10+ with pip. Reuse a working project environment or run `python -m venv .venv`. Use `.venv/bin/python` on Linux/macOS or `.venv/Scripts/python.exe` on Windows in place of `python` throughout. No shell activation is necessary.
3. Run `python -m pip install -e "./engine[video]"` once, then `python -m artstyle styles`. For still-only use without FFmpeg, install `-e ./engine`. A fresh checkout lists 24 styles. Check `python -c "import artstyle; print(artstyle.__file__)"` if another installation shadows this copy.
4. Create a new task directory in ignored `work/` for scene scripts and outputs. Preserve earlier work. Run trusted Python only. Read reference images only when developing a style with explicit user input. Never store originals in this repo.
5. Inspect rendered output. Deliver the editable source, media paths and a reproducible command. Mention limitations. Do not publish user artwork or push changes unless asked.
