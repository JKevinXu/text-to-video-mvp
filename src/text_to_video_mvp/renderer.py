"""Frame renderer and ffmpeg encoder for the text-to-video MVP."""
from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

from .planner import Scene, make_storyboard

DEFAULT_SIZE = (1280, 720)
DEFAULT_FPS = 24


def _hex_to_rgb(value: str) -> Tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _gradient(size: Tuple[int, int], colors: Sequence[str], offset: float) -> Image.Image:
    """Create an animated gradient cheaply by drawing low-res then upscaling."""
    width, height = size
    low_w, low_h = max(32, width // 8), max(18, height // 8)
    c1, c2, c3 = [_hex_to_rgb(c) for c in colors]
    img = Image.new("RGB", (low_w, low_h))
    px = img.load()
    for y in range(low_h):
        for x in range(low_w):
            t = (x / low_w * 0.65 + y / low_h * 0.35 + offset) % 1.0
            if t < 0.5:
                k = t * 2
                rgb = tuple(int(c1[i] * (1 - k) + c2[i] * k) for i in range(3))
            else:
                k = (t - 0.5) * 2
                rgb = tuple(int(c2[i] * (1 - k) + c3[i] * k) for i in range(3))
            px[x, y] = rgb
    return img.resize((width, height), Image.Resampling.BICUBIC)


def _draw_centered(draw: ImageDraw.ImageDraw, xy: Tuple[int, int], text: str, font, fill: str, max_width: int, line_gap: int = 10) -> None:
    avg_char = max(8, int(getattr(font, "size", 24) * 0.55))
    wrapped = textwrap.wrap(text, width=max(8, max_width // avg_char)) or [text]
    line_boxes = [draw.textbbox((0, 0), line, font=font) for line in wrapped]
    heights = [b[3] - b[1] for b in line_boxes]
    total_h = sum(heights) + line_gap * (len(wrapped) - 1)
    y = xy[1] - total_h // 2
    for line, box, h in zip(wrapped, line_boxes, heights):
        w = box[2] - box[0]
        draw.text((xy[0] - w // 2, y), line, font=font, fill=fill)
        y += h + line_gap


def render_scene_frame(scene: Scene, progress: float, size: Tuple[int, int] = DEFAULT_SIZE) -> Image.Image:
    img = _gradient(size, scene.palette, offset=progress * 0.08 + scene.index * 0.07)
    draw = ImageDraw.Draw(img, "RGBA")
    width, height = size

    # Animated translucent geometry gives motion without needing source footage.
    accent = _hex_to_rgb(scene.palette[2])
    drift = int(math.sin(progress * math.tau) * 36)
    draw.ellipse((width - 360 + drift, 80, width + 120 + drift, 560), fill=(*accent, 70))
    draw.rounded_rectangle((70, 70, width - 70, height - 70), radius=32, outline=(255, 255, 255, 70), width=3)
    draw.rectangle((0, height - 10, int(width * progress), height), fill=(*accent, 220))

    title_font = _font(68, bold=True)
    sub_font = _font(34, bold=False)
    y_shift = int((1 - math.cos(progress * math.pi)) * -18)
    _draw_centered(draw, (width // 2, height // 2 - 42 + y_shift), scene.headline, title_font, "white", width - 220)
    _draw_centered(draw, (width // 2, height // 2 + 86 + y_shift), scene.subline, sub_font, "#e5e7eb", width - 260)
    draw.text((92, 92), f"Scene {scene.index}", font=_font(24), fill=(255, 255, 255, 180))
    return img


def render_video(prompt: str, out: Path | str, duration_seconds: int = 8, style: str = "cinematic", fps: int = DEFAULT_FPS, size: Tuple[int, int] = DEFAULT_SIZE) -> Path:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required to render MP4 videos. Install ffmpeg and retry.")

    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scenes = make_storyboard(prompt, duration_seconds=duration_seconds, style=style)

    with tempfile.TemporaryDirectory(prefix="ttv_frames_") as tmp:
        frames_dir = Path(tmp)
        frame_index = 0
        for scene in scenes:
            frame_count = max(1, int(scene.duration_seconds * fps))
            for i in range(frame_count):
                progress = i / max(1, frame_count - 1)
                frame = render_scene_frame(scene, progress, size=size)
                frame.save(frames_dir / f"frame_{frame_index:05d}.png")
                frame_index += 1

        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(frames_dir / "frame_%05d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(out_path),
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {result.stderr[-1000:]}")
    return out_path


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a prompt into a deterministic MP4 video.")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--duration", type=int, default=8)
    parser.add_argument("--style", default="cinematic")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS)
    args = parser.parse_args(list(argv) if argv is not None else None)
    path = render_video(args.prompt, args.out, duration_seconds=args.duration, style=args.style, fps=args.fps)
    print(path)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
