from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

class CreateJobRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=240)
    duration_seconds: int = Field(8, ge=4, le=20)
    style: str = Field("cinematic", pattern="^(cinematic|startup|minimal|playful)$")

class Job(BaseModel):
    id: str
    prompt: str
    style: str
    duration_seconds: int
    status: Literal["queued", "rendering", "done", "failed"] = "queued"
    output_url: Optional[str] = None
    error: Optional[str] = None
