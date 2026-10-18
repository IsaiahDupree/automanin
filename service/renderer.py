from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from pathlib import Path
from typing import Dict, Any, Optional

import requests

from .models import RenderRequest
from .codegen import build_manim_code
from .job_manager import JobManager


QUALITY_FLAGS = {
    "low": "-pql",
    "medium": "-pqm",
    "high": "-pqh",
}


def _ensure_dirs(job_dir: Path) -> Dict[str, Path]:
    tmp = job_dir / "tmp"
    art = job_dir / "artifacts"
    tmp.mkdir(parents=True, exist_ok=True)
    art.mkdir(parents=True, exist_ok=True)
    return {"tmp": tmp, "art": art}


def _run_manim(code_path: Path, scene: str, width: int, height: int, quality: str, cwd: Path, log_path: Path) -> Optional[Path]:
    quality_flag = QUALITY_FLAGS.get(quality, "-pqm")

    cmd = [
        sys.executable,
        "-m",
        "manim",
        quality_flag,
        "-r",
        f"{width},{height}",
        str(code_path.name),
        scene,
        "-o",
        "video.mp4",
        "--disable_caching",
    ]

    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            check=True,
        )
        log_path.write_text(result.stdout + "\n\n" + result.stderr)
    except subprocess.CalledProcessError as e:
        log_path.write_text((e.stdout or "") + "\n\n" + (e.stderr or ""))
        return None

    # Manim writes into media/videos/<module>/<resolution>/video.mp4 under cwd
    media_dir = cwd / "media" / "videos"
    if not media_dir.exists():
        # Fallback: check cwd
        candidate = cwd / "video.mp4"
        return candidate if candidate.exists() else None

    mp4 = None
    for p in media_dir.rglob("video.mp4"):
        mp4 = p
        break
    return mp4


def _probe_duration_ffprobe(path: Path) -> Optional[float]:
    try:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(r.stdout.strip())
    except Exception:
        return None


def _download_audio(url: str, out_dir: Path) -> Optional[Path]:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        # Try to infer extension from URL
        suffix = ".mp3"
        for ext in (".mp3", ".wav", ".m4a", ".aac", ".ogg"):
            if url.lower().split("?")[0].endswith(ext):
                suffix = ext
                break
        dest = out_dir / f"narration{suffix}"
        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        return dest
    except Exception:
        return None


def _synthesize_tts(text: str, out_path: Path, engine: str = "gtts") -> Optional[Path]:
    try:
        if engine == "gtts":
            from gtts import gTTS

            tts = gTTS(text=text, lang="en", slow=False)
            tts.save(str(out_path))
            return out_path
        elif engine == "default":
            import pyttsx3

            engine = pyttsx3.init()
            engine.save_to_file(text, str(out_path))
            engine.runAndWait()
            return out_path
        else:
            return None
    except Exception:
        return None


def _mux_audio(video: Path, audio: Path, out_path: Path, log_path: Path) -> Optional[Path]:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video),
        "-i",
        str(audio),
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-shortest",
        str(out_path),
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
        log_path.write_text(log_path.read_text() + "\n\n" + r.stdout + "\n" + r.stderr)
        return out_path
    except subprocess.CalledProcessError as e:
        log_path.write_text(log_path.read_text() + "\n\n" + (e.stdout or "") + "\n" + (e.stderr or ""))
        return None


def render_job(job_id: str, req: RenderRequest, jm: JobManager, pre_audio_path: Optional[Path] = None) -> None:
    job_dir = jm.job_dir(job_id)
    paths = _ensure_dirs(job_dir)
    tmp, art = paths["tmp"], paths["art"]
    log_path = job_dir / "render.log"

    try:
        jm.update(job_id, status="running")

        # 1) Prepare audio if provided (pre-uploaded path or URL) or synthesize via TTS
        audio_path: Optional[Path] = None
        audio_duration: Optional[float] = None

        if pre_audio_path and pre_audio_path.exists():
            # Copy pre-uploaded audio into artifacts dir to keep job self-contained
            ext = pre_audio_path.suffix or ".mp3"
            audio_path = art / f"narration{ext}"
            shutil.copy2(pre_audio_path, audio_path)
            audio_duration = _probe_duration_ffprobe(audio_path)
        elif getattr(req, "audio_url", None):
            audio_path = _download_audio(req.audio_url, art)
            if audio_path and audio_path.exists():
                audio_duration = _probe_duration_ffprobe(audio_path)
        elif req.tts is not None:
            narration_text = req.tts.text or (req.prompt if req.tts.use_prompt else None)
            if narration_text:
                audio_path = art / ("narration.mp3" if req.tts.voice == "gtts" else "narration.wav")
                if _synthesize_tts(narration_text, audio_path, engine=req.tts.voice):
                    audio_duration = _probe_duration_ffprobe(audio_path)
                else:
                    audio_path = None

        # 2) Generate code. If audio duration known, pad only the difference
        pad_seconds: Optional[float] = None
        if audio_duration is not None:
            # Rough baseline timing from current template (no transcript text)
            # Title: 0.8 + 0.4, Outro: 0.6 + 0.2 => 2.0s
            base_no_bullets = 2.0
            # Bullets: + (1.2 + 0.8) => 4.0s total
            base_with_bullets = 4.0
            baseline = base_with_bullets if (req.key_concepts and len(req.key_concepts) > 0) else base_no_bullets
            pad_seconds = max(0.0, audio_duration - baseline)

        code, scene = build_manim_code(req, target_duration_s=pad_seconds)
        code_path = tmp / "scene.py"
        code_path.write_text(code, encoding="utf-8")

        # 3) Render video
        mp4_path = _run_manim(
            code_path=code_path,
            scene=scene,
            width=req.width,
            height=req.height,
            quality=req.quality,
            cwd=tmp,
            log_path=log_path,
        )
        if not mp4_path or not mp4_path.exists():
            jm.update(job_id, status="failed", error="Manim rendering failed")
            return

        # Copy to artifacts
        out_video = art / "video.mp4"
        out_video.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mp4_path, out_video)

        final_video = out_video

        # 4) If audio is present, mux
        if audio_path and audio_path.exists():
            muxed = art / "final.mp4"
            merged = _mux_audio(out_video, audio_path, muxed, log_path)
            if merged and merged.exists():
                final_video = merged

        outputs: Dict[str, Any] = {
            "video": str(final_video.resolve()),
            "raw_video": str(out_video.resolve()),
            "code_file": str(code_path.resolve()),
            "log": str(log_path.resolve()),
        }
        if audio_path and audio_path.exists():
            outputs["audio"] = str(audio_path.resolve())

        jm.update(
            job_id,
            status="completed",
            outputs=outputs,
        )

    except Exception as e:
        jm.update(job_id, status="failed", error=str(e))


def start_job(req: RenderRequest, jm: JobManager, pre_audio_path: Optional[Path] = None) -> str:
    job_id = uuid.uuid4().hex[:12]
    jm.create(job_id, {"status": "queued"})

    t = threading.Thread(target=render_job, args=(job_id, req, jm, pre_audio_path), daemon=True)
    t.start()

    return job_id
