"""Unit tests for inbound SWE-bench Verified and BigCodeBench converters."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from nirry_inspect_bridge.inbound import (
    StageCheckCollisionError,
    convert_bigcodebench_task,
    convert_jsonl_file,
    convert_swebench_task,
    convert_task,
)


def _sample_swebench() -> dict:
    return {
        "instance_id": "example__repo-42",
        "repo": "example/repo",
        "base_commit": "abc123def456",
        "problem_statement": "Fix off-by-one boundary in sliding window evictor.",
        "test_patch": "diff --git a/tests/test_win.py b/tests/test_win.py\n+assert True\n",
        "FAIL_TO_PASS": '["tests/test_win.py::test_edge"]',
        "PASS_TO_PASS": '["tests/test_win.py::test_basic"]',
        "difficulty": "medium",
    }


def _sample_bigcodebench() -> dict:
    return {
        "task_id": "BigCodeBench/7",
        "complete_prompt": "def solve(x):\n    '''Normalize input.'''\n",
        "test": "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n",
        "entry_point": "solve",
        "libs": ["json", "re"],
        "split": "complete",
    }


class InboundTests(unittest.TestCase):
    def test_swebench_conversion_preserves_metadata_and_five_arms(self) -> None:
        bundle = convert_swebench_task(_sample_swebench(), budget_usd=0.60)
        self.assertEqual(bundle["source_benchmark"], "swebench_verified")
        self.assertEqual(bundle["task_id"], "example__repo-42")
        self.assertEqual(bundle["repo"], "example/repo")
        self.assertEqual(bundle["base_commit"], "abc123def456")
        self.assertIn("sliding window", bundle["problem_statement"])
        self.assertIn("test_win.py", bundle["test_patch"])
        self.assertEqual(bundle["stratum"], "swebench:example:medium")
        self.assertEqual([a["arm_id"] for a in bundle["arms"]], ["A", "B", "C", "D", "E"])
        self.assertEqual(bundle["fail_to_pass"], ["tests/test_win.py::test_edge"])
        self.assertEqual(bundle["job"]["stage"]["visibility"], "builder_visible")
        self.assertEqual(bundle["block"]["visibility"], "sealed_eval_only")
        self.assertNotEqual(bundle["job"]["stage"]["check"], bundle["block"]["check"])

    def test_bigcodebench_conversion_preserves_metadata(self) -> None:
        bundle = convert_bigcodebench_task(_sample_bigcodebench())
        self.assertEqual(bundle["source_benchmark"], "bigcodebench")
        self.assertEqual(bundle["task_id"], "BigCodeBench/7")
        self.assertEqual(bundle["entry_point"], "solve")
        self.assertEqual(bundle["stratum"], "bigcodebench:complete:json")
        self.assertEqual(len(bundle["arms"]), 5)

    def test_stage_check_collision_raises(self) -> None:
        rec = _sample_swebench()
        rec["block_check"] = "pytest -q tests/test_sealed.py"
        with self.assertRaises(StageCheckCollisionError):
            convert_swebench_task(rec, stage_check="  PYTEST   -q tests/test_sealed.py ")

        bcb = _sample_bigcodebench()
        bcb["block_check"] = "python -m unittest discover"
        with self.assertRaises(StageCheckCollisionError):
            convert_bigcodebench_task(bcb, stage_check="python -m unittest discover")

    def test_missing_required_field_raises(self) -> None:
        bad = _sample_swebench()
        del bad["base_commit"]
        with self.assertRaises(ValueError):
            convert_swebench_task(bad)

    def test_invalid_budget_usd_raises_value_error(self) -> None:
        bad_values = (0, 0.0, -0.25, float("nan"), float("inf"), float("-inf"), True)
        for val in bad_values:
            with self.subTest(budget_usd=val):
                with self.assertRaises(ValueError):
                    convert_swebench_task(_sample_swebench(), budget_usd=val)
                with self.assertRaises(ValueError):
                    convert_bigcodebench_task(_sample_bigcodebench(), budget_usd=val)

    def test_auto_detect_and_jsonl_stream(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src = base / "tasks.jsonl"
            dst = base / "bundles.jsonl"
            src.write_text(
                json.dumps(_sample_swebench()) + "\n" + json.dumps(_sample_bigcodebench()) + "\n",
                encoding="utf-8",
            )
            n = convert_jsonl_file(src, dst, source="auto")
            self.assertEqual(n, 2)
            lines = [json.loads(x) for x in dst.read_text(encoding="utf-8").splitlines() if x.strip()]
            self.assertEqual(lines[0]["source_benchmark"], "swebench_verified")
            self.assertEqual(lines[1]["source_benchmark"], "bigcodebench")

        with self.assertRaises(ValueError):
            convert_task({"foo": "bar"}, source="auto")


if __name__ == "__main__":
    unittest.main()
