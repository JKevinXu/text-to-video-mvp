from pathlib import Path

from text_to_video_mvp.renderer import render_video


def test_render_video_creates_non_empty_mp4(tmp_path: Path):
    out = tmp_path / "demo.mp4"
    render_video("Tiny renderer smoke test", out, duration_seconds=4, style="minimal", fps=4, size=(320, 180))
    assert out.exists()
    assert out.stat().st_size > 1000
