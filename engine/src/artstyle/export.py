"""Export a trusted Python scene with the same settings for stills and movies."""

import math
import os
import subprocess
import tempfile
from contextlib import closing
from pathlib import Path

from .api import list_styles
from .rendering.parallel import render_painters
from .scene.document import RenderJob, Scene


def _encode(frames, output, size, fps):
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as exc:
        raise RuntimeError(
            "MP4 requires imageio-ffmpeg. Install the engine[video] extra."
        ) from exc
    args = [
        get_ffmpeg_exe(),
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "%dx%d" % size,
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        try:
            with encoder.stdin:
                for frame in frames:
                    encoder.stdin.write(frame.tobytes())
        except BrokenPipeError as exc:
            raise RuntimeError(
                "Video encoding failed. See FFmpeg diagnostics above."
            ) from exc
        if encoder.wait():
            raise RuntimeError(f"FFmpeg exited with code {encoder.returncode}")


def export_scene(
    build_scene,
    style,
    output,
    *,
    size=(960, 540),
    time=0.0,
    duration=None,
    fps=24,
    seed=41,
    color_weight=1.0,
    workers=None,
):
    """Write PNG/JPEG or silent H.264 MP4. The builder receives seconds and keyword settings.

    MP4 samples t = time + i/fps, using the nearest whole frame count.
    Pass a trusted callable and guard multiprocessing with if __name__ == '__main__'.
    """
    if not callable(build_scene):
        raise TypeError("Expected build_scene(t, *, size, seed, color_weight)")
    if style not in list_styles():
        raise ValueError(f"Unknown style {style!r}")
    size = tuple(size)
    if len(size) != 2 or not all(type(n) is int and n >= 64 for n in size):
        raise ValueError("Expected WIDTHxHEIGHT, at least 64 pixels per side")
    if not math.isfinite(time) or time < 0 or not 0 <= color_weight <= 1:
        raise ValueError("Use nonnegative time and color_weight in [0, 1]")
    target = Path(output)
    ext = target.suffix.lower()
    movie = ext == ".mp4"
    if movie:
        if any(n % 2 for n in size):
            raise ValueError("MP4 requires even width and height")
        if (
            duration is None
            or not math.isfinite(duration)
            or duration <= 0
            or type(fps) is not int
            or fps < 1
        ):
            raise ValueError(
                "MP4 requires positive --duration in seconds and integer --fps"
            )
        count = max(1, math.floor(duration * fps + 0.5))
    elif ext not in (".png", ".jpg", ".jpeg") or duration is not None:
        raise ValueError(
            "Use .png or .jpg for one frame, .mp4 with --duration for animation"
        )

    def jobs():
        for i in range(count):
            yield RenderJob(scene_at(time + i / fps).document(), style, seed=seed)

    def scene_at(t):
        scene = build_scene(t, size=size, seed=seed, color_weight=color_weight)
        if not isinstance(scene, Scene) or tuple(scene.size) != size:
            raise ValueError(
                f"build_scene at t={t:g} must return a Scene of size {size}"
            )
        if scene.seed != seed or scene.color_weight != color_weight:
            raise ValueError("Pass seed and color_weight through to Scene")
        return scene

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        pending = Path(folder) / target.name
        if movie:
            with closing(render_painters(jobs(), workers=workers)) as frames:
                _encode(frames, pending, size, fps)
        else:
            image = scene_at(time).render(style).image
            image.save(
                pending, **({} if ext == ".png" else {"quality": 95, "subsampling": 0})
            )
        os.replace(pending, target)
    return target
