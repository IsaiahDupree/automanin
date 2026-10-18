from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, Optional, Literal
from threading import Lock

Status = Literal["queued", "running", "completed", "failed"]


class JobManager:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        self._jobs: Dict[str, Dict[str, Any]] = {}

    def job_dir(self, job_id: str) -> Path:
        return self.base_dir / job_id

    def _status_path(self, job_id: str) -> Path:
        return self.job_dir(job_id) / "status.json"

    def create(self, job_id: str, initial: Dict[str, Any]) -> None:
        jd = self.job_dir(job_id)
        jd.mkdir(parents=True, exist_ok=True)
        with self._lock:
            self._jobs[job_id] = initial.copy()
        self._write(job_id)

    def update(self, job_id: str, **fields: Any) -> None:
        with self._lock:
            data = self._jobs.get(job_id) or self._read(job_id) or {}
            data.update(fields)
            self._jobs[job_id] = data
        self._write(job_id)

    def get(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            data = self._jobs.get(job_id)
        if data is None:
            data = self._read(job_id)
            if data is not None:
                with self._lock:
                    self._jobs[job_id] = data
        return data

    def _read(self, job_id: str) -> Optional[Dict[str, Any]]:
        p = self._status_path(job_id)
        if not p.exists():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return None

    def _write(self, job_id: str) -> None:
        p = self._status_path(job_id)
        with self._lock:
            data = self._jobs.get(job_id, {})
        try:
            p.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass
