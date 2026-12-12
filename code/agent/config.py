"""Settings from environment variables (and an optional .env file). No secrets in code."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv(path: str | Path = ".env") -> None:
    """Minimal .env loader. Real environment variables always win."""
    p = Path(path)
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


def load_settings(dry_run: bool = False) -> Settings:
    load_dotenv()
    env = os.environ.get
    provider = "fake" if dry_run else env("LLM_PROVIDER", "openai").strip().lower()
    model = "fake-model" if provider == "fake" else env("LLM_MODEL", "").strip()
    if provider != "fake" and not model:
        raise SystemExit("LLM_MODEL is empty. Set it in .env, or use --dry-run.")
    cache = env("LLM_CACHE_DIR", ".cache/llm").strip()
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
    )
