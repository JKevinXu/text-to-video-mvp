# Text-to-Video MVP

A small, local-first text-to-video MVP. It converts a prompt into a short animated MP4 using deterministic storyboard planning, Pillow frame generation, and ffmpeg encoding.

This is intentionally not a photorealistic AI video model. It is an end-to-end product MVP for the workflow: prompt -> storyboard -> generated MP4 -> browser preview/download.

## Features

- FastAPI backend with job creation and status polling.
- Static browser UI.
- Deterministic prompt-to-storyboard planner.
- Local MP4 rendering with gradient motion graphics and text overlays.
- CLI renderer for quick smoke tests.
- Pytest coverage and GitHub Actions CI.

## Requirements

- Python 3.9+
- ffmpeg available on `PATH`

On macOS:

```bash
brew install ffmpeg
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .[dev]
```

## Run the web app

```bash
uvicorn text_to_video_mvp.app:app --reload
```

Open http://127.0.0.1:8000 and generate a video.

Generated MP4s are written to `outputs/` and served at `/outputs/{job_id}.mp4`.

## CLI render

```bash
python -m text_to_video_mvp.renderer   --prompt "Launch teaser for a calm AI journaling app"   --out /tmp/text-video-demo.mp4   --duration 8   --style cinematic
```

## Test

```bash
pytest -q
```

## Design docs

- `docs/DESIGN.md` — MVP design doc created before implementation.
- `docs/plans/2026-05-03-text-to-video-mvp.md` — implementation plan.

## MVP limitations

- Jobs are stored in memory and disappear on server restart.
- Rendering is local and CPU-bound.
- Videos have no audio track.
- Visuals are motion graphics, not generated photorealistic scenes.
