"""Unit tests for outbound UK AISI Inspect AI exporter."""

from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

from nirry_inspect_bridge.inbound import convert_swebench_task
from nirry_inspect_bridge.outbound import (
    DEFAULT_EVALBOX_IMAGE,
    NonPublicSplitError,
    export_bundle_file,
    export_bundle_to_inspect_py,
)


def _public_bundle() -> dict:
    return convert_swebench_task(
        {
            "instance_id": "nirry__demo-1",
            "repo": "nirry/demo",
            "base_commit": "0123456789abcdef",
            "problem_statement": "Ensure empty input returns an empty list.",
            "test_patch": "diff --git a/t.py b/t.py\n+assert solve([]) == []\n",
        },
        split="public_open_audit",
    )


class OutboundTests(unittest.TestCase):
    def test_exported_python_is_valid_ast_and_contains_inspect_constructs(self) -> None:
        code = export_bundle_to_inspect_py([_public_bundle()], task_name="demo-audit task")
        tree = ast.parse(code)
        func_names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        self.assertIn("demo_audit_task", func_names)
        self.assertIn("evalbox_patch_scorer", func_names)
        self.assertIn("@task", code)
        self.assertIn("Sample(", code)
        self.assertIn("Task(", code)
        self.assertIn('type="docker"', code)
        self.assertIn(DEFAULT_EVALBOX_IMAGE, code)

    def test_sealed_holdout_bundle_blocked_by_default(self) -> None:
        sealed = _public_bundle()
        sealed["split"] = "sealed_holdout"
        with self.assertRaises(NonPublicSplitError):
            export_bundle_to_inspect_py([sealed])

        # Explicit override succeeds and still parses cleanly
        code = export_bundle_to_inspect_py([sealed], allow_non_public=True)
        ast.parse(code)

    def test_empty_bundle_list_rejected(self) -> None:
        with self.assertRaises(ValueError):
            export_bundle_to_inspect_py([])

    def test_export_bundle_file_json_and_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            in_json = base / "bundle.json"
            out_py = base / "task_out.py"
            in_json.write_text(json.dumps(_public_bundle()), encoding="utf-8")
            n = export_bundle_file(in_json, out_py, task_name="nirry_collab_audit")
            self.assertEqual(n, 1)
            ast.parse(out_py.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
