"""Settings from environment variables (and an optional .env file). No secrets in code."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

def work_root() -> Path:
    """Folder for .env, output.csv, runs/ and .cache/: the repository root, or the folder
    code.zip was unpacked into (see agent.data.work_root_for)."""
    from .data import DatasetNotFoundError, work_root as _root

    try:
        return _root()
    except DatasetNotFoundError:  # no dataset yet: fall back to the repository layout
        return Path(__file__).resolve().parents[2]


def load_dotenv(path: str | Path | None = None) -> None:
    """Minimal .env loader. Real environment variables always win.

    Without a path: ./.env if present, else the .env in the work root.
    """
    p = Path(path) if path else (Path(".env") if Path(".env").exists() else work_root() / ".env")
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    provider: str = "fake"
    model: str = "fake-model"
    base_url: str | None = None
    temperature: float = 0.0
    max_retries: int = 3
    timeout_s: float = 60.0
    max_tokens: int = 1500
    cache_dir: Path | None = None
    workers: int = 4
    min_confidence: float = 0.55
    rpm: float | None = None  # client-side request cap (requests per minute); None = no cap


def load_settings(dry_run: bool = False) -> Settings:
    load_dotenv()
    env = os.environ.get
    provider = "fake" if dry_run else env("LLM_PROVIDER", "openai").strip().lower()
    model = "fake-model" if provider == "fake" else env("LLM_MODEL", "").strip()
    if provider != "fake" and not model:
        raise SystemExit("LLM_MODEL is empty. Set LLM_MODEL and the API key in .env (see "
                         ".env.example), or run with --no-llm for the deterministic baseline.")
    cache = env("LLM_CACHE_DIR", ".cache/llm").strip()
    if cache and not Path(cache).is_absolute():
        cache = str(work_root() / cache)  # same cache whatever the working directory
    rpm = env("LLM_RPM", "5").strip()
    return Settings(
        provider=provider,
        model=model,
        base_url=env("LLM_BASE_URL") or None,
        temperature=float(env("LLM_TEMPERATURE", "0")),
        max_retries=int(env("LLM_MAX_RETRIES", "3")),
        timeout_s=float(env("LLM_TIMEOUT_S", "60")),
        max_tokens=int(env("LLM_MAX_TOKENS", "1500")),
        cache_dir=Path(cache) if cache and provider != "fake" else None,
        workers=int(env("WORKERS", "4")),
        min_confidence=float(env("MIN_CONFIDENCE", "0.55")),
        rpm=float(rpm) if rpm and provider != "fake" else None,
    )
