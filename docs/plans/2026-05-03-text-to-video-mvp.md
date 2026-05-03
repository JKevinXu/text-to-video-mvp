# Text-to-Video MVP Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build a runnable text-to-video MVP that accepts a prompt, generates a simple storyboard, renders an animated MP4 locally, and exposes both CLI and web UI flows.

**Architecture:** FastAPI serves a static UI and JSON job API. A deterministic planner turns prompts into scene cards. A Pillow + ffmpeg renderer generates animated frames and encodes them into MP4 files in a local outputs directory.

**Tech Stack:** Python 3.10+, FastAPI, Pydantic, Pillow, pytest, ffmpeg, static HTML/CSS/JS.

---

### Task 1: Project metadata and dependency scaffold

**Objective:** Add Python packaging, gitignore, output directory placeholder, and README skeleton.

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `outputs/.gitkeep`
- Create: `README.md`

**Verification:** Run `python -m pip install -e .[dev]` successfully.

### Task 2: Storyboard planner

**Objective:** Implement deterministic prompt-to-scenes logic.

**Files:**
- Create: `src/text_to_video_mvp/planner.py`
- Create: `tests/test_planner.py`

**Verification:** Run `pytest tests/test_planner.py -v` and expect pass.

### Task 3: Renderer

**Objective:** Render a storyboard to MP4 using Pillow-generated PNG frames and ffmpeg.

**Files:**
- Create: `src/text_to_video_mvp/renderer.py`
- Create: `tests/test_renderer.py`

**Verification:** Run `python -m text_to_video_mvp.renderer --prompt "Hello world" --out /tmp/text-video-demo.mp4 --duration 4 --fps 8` and verify non-empty MP4.

### Task 4: API server

**Objective:** Add FastAPI app with health, job creation, job polling, static UI, and output serving.

**Files:**
- Create: `src/text_to_video_mvp/models.py`
- Create: `src/text_to_video_mvp/app.py`
- Create: `src/text_to_video_mvp/__init__.py`
- Create: `tests/test_api.py`

**Verification:** Run `pytest tests/test_api.py -v` and expect pass.

### Task 5: Static frontend

**Objective:** Add a minimal browser UI for prompt submission, polling, preview, and download.

**Files:**
- Create: `static/index.html`

**Verification:** Start `uvicorn text_to_video_mvp.app:app --reload` and open `http://127.0.0.1:8000`.

### Task 6: CI and documentation completion

**Objective:** Add GitHub Actions and complete README usage instructions.

**Files:**
- Create: `.github/workflows/ci.yml`
- Modify: `README.md`

**Verification:** Run `pytest` locally; push to GitHub and confirm CI starts.
