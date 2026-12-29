"""Unit tests for nirry-bridge CLI and reproduce_figures.py."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import nirry_inspect_bridge
import reproduce_figures
from nirry_inspect_bridge.cli import main as cli_main


class CliAndReproduceTests(unittest.TestCase):
    def test_cli_end_to_end_inbound_outbound_otel_replay(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            tasks = base / "tasks.jsonl"
            bundles = base / "bundles.jsonl"
            py_task = base / "eval_task.py"
            ledger = base / "ledger.jsonl"
            spans = base / "spans.jsonl"
            html = base / "replay.html"

            tasks.write_text(
                json.dumps(
                    {
                        "instance_id": "demo__pkg-1",
                        "repo": "demo/pkg",
                        "base_commit": "deadbeef",
                        "problem_statement": "Handle empty input.",
                        "test_patch": "diff --git a/t.py b/t.py\n+assert True\n",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            self.assertEqual(cli_main(["inbound", str(tasks), "-o", str(bundles)]), 0)
            self.assertEqual(cli_main(["outbound", str(bundles), "-o", str(py_task)]), 0)
            self.assertTrue(py_task.is_file())

            ledger.write_text(
                json.dumps(
                    {
                        "run_id": "r-10",
                        "task_id": "demo__pkg-1",
                        "arm": "D",
                        "model": "claude-sonnet-4-5",
                        "input_tokens": 900,
                        "output_tokens": 120,
                        "cw1h_tokens": 700,
                        "cost_usd": 0.015,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            self.assertEqual(cli_main(["otel", str(ledger), "-o", str(spans)]), 0)
            self.assertTrue(spans.is_file())

            self.assertEqual(cli_main(["replay", "-o", str(html)]), 0)
            self.assertIn("<!DOCTYPE html>", html.read_text(encoding="utf-8"))

    def test_reproduce_figures_summary_and_svg_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rows_path = base / "rows.jsonl"
            svg_path = base / "fig1.svg"
            manifest_path = base / "manifest.json"

            svg_bytes = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>\n'
            svg_path.write_bytes(svg_bytes)
            good_hash = hashlib.sha256(svg_bytes).hexdigest()

            rows_path.write_text(
                "\n".join(
                    [
                        json.dumps({"arm": "A", "passed": True, "score": 1.0, "cost_usd": 0.30}),
                        json.dumps({"arm": "D", "passed": True, "score": 1.0, "cost_usd": 0.15}),
                        json.dumps({"arm": "D", "passed": False, "score": 0.0, "cost_usd": 0.15}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            manifest_path.write_text(
                json.dumps({"figures": [{"path": "fig1.svg", "sha256": good_hash}]}),
                encoding="utf-8",
            )
            self.assertEqual(
                reproduce_figures.main([str(rows_path), "--svg-manifest", str(manifest_path)]),
                0,
            )

            # Corrupt SVG hash must return exit code 1
            manifest_path.write_text(
                json.dumps({"figures": [{"path": "fig1.svg", "sha256": "0" * 64}]}),
                encoding="utf-8",
            )
            self.assertEqual(
                reproduce_figures.main([str(rows_path), "--svg-manifest", str(manifest_path)]),
                1,
            )

    def test_version_metadata_parity(self) -> None:
        root = Path(__file__).resolve().parent.parent
        self.assertEqual(nirry_inspect_bridge.__version__, "0.1.2")
        self.assertIn('version = "0.1.2"', (root / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 0.1.2", (root / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertIn("## [0.1.2]", (root / "CHANGELOG.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
