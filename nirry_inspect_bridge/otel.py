"""OpenTelemetry GenAI semantic-convention span exporter for Nirry traces."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence


def _hex_id(seed: str, length: int) -> str:
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:length]


def _to_unix_nano(value: Any, fallback_nano: int = 0) -> int:
    if value is None:
        return fallback_nano
    if isinstance(value, int):
        # Heuristic: seconds vs ms vs ns
        if value > 10**16:
            return value
        if value > 10**12:
            return value * 1_000_000
        return value * 1_000_000_000
    if isinstance(value, float):
        return int(value * 1_000_000_000)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return fallback_nano
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            parsed = dt.datetime.fromisoformat(text)
        except ValueError:
            return fallback_nano
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return int(parsed.timestamp() * 1_000_000_000)
    return fallback_nano


def _infer_system(model: str, explicit: Optional[str]) -> str:
    if explicit and explicit.strip():
        return explicit.strip().lower()
    low = model.lower()
    if "claude" in low or "anthropic" in low:
        return "anthropic"
    if "gpt" in low or "o1" in low or "o3" in low or "openai" in low or "astra" in low:
        return "openai"
    if "gemini" in low or "google" in low:
        return "gcp.vertex_ai"
    if "deepseek" in low:
        return "deepseek"
    if "qwen" in low or "llama" in low or "mlx" in low:
        return "local"
    return "nirry.unknown"


def _int_field(record: Mapping[str, Any], *keys: str, default: int = 0) -> int:
    for k in keys:
        if k in record and record[k] is not None:
            return int(record[k])
    return default


def _float_field(record: Mapping[str, Any], *keys: str, default: float = 0.0) -> float:
    for k in keys:
        if k in record and record[k] is not None:
            return float(record[k])
    return default


def build_span(
    *,
    name: str,
    trace_id: str,
    span_id: str,
    parent_span_id: Optional[str],
    start_unix_nano: int,
    end_unix_nano: int,
    attributes: Mapping[str, Any],
    status_ok: bool = True,
    status_message: str = "",
) -> Dict[str, Any]:
    """Construct one OpenTelemetry JSON span matching GenAI semantic conventions."""
    if end_unix_nano < start_unix_nano:
        end_unix_nano = start_unix_nano
    return {
        "traceId": trace_id,
        "spanId": span_id,
        "parentSpanId": parent_span_id or "",
        "name": name,
        "kind": "SPAN_KIND_CLIENT",
        "startTimeUnixNano": str(start_unix_nano),
        "endTimeUnixNano": str(end_unix_nano),
        "status": {
            "code": "STATUS_CODE_OK" if status_ok else "STATUS_CODE_ERROR",
            "message": status_message,
        },
        "attributes": dict(attributes),
    }


def _call_to_span(
    call: Mapping[str, Any],
    *,
    trace_id: str,
    parent_span_id: Optional[str],
    run_id: str,
    task_id: str,
    arm: str,
    call_index: int,
) -> Dict[str, Any]:
    model = str(call.get("model") or call.get("request_model") or "unknown")
    system = _infer_system(model, call.get("system") or call.get("provider"))
    usage = call.get("usage") if isinstance(call.get("usage"), Mapping) else call

    input_tokens = _int_field(usage, "input_tokens", "prompt_tokens", "gen_ai.usage.input_tokens")
    output_tokens = _int_field(usage, "output_tokens", "completion_tokens", "gen_ai.usage.output_tokens")
    cache_write_5m = _int_field(
        usage,
        "cache_write_5m_tokens",
        "cw5m_tokens",
        "cache_creation_5m_tokens",
        "nirry.cache.write_5m_tokens",
    )
    cache_write_1h = _int_field(
        usage,
        "cache_write_1h_tokens",
        "cw1h_tokens",
        "cache_creation_1h_tokens",
        "nirry.cache.write_1h_tokens",
    )
    cache_read = _int_field(
        usage,
        "cache_read_tokens",
        "cache_read_input_tokens",
        "gen_ai.usage.cache_read_input_tokens",
    )
    cost_usd = _float_field(call, "cost_usd", "usd", "nirry.cost_usd")
    if cost_usd == 0.0 and usage is not call:
        cost_usd = _float_field(usage, "cost_usd", "usd")

    stage = str(call.get("stage") or call.get("role") or f"step_{call_index}")
    start_nano = _to_unix_nano(call.get("start_ts") or call.get("started_at") or call.get("ts"), 0)
    duration_ms = _float_field(call, "duration_ms", default=0.0)
    end_default = start_nano + int(duration_ms * 1_000_000)
    end_nano = _to_unix_nano(call.get("end_ts") or call.get("finished_at"), end_default)
    status_ok = bool(call.get("ok", True))
    status_msg = "" if status_ok else str(call.get("error") or "call_failed")

    span_seed = f"{trace_id}:{run_id}:{stage}:{call_index}"
    attrs: Dict[str, Any] = {
        "gen_ai.system": system,
        "gen_ai.request.model": model,
        "gen_ai.response.model": str(call.get("response_model") or model),
        "gen_ai.usage.input_tokens": input_tokens,
        "gen_ai.usage.output_tokens": output_tokens,
        "gen_ai.usage.cache_read_input_tokens": cache_read,
        "nirry.cache.write_5m_tokens": cache_write_5m,
        "nirry.cache.write_1h_tokens": cache_write_1h,
        "nirry.cost_usd": round(cost_usd, 6),
        "nirry.arm": arm,
        "nirry.run_id": run_id,
        "nirry.task_id": task_id,
        "nirry.stage": stage,
    }
    return build_span(
        name=f"gen_ai.chat {model}",
        trace_id=trace_id,
        span_id=_hex_id(span_seed, 16),
        parent_span_id=parent_span_id,
        start_unix_nano=start_nano,
        end_unix_nano=end_nano,
        attributes=attrs,
        status_ok=status_ok,
        status_message=status_msg,
    )


def ledger_record_to_spans(record: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Convert one Study01Ledger row into one or more OTel GenAI spans."""
    run_id = str(record.get("run_id") or record.get("id") or "unknown-run")
    task_id = str(record.get("task_id") or "unknown-task")
    arm = str(record.get("arm") or record.get("arm_id") or "unknown")
    trace_id = _hex_id(f"nirry-trace:{run_id}", 32)
    return [
        _call_to_span(
            record,
            trace_id=trace_id,
            parent_span_id=None,
            run_id=run_id,
            task_id=task_id,
            arm=arm,
            call_index=0,
        )
    ]


