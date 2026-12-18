"""One tiny model call to confirm the configured key, base URL and model work.

    python code/smoke_llm.py

Bypasses the response cache so the call really reaches the provider. Prints the
model, token counts and latency; the usage record goes to runs/<run_id>/usage.jsonl.
Never prints the API key.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent.config import load_settings, work_root  # noqa: E402
from agent.llm import LLMClient  # noqa: E402
from agent.run_log import RunLog  # noqa: E402
from agent.usage import UsageLedger  # noqa: E402


def main() -> int:
    s = dataclasses.replace(load_settings(), cache_dir=None)
    log = RunLog(root=work_root() / "runs", echo=False)
    usage = UsageLedger(log.run_id)
    client = LLMClient(s, log, usage=usage)
    print(f"provider={s.provider} model={s.model} base_url={s.base_url} rpm={s.rpm}")
    r, _ = client.chat("Reply with the single word OK.", [{"role": "user", "content": "ping"}],
                       tag="smoke")
    rec = usage.records[-1]
    print(f"reply={r.text.strip()[:40]!r} input_tokens={r.input_tokens} "
          f"output_tokens={r.output_tokens} ms={rec.get('ms')}")
    print(f"usage record: {usage.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
