"""Unit tests for OpenTelemetry GenAI span exporter."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from nirry_inspect_bridge.otel import (
    export_traces_to_jsonl,
    ledger_record_to_spans,
    work_run_to_spans,
)


class OtelTests(unittest.TestCase):
    def test_ledger_record_emits_required_genai_and_nirry_attributes(self) -> None:
        rec = {
            "run_id": "run-001",
            "task_id": "task-12",
            "arm": "D",
            "model": "claude-sonnet-4-5",
            "input_tokens": 12000,
            "output_tokens": 450,
            "cw5m_tokens": 300,
            "cw1h_tokens": 10000,
            "cache_read_tokens": 1500,
            "cost_usd": 0.0842,
            "start_ts": "2026-12-29T12:00:00Z",
            "duration_ms": 2300,
            "ok": True,
        }
        spans = ledger_record_to_spans(rec)
        self.assertEqual(len(spans), 1)
        span = spans[0]
        attrs = span["attributes"]
        self.assertEqual(len(span["traceId"]), 32)
        self.assertEqual(len(span["spanId"]), 16)
        self.assertEqual(attrs["gen_ai.system"], "anthropic")
        self.assertEqual(attrs["gen_ai.request.model"], "claude-sonnet-4-5")
        self.assertEqual(attrs["gen_ai.usage.input_tokens"], 12000)
        self.assertEqual(attrs["gen_ai.usage.output_tokens"], 450)
        self.assertEqual(attrs["nirry.cache.write_5m_tokens"], 300)
        self.assertEqual(attrs["nirry.cache.write_1h_tokens"], 10000)
        self.assertAlmostEqual(attrs["nirry.cost_usd"], 0.0842, places=6)
        self.assertEqual(attrs["nirry.arm"], "D")
        self.assertEqual(span["status"]["code"], "STATUS_CODE_OK")
        self.assertGreater(int(span["endTimeUnixNano"]), int(span["startTimeUnixNano"]))

    def test_work_run_creates_rooted_span_tree_and_totals(self) -> None:
        run = {
            "run_id": "wr-7",
            "task_id": "task-99",
            "arm": "E",
            "calls": [
                {
                    "stage": "builder_1",
                    "model": "claude-haiku-4-5",
                    "usage": {"input_tokens": 5000, "output_tokens": 200, "cw1h_tokens": 4800, "cache_read_tokens": 1100},
                    "cost_usd": 0.02,
                    "start_ts": "2026-12-29T12:00:00Z",
                    "duration_ms": 1000,
                },
                {
                    "stage": "verifier",
                    "model": "gpt-6.3-astra",
                    "usage": {"input_tokens": 6000, "output_tokens": 350, "cw5m_tokens": 1200, "cache_read_input_tokens": 900},
                    "cost_usd": 0.05,
                    "start_ts": "2026-12-29T12:00:02Z",
                    "duration_ms": 1500,
                    "ok": False,
                    "error": "boundary_mismatch",
                },
            ],
        }
        spans = work_run_to_spans(run)
        self.assertEqual(len(spans), 3)
        root, c0, c1 = spans
        self.assertEqual(root["parentSpanId"], "")
        self.assertEqual(c0["parentSpanId"], root["spanId"])
        self.assertEqual(c1["parentSpanId"], root["spanId"])
        self.assertEqual(root["attributes"]["gen_ai.usage.input_tokens"], 11000)
        self.assertEqual(root["attributes"]["gen_ai.usage.output_tokens"], 550)
        self.assertEqual(root["attributes"]["gen_ai.usage.cache_read_input_tokens"], 2000)
        self.assertEqual(root["attributes"]["nirry.cache.write_1h_tokens"], 4800)
        self.assertEqual(root["attributes"]["nirry.cache.write_5m_tokens"], 1200)
        self.assertAlmostEqual(root["attributes"]["nirry.cost_usd"], 0.07, places=6)
        self.assertEqual(c1["attributes"]["gen_ai.system"], "openai")
        self.assertEqual(c1["status"]["code"], "STATUS_CODE_ERROR")
        self.assertEqual(root["status"]["code"], "STATUS_CODE_ERROR")

    def test_export_traces_jsonl_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            inp = base / "ledger.jsonl"
            out = base / "spans.jsonl"
            inp.write_text(
                json.dumps({"run_id": "r1", "arm": "A", "model": "deepseek-chat", "input_tokens": 100, "output_tokens": 50, "cost_usd": 0.001})
                + "\n"
                + json.dumps({"run_id": "r2", "arm": "C", "calls": [{"model": "claude-sonnet-4-5", "input_tokens": 200, "output_tokens": 20, "cost_usd": 0.002}]})
                + "\n",
                encoding="utf-8",
            )
            count = export_traces_to_jsonl(inp, out)
            self.assertEqual(count, 3)
            rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rows[0]["attributes"]["gen_ai.system"], "deepseek")
            self.assertEqual(rows[1]["attributes"]["nirry.arm"], "C")


if __name__ == "__main__":
    unittest.main()
