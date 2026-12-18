"""One-time image descriptions with a vision model (any OpenAI-compatible endpoint).

    python -m agent.vision                 # dry run: lists images and what is already cached
    python -m agent.vision --yes           # describe uncached images (calls the API)

Settings (repo-root .env, separate from the main LLM):
  VISION_API_KEY    API key (GROQ_API_KEY also accepted)
  VISION_MODEL      a vision model id, e.g. inkling-2-small on Cerebras
  VISION_BASE_URL   default https://api.groq.com/openai/v1
  VISION_RPM        client-side request cap, default 60

Each description is cached by the image's SHA-256 under .cache/vision/, so an image is
described once whatever its path, and reruns make no calls. load_descriptions() reads the
cache only (never calls the API) and maps dataset media paths to descriptions for the writer.
Every API call goes into the usage ledger like the main model's calls.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
from pathlib import Path

from .config import load_dotenv, work_root
from .data import dataset_dir
from .llm import RateLimiter
from .usage import UsageLedger

CACHE_DIR: Path | None = None  # default: <work root>/.cache/vision (tests may override)
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")
PROMPT = (
    "This image is an ad creative. Describe only what is visible, for a marketer deciding "
    "what to keep or test: the people (pose, expression, what they hold), the product and "
    "objects, the setting and background, any on-image text copied exactly, logos, and the "
    "layout (what is in the foreground and where the eye goes first). No guesses about "
    "intent or performance. At most 120 words."
)


def _host_label(base_url: str) -> str:
    """api.cerebras.ai -> cerebras, api.groq.com -> groq."""
    from urllib.parse import urlparse

    host = (urlparse(base_url).hostname or "").split(".")
    return host[-2] if len(host) >= 2 else "vision"


def _cache_dir() -> Path:
    return CACHE_DIR if CACHE_DIR is not None else work_root() / ".cache" / "vision"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def image_paths(folder: Path | None = None) -> list[str]:
    """Dataset-relative media paths (as ads.media_path stores them) of every image."""
    folder = Path(folder) if folder else dataset_dir()
    media = folder / "media"
    return sorted(p.relative_to(folder).as_posix() for p in media.rglob("*")
                  if p.suffix.lower() in IMAGE_EXT)


def cached(media_path: str, folder: Path | None = None) -> dict | None:
    folder = Path(folder) if folder else dataset_dir()
    p = _cache_dir() / f"{_sha(folder / media_path)}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def load_descriptions(folder: Path | None = None) -> dict[str, str]:
    """media_path -> description, from the cache only. Never calls the API."""
    out = {}
    for mp in image_paths(folder):
        c = cached(mp, folder)
        if c:
            out[mp] = c["description"]
    return out


class VisionClient:
    def __init__(self, responder=None, usage: UsageLedger | None = None):
        load_dotenv()
        self.model = os.environ.get("VISION_MODEL", "").strip()
        self.base_url = os.environ.get("VISION_BASE_URL", "https://api.groq.com/openai/v1")
        self.limiter = RateLimiter(float(os.environ.get("VISION_RPM", "60")))
        self.provider = _host_label(self.base_url)
        self.usage = usage
        if responder is not None:
            self._call = responder
            return
        key = (os.environ.get("VISION_API_KEY") or os.environ.get("GROQ_API_KEY") or "").strip()
        if not key or not self.model:
            raise SystemExit("Set VISION_API_KEY (or GROQ_API_KEY) and VISION_MODEL in .env.")
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url=self.base_url, timeout=60, max_retries=2)

        def call(data_uri: str):
            # Reasoning models (inkling-2-small) spend tokens thinking first: low effort and a
            # roomy cap, or the answer is cut off empty (finish_reason "length").
            r = client.chat.completions.create(
                model=self.model, temperature=0, max_tokens=3000, reasoning_effort="low",
                messages=[{"role": "user", "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "image_url", "image_url": {"url": data_uri}}]}])
            u = r.usage
            return (r.choices[0].message.content or "").strip(), \
                getattr(u, "prompt_tokens", 0) or 0, getattr(u, "completion_tokens", 0) or 0
        self._call = call

    def describe(self, media_path: str, folder: Path | None = None) -> dict:
        folder = Path(folder) if folder else dataset_dir()
        path = folder / media_path
        hit = cached(media_path, folder)
        if hit:
            if self.usage:
                self.usage.record(provider=self.provider, model=hit["model"], tag=f"vision:{media_path}",
                                  cached=True, replayed_input_tokens=hit["input_tokens"],
                                  replayed_output_tokens=hit["output_tokens"])
            return hit
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        uri = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"
        self.limiter.wait()
        t0 = time.perf_counter()
        text, tin, tout = self._call(uri)
        if not text:  # never cache an empty answer; a rerun will try again
            if self.usage:
                self.usage.record(provider=self.provider, model=self.model,
                                  tag=f"vision:{media_path}", cached=False, error="empty",
                                  input_tokens=tin, output_tokens=tout)
            raise RuntimeError(f"empty description for {media_path}")
        rec = {"media_path": media_path, "sha256": _sha(path), "model": self.model,
               "description": text, "input_tokens": tin, "output_tokens": tout}
        _cache_dir().mkdir(parents=True, exist_ok=True)
        (_cache_dir() / f"{rec['sha256']}.json").write_text(json.dumps(rec, ensure_ascii=False),
                                                         encoding="utf-8")
        if self.usage:
            self.usage.record(provider=self.provider, model=self.model, tag=f"vision:{media_path}",
                              cached=False, ms=round((time.perf_counter() - t0) * 1000),
                              input_tokens=tin, output_tokens=tout)
        return rec


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Describe dataset images once, with caching.")
    ap.add_argument("--yes", action="store_true", help="actually call the vision API")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--show", action="store_true", help="print each new description")
    args = ap.parse_args(argv)
    paths = image_paths()[: args.limit]
    todo = [p for p in paths if not cached(p)]
    print(f"{len(paths)} images, {len(paths) - len(todo)} cached, {len(todo)} to describe")
    if not args.yes:
        for p in todo[:10]:
            print(f"  would describe {p}")
        print("dry run: pass --yes to call the vision API")
        return 0
    usage = UsageLedger(time.strftime("%Y%m%d-%H%M%S-vision"))
    vc = VisionClient(usage=usage)
    print(f"model {vc.model} at {vc.base_url}")
    for i, p in enumerate(todo, 1):
        try:
            rec = vc.describe(p)
        except RuntimeError as exc:
            print(f"  [{i}/{len(todo)}] {exc}")
            continue
        print(f"  [{i}/{len(todo)}] {p}: {rec['input_tokens']}/{rec['output_tokens']} tokens")
        if args.show:
            print(f"    {rec['description']}")
    print(f"usage ledger: {usage.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
