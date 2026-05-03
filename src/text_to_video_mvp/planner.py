"""Deterministic prompt-to-storyboard planner for the text-to-video MVP."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List

SUPPORTED_STYLES = {"cinematic", "startup", "minimal", "playful"}

PALETTES: Dict[str, List[str]] = {
    "cinematic": ["#111827", "#4338ca", "#f59e0b"],
    "startup": ["#061826", "#0ea5e9", "#22c55e"],
    "minimal": ["#f8fafc", "#334155", "#0f172a"],
    "playful": ["#581c87", "#ec4899", "#facc15"],
}

MOTIONS = ["slow zoom", "left drift", "rise", "pulse", "parallax"]

@dataclass(frozen=True)
class Scene:
    index: int
    duration_seconds: float
    headline: str
    subline: str
    palette: List[str]
    motion: str

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "duration_seconds": self.duration_seconds,
            "headline": self.headline,
            "subline": self.subline,
            "palette": self.palette,
            "motion": self.motion,
        }


def normalize_style(style: str) -> str:
    style = (style or "cinematic").strip().lower()
    return style if style in SUPPORTED_STYLES else "cinematic"


def clean_prompt(prompt: str) -> str:
    cleaned = re.sub(r"\s+", " ", (prompt or "").strip())
    if not cleaned:
        raise ValueError("Prompt must not be empty")
    return cleaned[:240]


def _phrases(prompt: str) -> List[str]:
    parts = re.split(r"[,.;:!?\n]+|\b(?:and|with|for|that|then)\b", prompt, flags=re.I)
    phrases = [p.strip(" -") for p in parts if p.strip(" -")]
    if len(phrases) < 3:
        words = prompt.split()
        if len(words) <= 5:
            phrases = [prompt, "Turn the idea into motion", "Ready to share"]
        else:
            step = max(2, len(words) // 3)
            phrases = [" ".join(words[i:i+step]) for i in range(0, len(words), step)][:4]
    return phrases[:4]


def _title(text: str, max_chars: int = 34) -> str:
    text = text.strip().capitalize()
    return text if len(text) <= max_chars else text[: max_chars - 1].rstrip() + "…"


def make_storyboard(prompt: str, duration_seconds: int = 8, style: str = "cinematic") -> List[Scene]:
    """Create a short storyboard from text.

    The planner is intentionally deterministic so tests are stable and the MVP
    remains API-key-free. Durations are distributed evenly across 4-5 scenes.
    """
    prompt = clean_prompt(prompt)
    style = normalize_style(style)
    duration_seconds = min(20, max(4, int(duration_seconds)))
    phrases = _phrases(prompt)

    scene_texts = [
        ("Imagine", _title(prompt, 40)),
    ]
    for phrase in phrases[:3]:
        scene_texts.append((_title(phrase, 30), "Built from your prompt"))
    scene_texts.append(("Make it visible", "Generated locally as an MP4"))

    per_scene = round(duration_seconds / len(scene_texts), 2)
    palette = PALETTES[style]
    return [
        Scene(
            index=i,
            duration_seconds=per_scene,
            headline=headline,
            subline=subline,
            palette=palette,
            motion=MOTIONS[(i - 1) % len(MOTIONS)],
        )
        for i, (headline, subline) in enumerate(scene_texts, start=1)
    ]