def work_run_to_spans(work_run: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Convert a WorkRun dict (with child calls/events) into a rooted OTel span tree."""
    run_id = str(work_run.get("run_id") or work_run.get("id") or "unknown-run")
    task_id = str(work_run.get("task_id") or "unknown-task")
    arm = str(work_run.get("arm") or work_run.get("arm_id") or "unknown")
    trace_id = _hex_id(f"nirry-trace:{run_id}", 32)
    root_span_id = _hex_id(f"{trace_id}:root", 16)

    raw_calls = work_run.get("calls") or work_run.get("steps") or work_run.get("events") or []
    child_spans = [
        _call_to_span(
            c,
            trace_id=trace_id,
            parent_span_id=root_span_id,
            run_id=run_id,
            task_id=task_id,
            arm=arm,
            call_index=i,
        )
        for i, c in enumerate(raw_calls)
        if isinstance(c, Mapping)
    ]

    total_in = sum(s["attributes"]["gen_ai.usage.input_tokens"] for s in child_spans)
    total_out = sum(s["attributes"]["gen_ai.usage.output_tokens"] for s in child_spans)
    total_cache_read = sum(
        s["attributes"]["gen_ai.usage.cache_read_input_tokens"] for s in child_spans
    )
    total_cw5m = sum(s["attributes"]["nirry.cache.write_5m_tokens"] for s in child_spans)
    total_cw1h = sum(s["attributes"]["nirry.cache.write_1h_tokens"] for s in child_spans)
    total_cost = round(
        sum(s["attributes"]["nirry.cost_usd"] for s in child_spans)
        if child_spans
        else _float_field(work_run, "cost_usd", "total_cost_usd"),
        6,
    )
    primary_model = str(
        work_run.get("model")
        or (child_spans[0]["attributes"]["gen_ai.request.model"] if child_spans else "unknown")
    )
    primary_system = _infer_system(primary_model, work_run.get("system") or work_run.get("provider"))
    start_nano = _to_unix_nano(
        work_run.get("start_ts") or work_run.get("started_at"),
        min((int(s["startTimeUnixNano"]) for s in child_spans), default=0),
    )
    end_nano = _to_unix_nano(
        work_run.get("end_ts") or work_run.get("finished_at"),
        max((int(s["endTimeUnixNano"]) for s in child_spans), default=start_nano),
    )
    ok = bool(work_run.get("ok", all(s["status"]["code"] == "STATUS_CODE_OK" for s in child_spans)))

    root = build_span(
        name=f"nirry.work_run arm={arm}",
        trace_id=trace_id,
        span_id=root_span_id,
        parent_span_id=None,
        start_unix_nano=start_nano,
        end_unix_nano=end_nano,
        attributes={
            "gen_ai.system": primary_system,
            "gen_ai.request.model": primary_model,
            "gen_ai.usage.input_tokens": total_in,
            "gen_ai.usage.output_tokens": total_out,
            "gen_ai.usage.cache_read_input_tokens": total_cache_read,
            "nirry.cache.write_5m_tokens": total_cw5m,
            "nirry.cache.write_1h_tokens": total_cw1h,
            "nirry.cost_usd": total_cost,
            "nirry.arm": arm,
            "nirry.run_id": run_id,
            "nirry.task_id": task_id,
            "nirry.span_count": len(child_spans),
        },
        status_ok=ok,
        status_message="" if ok else str(work_run.get("error") or "run_failed"),
    )
    return [root, *child_spans]


def export_traces_to_jsonl(input_path: Path, output_path: Path) -> int:
    """Convert a JSONL file of Study01Ledger / WorkRun dicts into OTel JSONL spans."""
    span_count = 0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with input_path.open("r", encoding="utf-8") as src, output_path.open("w", encoding="utf-8", newline="\n") as dst:
        for line_no, raw in enumerate(src, 1):
            line = raw.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Malformed JSON at {input_path}:{line_no}: {exc}") from exc
            if not isinstance(rec, dict):
                raise ValueError(f"Expected JSON object at {input_path}:{line_no}")
            if any(k in rec for k in ("calls", "steps", "events")):
                spans = work_run_to_spans(rec)
            else:
                spans = ledger_record_to_spans(rec)
            for span in spans:
                dst.write(json.dumps(span, ensure_ascii=False) + "\n")
                span_count += 1
    return span_count
