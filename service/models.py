from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field


Quality = Literal["low", "medium", "high"]
ContentType = Literal["concept", "formula", "process", "example", "summary"]
Voice = Literal["gtts", "none", "default"]


class TTSConfig(BaseModel):
    text: Optional[str] = Field(
        default=None,
        description="Narration text to synthesize. If not provided and use_prompt is True, the request.prompt will be used.",
    )
    use_prompt: bool = Field(
        default=False,
        description="Use request.prompt as narration if text is not provided.",
    )
    voice: Voice = Field(default="gtts", description="TTS engine to use. 'gtts' recommended in Docker.")


class RenderRequest(BaseModel):
    title: str = Field(..., description="Short title for the scene. Used to name the Scene class.")
    prompt: str = Field(..., description="Content to render as educational animation.")
    key_concepts: List[str] = Field(default_factory=list, description="Key bullet points to include.")
    content_type: ContentType = Field(default="concept")

    width: int = Field(default=1920, ge=256, le=4096)
    height: int = Field(default=1080, ge=256, le=4096)
    quality: Quality = Field(default="medium")
    background_style: Optional[str] = Field(default=None, description="Optional style hint.")

    # External audio support (URL). If provided, the server will download and use
    # this audio instead of synthesizing TTS.
    audio_url: Optional[str] = Field(
        default=None,
        description="Optional URL to a pre-generated narration audio file (mp3/wav/m4a).",
    )

    tts: Optional[TTSConfig] = None


class RenderResponse(BaseModel):
    job_id: str
    status: Literal["queued", "running", "completed", "failed"]
    detail: Optional[str] = None
    outputs: Optional[Dict[str, Any]] = None


class JobStatus(BaseModel):
    job_id: str
    status: Literal["queued", "running", "completed", "failed"]
    error: Optional[str] = None
    outputs: Dict[str, Any] = Field(default_factory=dict)
