"""One wrapper around the model, whatever the provider.

- chat():        normalized messages + tools in, text + tool calls out.
- structured():  forces one tool call whose arguments must validate against a pydantic
                 model; on bad output it shows the model the validation error and retries.
- Transient errors (429, 5xx, timeouts) retry with exponential backoff and jitter.
- Successful responses are cached on disk by request hash: reruns are free and repeatable.
- Every call is logged with tokens, latency and attempts.

Normalized message shapes (provider adapters translate them):
  {"role": "user", "content": str}
  {"role": "assistant", "content": str, "tool_calls": [ToolCall, ...]}
  {"role": "tool", "tool_call_id": str, "name": str, "content": str}
"""
from __future__ import annotations

import hashlib
import inspect
import json
import random
import threading
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from .config import Settings
from .run_log import RunLog
from .usage import UsageLedger

T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    pass


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict[str, Any]


@dataclass
class ChatResponse:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class StructuredResult:
    value: Any
    attempts: int
    cached: bool
    input_tokens: int
    output_tokens: int


def inline_refs(schema: dict[str, Any]) -> dict[str, Any]:
    """Pydantic emits $defs/$ref; inline them so every provider accepts the schema."""
    defs = schema.pop("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                return walk(dict(defs[node["$ref"].split("/")[-1]]))
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(schema)


def tool_spec(name: str, description: str, model: type[BaseModel]) -> dict[str, Any]:
    return {"name": name, "description": description,
            "parameters": inline_refs(model.model_json_schema())}


def _is_transient(exc: Exception) -> bool:
    status = getattr(exc, "status_code", None) or getattr(getattr(exc, "response", None),
                                                          "status_code", None)
    if isinstance(status, int) and (status == 429 or status >= 500):
        return True
    name = type(exc).__name__
    return any(k in name for k in ("RateLimit", "Timeout", "Connection", "Overloaded",
                                   "InternalServer", "ServiceUnavailable"))


# ---------------------------------------------------------------- providers
Responder = Callable[[str, list[dict], list[dict], str | None], ChatResponse]


class _Sender:
    """Sends kwargs the installed SDK accepts, and drops a sampling parameter once if the
    model rejects it (some reasoning models refuse `temperature`). SDK versions differ."""

    def __init__(self, fn: Callable[..., Any]):
        self.fn = fn
        self.dropped: set[str] = set()
        try:
            params = inspect.signature(fn).parameters
            self.accepts = None if any(p.kind == p.VAR_KEYWORD for p in params.values()) \
                else set(params)
        except (TypeError, ValueError):
            self.accepts = None

    def __call__(self, **kwargs: Any) -> Any:
        kwargs = {k: v for k, v in kwargs.items() if k not in self.dropped
                  and (self.accepts is None or k in self.accepts)}
        try:
            return self.fn(**kwargs)
        except Exception as exc:
            msg = str(exc).lower()
            for opt in ("temperature", "top_p"):
                if opt in kwargs and opt in msg and getattr(exc, "status_code", 400) == 400:
                    self.dropped.add(opt)
                    return self(**kwargs)
            raise


class _OpenAIAdapter:
    def __init__(self, s: Settings):
        from openai import OpenAI  # lazy: only needed for this provider
        self.client = OpenAI(base_url=s.base_url, timeout=s.timeout_s, max_retries=0)
        self.s = s
        self._send: _Sender | None = None

    def __call__(self, system, messages, tools, force_tool):
        msgs: list[dict[str, Any]] = [{"role": "system", "content": system}]
        for m in messages:
            if m["role"] == "assistant":
                out: dict[str, Any] = {"role": "assistant", "content": m.get("content") or None}
                if m.get("tool_calls"):
                    out["tool_calls"] = [{"id": tc.id, "type": "function", "function": {
                        "name": tc.name, "arguments": json.dumps(tc.args)}} for tc in m["tool_calls"]]
                msgs.append(out)
            elif m["role"] == "tool":
                msgs.append({"role": "tool", "tool_call_id": m["tool_call_id"],
                             "content": m["content"]})
            else:
                msgs.append({"role": "user", "content": m["content"]})
        if self._send is None or self._send.fn != self.client.chat.completions.create:
            self._send = _Sender(self.client.chat.completions.create)
        # Newer OpenAI models want max_completion_tokens; older servers (Ollama) max_tokens.
        tok_key = ("max_completion_tokens" if (self._send.accepts is None
                   or "max_completion_tokens" in self._send.accepts) and not self.s.base_url
                   else "max_tokens")
        kwargs: dict[str, Any] = {"model": self.s.model, "messages": msgs,
                                  "temperature": self.s.temperature,
                                  tok_key: self.s.max_tokens}
        if tools:
            kwargs["tools"] = [{"type": "function", "function": t} for t in tools]
            kwargs["tool_choice"] = ({"type": "function", "function": {"name": force_tool}}
                                     if force_tool else "auto")
        r = self._send(**kwargs)
        msg = r.choices[0].message
        calls = []
        for tc in msg.tool_calls or []:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"__unparseable__": tc.function.arguments}
            calls.append(ToolCall(tc.id, tc.function.name, args))
        u = r.usage
        return ChatResponse(msg.content or "", calls,
                            getattr(u, "prompt_tokens", 0) or 0,
                            getattr(u, "completion_tokens", 0) or 0)


