# Text-to-Video MVP Design Doc

Date: 2026-05-03
Status: MVP design approved for implementation
Owner: JKevinXu / Hermes Agent

## 1. Goal

Build a small, runnable text-to-video MVP that converts a written prompt into a short MP4 video using deterministic local rendering. The MVP should not depend on proprietary video-generation APIs. It should demonstrate the product loop end-to-end: prompt in, storyboard generated, video rendered, downloadable MP4 out.

## 2. Non-goals

- No photorealistic diffusion video generation in the MVP.
- No user accounts, billing, queues backed by Redis, or cloud storage.
- No licensed stock footage search.
- No GPU requirement.
- No complex timeline editor.

## 3. Target user journey

1. User opens a local web UI.
2. User enters a prompt such as: "Launch teaser for a calm AI journaling app".
3. User chooses duration and style.
4. Backend creates a simple storyboard: title card, three beat cards, closing CTA.
5. Renderer creates animated scenes with gradient backgrounds, text overlays, subtle motion, and an audio-free MP4.
6. UI polls job status and shows a download / preview link when done.

## 4. MVP architecture

```
Browser UI
  | POST /api/jobs {prompt, duration_seconds, style}
  v
FastAPI backend
  | creates Job object in in-memory store
  | schedules background render task
  v
Storyboard planner
  | turns prompt into 3-5 scene descriptions
  v
FFmpeg renderer
  | Pillow generates PNG frames
  | ffmpeg encodes frames to MP4
  v
Local output directory (/outputs)
  | GET /outputs/{job_id}.mp4
```

## 5. Components

### 5.1 API server

Technology: FastAPI + Pydantic.

Endpoints:

- `GET /health`
  - Returns `{ "ok": true }`.
- `POST /api/jobs`
  - Input: `prompt`, `duration_seconds`, `style`.
  - Returns job id and initial status.
- `GET /api/jobs/{job_id}`
  - Returns status: `queued`, `rendering`, `done`, or `failed`.
  - Includes output URL on success and error message on failure.
- `GET /`
  - Serves the MVP web UI.
- `GET /outputs/{filename}`
  - Serves generated MP4 files.

### 5.2 Storyboard planner

Inputs:

- prompt: user text
- duration_seconds: integer, 4-20 seconds
- style: one of `cinematic`, `startup`, `minimal`, `playful`

Output:

- A list of scenes with duration, headline, subline, palette, and motion hint.

Implementation approach:

- Deterministic, dependency-light prompt parsing.
- Split prompt into meaningful phrases.
- Generate one intro scene, 2-3 body scenes, and one CTA scene.
- Keep text short enough to fit video frames.

### 5.3 Renderer

Technology: Pillow + ffmpeg subprocess.

Rendering strategy:

- Frame size: 1280x720.
- FPS: 24 by default.
- For each scene, generate frames with:
  - animated gradient background
  - title/subtitle text
  - progress bar
  - simple geometric accents
- Write frames to a temporary directory.
- Call ffmpeg to encode H.264 MP4.
- Clean up temporary frames after success.

### 5.4 Frontend

Technology: static HTML/CSS/JS.

UI elements:

- Prompt textarea.
- Duration slider/input.
- Style select.
- Generate button.
- Job status panel.
- Video preview and download link.

## 6. Data model

```python
class CreateJobRequest(BaseModel):
    prompt: str
    duration_seconds: int = 8
    style: str = "cinematic"

class Job(BaseModel):
    id: str
    prompt: str
    style: str
    duration_seconds: int
    status: Literal["queued", "rendering", "done", "failed"]
    output_url: str | None = None
    error: str | None = None
```

## 7. Repository layout

```
text-to-video-mvp/
  docs/
    DESIGN.md
    plans/
      2026-05-03-text-to-video-mvp.md
  src/text_to_video_mvp/
    __init__.py
    app.py
    models.py
    planner.py
    renderer.py
  static/
    index.html
  tests/
    test_api.py
    test_planner.py
    test_renderer.py
  outputs/.gitkeep
  pyproject.toml
  README.md
  .gitignore
  .github/workflows/ci.yml
```

## 8. Quality bar

- Unit tests for storyboard generation.
- API tests for health endpoint and job creation validation.
- Renderer smoke test that creates a small MP4 and verifies it is non-empty.
- README with local run instructions.
- GitHub Actions CI running tests on push.

## 9. Risks and mitigations

- Risk: ffmpeg missing on developer machine.
  - Mitigation: startup/runtime error explains installation requirement; CI installs ffmpeg.
- Risk: generated text overflows frame.
  - Mitigation: wrap text and cap scene text length.
- Risk: in-memory jobs vanish on restart.
  - Mitigation: acceptable for MVP; document limitation.
- Risk: rendering is slow for long videos.
  - Mitigation: duration capped to 20 seconds.

## 10. Acceptance criteria

- `pytest` passes locally.
- `python -m text_to_video_mvp.renderer --prompt "Hello world" --out /tmp/demo.mp4` creates a playable MP4.
- `uvicorn text_to_video_mvp.app:app --reload` starts a web app.
- A user can generate and download an MP4 from the browser UI.
- Project is committed and pushed to GitHub.
