import pytest

from text_to_video_mvp.planner import make_storyboard, normalize_style


def test_make_storyboard_returns_bounded_scenes():
    scenes = make_storyboard("A launch teaser for an AI journaling app", duration_seconds=8, style="startup")
    assert 4 <= len(scenes) <= 5
    assert scenes[0].headline == "Imagine"
    assert all(scene.duration_seconds > 0 for scene in scenes)
    assert all(scene.palette == ["#061826", "#0ea5e9", "#22c55e"] for scene in scenes)


def test_prompt_must_not_be_empty():
    with pytest.raises(ValueError):
        make_storyboard("   ")


def test_unknown_style_falls_back_to_cinematic():
    assert normalize_style("unknown") == "cinematic"
