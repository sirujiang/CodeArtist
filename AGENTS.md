# CodeArtist agent entry point

Work from the repository root. If the user simply asks you to set up CodeArtist, install it, list the styles and report readiness. For a creative request, proceed through rendering without making the user run commands.

1. Read [the painting skill](skills/codeartist/SKILL.md) for stills, video and style comparisons. Read [the style lab](skills/codeartist-style-lab/SKILL.md) to learn a new style or change its brushwork. For both, develop first, then render.
2. Use Python 3.10+ with pip. Reuse a working project environment or run `python -m venv .venv`. Use `.venv/bin/python` on Linux/macOS or `.venv/Scripts/python.exe` on Windows in place of `python` throughout. No shell activation is necessary.
3. Run `python -m pip install -e "./engine[video]"` once, then `python -m artstyle styles`. For still-only use without FFmpeg, install `-e ./engine`. A fresh checkout lists 24 styles. Check `python -c "import artstyle; print(artstyle.__file__)"` if another installation shadows this copy.
4. Create a new task directory in ignored `work/` for scene scripts and outputs. Preserve earlier work. Run trusted Python only. Read reference images only when developing a style with explicit user input. Never store originals in this repo.
5. Inspect rendered output. Deliver the editable source, media paths and a reproducible command. Mention limitations. Do not publish user artwork or push changes unless asked.