class _AnthropicAdapter:
    def __init__(self, s: Settings):
        from anthropic import Anthropic  # lazy
        self.client = Anthropic(timeout=s.timeout_s, max_retries=0)
        self.s = s
        self._send: _Sender | None = None

    def __call__(self, system, messages, tools, force_tool):
        msgs: list[dict[str, Any]] = []
        for m in messages:
            if m["role"] == "assistant":
                blocks: list[dict[str, Any]] = []
                if m.get("content"):
                    blocks.append({"type": "text", "text": m["content"]})
                for tc in m.get("tool_calls", []):
                    blocks.append({"type": "tool_use", "id": tc.id, "name": tc.name,
                                   "input": tc.args})
                if not blocks:
                    blocks.append({"type": "text", "text": "(no content)"})
                msgs.append({"role": "assistant", "content": blocks})
            elif m["role"] == "tool":
                block = {"type": "tool_result", "tool_use_id": m["tool_call_id"],
                         "content": m["content"]}
                if msgs and msgs[-1]["role"] == "user" and isinstance(msgs[-1]["content"], list):
                    msgs[-1]["content"].append(block)   # consecutive results share one turn
                else:
                    msgs.append({"role": "user", "content": [block]})
            else:
                if msgs and msgs[-1]["role"] == "user" and isinstance(msgs[-1]["content"], list):
                    msgs[-1]["content"].append({"type": "text", "text": m["content"]})
                else:
                    msgs.append({"role": "user", "content": m["content"]})
        kwargs: dict[str, Any] = {"model": self.s.model, "system": system, "messages": msgs,
                                  "max_tokens": self.s.max_tokens,
                                  "temperature": self.s.temperature}
        if tools:
            kwargs["tools"] = [{"name": t["name"], "description": t["description"],
                                "input_schema": t["parameters"]} for t in tools]
            kwargs["tool_choice"] = ({"type": "tool", "name": force_tool} if force_tool
                                     else {"type": "auto"})
        if self._send is None or self._send.fn != self.client.messages.create:
            self._send = _Sender(self.client.messages.create)
        r = self._send(**kwargs)
        text = "".join(b.text for b in r.content if b.type == "text")
        calls = [ToolCall(b.id, b.name, dict(b.input)) for b in r.content if b.type == "tool_use"]
        return ChatResponse(text, calls, r.usage.input_tokens, r.usage.output_tokens)


# ---------------------------------------------------------------- client
class RateLimiter:
    """At most `rpm` calls per rolling minute, spaced evenly (60/rpm seconds apart)."""

    def __init__(self, rpm: float | None):
        self.interval = 60.0 / rpm if rpm else 0.0
        self._next = 0.0
        self._lock = threading.Lock()

    def wait(self) -> float:
        if not self.interval:
            return 0.0
        with self._lock:
            now = time.monotonic()
            delay = max(0.0, self._next - now)
            self._next = max(now, self._next) + self.interval
        if delay:
            time.sleep(delay)
        return delay


