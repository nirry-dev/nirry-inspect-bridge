"""Unit tests for outbound UK AISI Inspect AI exporter."""

from __future__ import annotations

import ast
import asyncio
import base64
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from nirry_inspect_bridge.inbound import convert_swebench_task
from nirry_inspect_bridge.outbound import (
    DEFAULT_EVALBOX_IMAGE,
    NonPublicSplitError,
    _extract_unified_diff,
    _normalize_unified_diff,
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

    def test_extract_unified_diff_rejects_prose_and_bare_markers(self) -> None:
        self.assertEqual(_extract_unified_diff(""), "")
        self.assertEqual(_extract_unified_diff("```markdown\n# Solution\nReturn a + b\n```"), "")
        self.assertEqual(_extract_unified_diff("```python\npass\n```"), "")
        self.assertEqual(_extract_unified_diff("diff --git a/x.py b/x.py\n"), "")
        diff = (
            "```diff\n"
            "diff --git a/calc.py b/calc.py\n"
            "index deadbeef..cafebabe 100644\n"
            "--- a/calc.py\n"
            "+++ b/calc.py\n"
            "@@ -1 +1 @@\n"
            "-return 0\n"
            "+return a + b\n"
            "```\n"
        )
        extracted = _extract_unified_diff(diff)
        self.assertIn("--- a/calc.py", extracted)
        self.assertIn("+++ b/calc.py", extracted)
        self.assertIn("@@ -1 +1 @@", extracted)
        self.assertNotIn("```", extracted)

    def test_normalize_unified_diff_strips_optional_git_index_lines(self) -> None:
        with_index = (
            "diff --git a/calc.py b/calc.py\n"
            "index deadbeef..cafebabe 100644\n"
            "--- a/calc.py\n"
            "+++ b/calc.py\n"
            "@@ -1 +1 @@\n"
            "-return 0\n"
            "+return a + b\n"
        )
        norm, has_idx = _normalize_unified_diff(with_index)
        self.assertTrue(has_idx)
        self.assertNotIn("\nindex ", "\n" + norm)
        self.assertIn("diff --git a/calc.py b/calc.py", norm)
        self.assertIn("--- a/calc.py", norm)
        self.assertIn("+++ b/calc.py", norm)
        self.assertIn("@@ -1 +1 @@", norm)

        clean = (
            "--- a/calc.py\n"
            "+++ b/calc.py\n"
            "@@ -1 +1 @@\n"
            "-return 0\n"
            "+return a + b\n"
        )
        norm2, has_idx2 = _normalize_unified_diff(clean)
        self.assertFalse(has_idx2)
        self.assertEqual(norm2, clean)

    def test_exported_evalbox_patch_scorer_split_dimensions(self) -> None:
        code = export_bundle_to_inspect_py([_public_bundle()], task_name="split_scorer_test")

        class FakeResult:
            def __init__(self, success: bool, returncode: int = 0, stdout: str = "", stderr: str = "") -> None:
                self.success = success
                self.returncode = returncode
                self.stdout = stdout
                self.stderr = stderr

        class FakeScore:
            def __init__(self, value: float, answer: str = "", explanation: str = "", metadata: dict | None = None) -> None:
                self.value = value
                self.answer = answer
                self.explanation = explanation
                self.metadata = metadata or {}

        class FakeSandbox:
            def __init__(self, *, raw_check_ok: bool = True, apply_ok: bool = True, stage_check_ok: bool = True) -> None:
                self.raw_check_ok = raw_check_ok
                self.apply_ok = apply_ok
                self.stage_check_ok = stage_check_ok
                self.files: dict[str, str] = {}
                self.commands: list[str] = []

            async def write_file(self, path: str, contents: str) -> None:
                self.files[path] = contents

            async def exec(self, cmd: list[str], timeout: int = 60) -> FakeResult:
                script = cmd[-1]
                self.commands.append(script)
                if "nirry_raw.patch" in script and "git apply --check" in script:
                    return FakeResult(self.raw_check_ok, 0 if self.raw_check_ok else 128)
                if "nirry_candidate.patch" in script:
                    return FakeResult(self.apply_ok, 0 if self.apply_ok else 1)
                if "pytest" in script or "check" in script:
                    return FakeResult(self.stage_check_ok, 0 if self.stage_check_ok else 1)
                if "base64 -d" in script:
                    token = script.split("'")[1]
                    decoded = base64.b64decode(token).decode("utf-8")
                    target_path = script.rsplit(">", 1)[-1].strip()
                    self.files[target_path] = decoded
                    return FakeResult(True, 0)
                return FakeResult(True, 0)

        active_sbx: dict[str, FakeSandbox] = {"sbx": FakeSandbox()}

        mod_root = types.ModuleType("inspect_ai")
        mod_root.Task = lambda **kw: kw
        mod_root.task = lambda fn: fn

        mod_dataset = types.ModuleType("inspect_ai.dataset")
        mod_dataset.MemoryDataset = lambda samples, name=None: (samples, name)
        mod_dataset.Sample = lambda **kw: kw

        mod_scorer = types.ModuleType("inspect_ai.scorer")
        mod_scorer.Score = FakeScore
        mod_scorer.Scorer = object
        mod_scorer.Target = object
        mod_scorer.accuracy = lambda: "accuracy"
        mod_scorer.stderr = lambda: "stderr"
        mod_scorer.scorer = lambda metrics=None: (lambda fn: fn)

        mod_solver = types.ModuleType("inspect_ai.solver")
        mod_solver.TaskState = object
        mod_solver.generate = lambda: "generate"
        mod_solver.system_message = lambda text: ("system", text)

        mod_util = types.ModuleType("inspect_ai.util")
        mod_util.SandboxEnvironmentSpec = lambda **kw: kw
        mod_util.sandbox = lambda: active_sbx["sbx"]

        stubs = {
            "inspect_ai": mod_root,
            "inspect_ai.dataset": mod_dataset,
            "inspect_ai.scorer": mod_scorer,
            "inspect_ai.solver": mod_solver,
            "inspect_ai.util": mod_util,
        }

        ns: dict = {}
        with patch.dict(sys.modules, stubs):
            exec(compile(code, "split_scorer_test.py", "exec"), ns)
            score_fn = ns["evalbox_patch_scorer"]()
            prompt = ns["SYSTEM_PROMPT"]
            self.assertIn("Omit optional git index metadata lines", prompt)

            def make_state(completion: str, stage_check: str) -> types.SimpleNamespace:
                return types.SimpleNamespace(
                    output=types.SimpleNamespace(completion=completion),
                    metadata={"stage_check": stage_check},
                )

            target = types.SimpleNamespace(text="0123456789abcdef")

            # 1. README / marker-only completions -> 0.0 across primary & no patch/check
            for bad in ("diff --git a/f.py b/f.py", "```python\npass\n```", ""):
                active_sbx["sbx"] = FakeSandbox()
                res = asyncio.run(score_fn(make_state(bad, "pytest -q"), target))
                self.assertEqual(res.value, 0.0)
                self.assertEqual(res.metadata["patch_applies"], 0)
                self.assertEqual(res.metadata["check_passed"], 0)
                self.assertIsNone(res.metadata["git_metadata_valid"])

            # 2. Valid unified diff with bogus index prefixes + passing stage_check -> 1.0 (1 / 1 / 0)
            bogus_idx_diff = (
                "```diff\n"
                "diff --git a/calc.py b/calc.py\n"
                "index 0000000..1111111 100644\n"
                "--- a/calc.py\n"
                "+++ b/calc.py\n"
                "@@ -1 +1 @@\n"
                "-return 0\n"
                "+return a + b\n"
                "```\n"
            )
            sbx2 = FakeSandbox(raw_check_ok=False, apply_ok=True, stage_check_ok=True)
            active_sbx["sbx"] = sbx2
            res2 = asyncio.run(score_fn(make_state(bogus_idx_diff, "pytest -q"), target))
            self.assertEqual(res2.value, 1.0)
            self.assertEqual(res2.metadata["patch_applies"], 1)
            self.assertEqual(res2.metadata["check_passed"], 1)
            self.assertEqual(res2.metadata["git_metadata_valid"], 0)
            self.assertNotIn("\nindex ", "\n" + sbx2.files["/tmp/nirry_candidate.patch"])

            # 3. Valid unified diff omitting optional index lines + passing stage_check -> 1.0 (1 / 1 / None)
            clean_diff = (
                "--- a/calc.py\n"
                "+++ b/calc.py\n"
                "@@ -1 +1 @@\n"
                "-return 0\n"
                "+return a + b\n"
            )
            active_sbx["sbx"] = FakeSandbox(apply_ok=True, stage_check_ok=True)
            res3 = asyncio.run(score_fn(make_state(clean_diff, "pytest -q"), target))
            self.assertEqual(res3.value, 1.0)
            self.assertEqual(res3.metadata["patch_applies"], 1)
            self.assertEqual(res3.metadata["check_passed"], 1)
            self.assertIsNone(res3.metadata["git_metadata_valid"])
            self.assertEqual(res3.metadata["git_metadata_status"], "omitted_unscored")

            # 4. Valid unified diff applying cleanly + failing stage_check -> 0.0 (1 / 0)
            active_sbx["sbx"] = FakeSandbox(apply_ok=True, stage_check_ok=False)
            res4 = asyncio.run(score_fn(make_state(clean_diff, "pytest -q"), target))
            self.assertEqual(res4.value, 0.0)
            self.assertEqual(res4.metadata["patch_applies"], 1)
            self.assertEqual(res4.metadata["check_passed"], 0)

            # 5. Valid unified diff applying cleanly + empty stage_check -> 0.0 (refuses unverified 1.0)
            active_sbx["sbx"] = FakeSandbox(apply_ok=True, stage_check_ok=True)
            res5 = asyncio.run(score_fn(make_state(clean_diff, ""), target))
            self.assertEqual(res5.value, 0.0)
            self.assertEqual(res5.metadata["patch_applies"], 1)
            self.assertIsNone(res5.metadata["check_passed"])


if __name__ == "__main__":
    unittest.main()