class LLMClient:
    def __init__(self, settings: Settings, log: RunLog, responder: Responder | None = None,
                 usage: UsageLedger | None = None):
        self.s = settings
        self.log = log
        self.usage = usage
        self.limiter = RateLimiter(settings.rpm)
        if responder is not None:
            self._call = responder
        elif settings.provider == "openai":
            self._call = _OpenAIAdapter(settings)
        elif settings.provider == "anthropic":
            self._call = _AnthropicAdapter(settings)
        else:
            raise LLMError(f"Provider {settings.provider!r} needs a responder (use fake in tests).")
        if settings.cache_dir:
            Path(settings.cache_dir).mkdir(parents=True, exist_ok=True)

    # -- cache
    def _key(self, system, messages, tools, force_tool) -> str:
        blob = json.dumps([self.s.provider, self.s.model, self.s.temperature, system,
                           messages, tools, force_tool], sort_keys=True, default=_jsonable)
        return hashlib.sha256(blob.encode()).hexdigest()

    def _cache_get(self, key: str) -> ChatResponse | None:
        if not self.s.cache_dir:
            return None
        p = Path(self.s.cache_dir) / f"{key}.json"
        if not p.exists():
            return None
        d = json.loads(p.read_text())
        return ChatResponse(d["text"], [ToolCall(**c) for c in d["tool_calls"]],
                            d["input_tokens"], d["output_tokens"])

    def _cache_put(self, key: str, r: ChatResponse) -> None:
        if self.s.cache_dir:
            (Path(self.s.cache_dir) / f"{key}.json").write_text(json.dumps(asdict(r)))

    # -- public
    def chat(self, system: str, messages: list[dict], tools: list[dict] | None = None,
             force_tool: str | None = None, tag: str = "") -> tuple[ChatResponse, bool]:
        """Returns (response, cached). Retries transient errors only."""
        tools = tools or []
        key = self._key(system, messages, tools, force_tool)
        hit = self._cache_get(key)
        if hit:
            self.log.event("llm_call", tag=tag, cached=True)
            self._record(tag, cached=True, replayed_input_tokens=hit.input_tokens,
                         replayed_output_tokens=hit.output_tokens)
            return hit, True
        delay = max(1.0, self.limiter.interval)  # a 429 under a rate cap needs a full slot
        for attempt in range(1, self.s.max_retries + 2):
            waited = self.limiter.wait()
            t0 = time.perf_counter()
            try:
                r = self._call(system, messages, tools, force_tool)
            except Exception as exc:  # provider SDK errors vary; classify them
                self._record(tag, attempt=attempt, error=type(exc).__name__,
                             ms=round((time.perf_counter() - t0) * 1000))
                if attempt > self.s.max_retries or not _is_transient(exc):
                    self.log.event("llm_error", tag=tag, error=repr(exc)[:500])
                    raise LLMError(f"{type(exc).__name__}: {exc}") from exc
                sleep = min(delay, 60) * (0.5 + random.random())
                self.log.event("llm_retry", tag=tag, attempt=attempt, wait_s=round(sleep, 1),
                               error=type(exc).__name__)
                time.sleep(sleep)
                delay *= 2
                continue
            ms = round((time.perf_counter() - t0) * 1000)
            self.log.event("llm_call", tag=tag, cached=False, attempt=attempt, ms=ms,
                           in_tok=r.input_tokens, out_tok=r.output_tokens,
                           tool_calls=[c.name for c in r.tool_calls])
            self._record(tag, cached=False, attempt=attempt, ms=ms, waited_s=round(waited, 1),
                         input_tokens=r.input_tokens, output_tokens=r.output_tokens)
            self._cache_put(key, r)
            return r, False
        raise LLMError("unreachable")

    def _record(self, tag: str, **fields: Any) -> None:
        if self.usage is not None:
            self.usage.record(provider=provider_label(self.s), model=self.s.model, tag=tag,
                              **fields)


    def structured(self, system: str, user: str | list[dict], model: type[T],
                   name: str = "submit", description: str = "Submit the final answer.",
                   tag: str = "", extra_tools: list[dict] | None = None) -> StructuredResult:
        """Force one tool call validated by `model`. Bad output -> show the error, retry.
        `user` is a prompt string, or a full message list (e.g. after a tool loop)."""
        spec = tool_spec(name, description, model)
        messages: list[dict[str, Any]] = (
            [{"role": "user", "content": user}] if isinstance(user, str) else list(user))
        tin = tout = 0
        last_err = ""
        for attempt in range(1, self.s.max_retries + 2):
            r, cached = self.chat(system, messages, (extra_tools or []) + [spec],
                                  force_tool=name, tag=tag)
            tin, tout = tin + r.input_tokens, tout + r.output_tokens
            call = next((c for c in r.tool_calls if c.name == name), None)
            if call is None:
                last_err = "No tool call returned."
                messages += [{"role": "assistant", "content": r.text or "(no answer)"},
                             {"role": "user", "content": f"You must call the {name} tool."}]
                continue
            try:
                value = model.model_validate(call.args)
                return StructuredResult(value, attempt, cached, tin, tout)
            except ValidationError as exc:
                last_err = _short_errors(exc)
                self.log.event("llm_repair", tag=tag, attempt=attempt, error=last_err)
                messages += [
                    {"role": "assistant", "content": r.text, "tool_calls": [call]},
                    {"role": "tool", "tool_call_id": call.id, "name": name,
                     "content": f"Invalid arguments: {last_err}. Call {name} again, fixed."},
                ]
        raise LLMError(f"Structured output failed after retries: {last_err}")


def _short_errors(exc: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc'])) or 'root'}: {e['msg']}"
                     for e in exc.errors()[:8])


def _jsonable(o: Any) -> Any:
    if isinstance(o, ToolCall):
        return asdict(o)
    return str(o)


def provider_label(s: Settings) -> str:
    """Who serves the model: the base-URL host name (api.cerebras.ai -> cerebras), else the SDK."""
    if s.base_url:
        from urllib.parse import urlparse

        host = (urlparse(s.base_url).hostname or "").split(".")
        if len(host) >= 2:
            return host[-2]
    return s.provider
