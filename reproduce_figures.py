#!/usr/bin/env python3
"""Single-command figure summary & SVG manifest verifier for pairedstat-compatible JSONL rows."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence


def load_pairedstat_rows(path: Path) -> List[Dict[str, Any]]:
    """Read pairedstat-compatible JSONL rows."""
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Malformed JSON at {path}:{line_no}: {exc}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"Expected JSON object at {path}:{line_no}")
            rows.append(obj)
    return rows


def summarize_rows(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Aggregate pass rate, score, and USD cost grouped by arm."""
    by_arm: Dict[str, List[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        arm = str(row.get("arm") or row.get("arm_id") or "unknown")
        by_arm[arm].append(row)

    summary: Dict[str, Dict[str, Any]] = {}
    for arm in sorted(by_arm):
        items = by_arm[arm]
        n = len(items)
        passed = sum(1 for r in items if bool(r.get("passed", r.get("score", 0) == 1)))
        scores = [float(r.get("score", 1.0 if r.get("passed") else 0.0)) for r in items]
        costs = [float(r.get("cost_usd", r.get("usd", 0.0))) for r in items]
        total_cost = sum(costs)
        summary[arm] = {
            "n_runs": n,
            "pass_count": passed,
            "pass_rate": round(passed / n, 4) if n else 0.0,
            "mean_score": round(statistics.fmean(scores), 4) if scores else 0.0,
            "total_cost_usd": round(total_cost, 4),
            "cost_per_solved_usd": round(total_cost / passed, 4) if passed else None,
        }
    return summary


def format_markdown_table(summary: Mapping[str, Mapping[str, Any]]) -> str:
    """Render summary dictionary as a clean Markdown table."""
    lines = [
        "| Arm | Runs | Pass | Pass Rate | Mean Score | Total USD | USD / Solved |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for arm, st in summary.items():
        cps = f"${st['cost_per_solved_usd']:.4f}" if st["cost_per_solved_usd"] is not None else "n/a"
        lines.append(
            f"| {arm} | {st['n_runs']} | {st['pass_count']} | {st['pass_rate']:.4f} | "
            f"{st['mean_score']:.4f} | ${st['total_cost_usd']:.4f} | {cps} |"
        )
    return "\n".join(lines)


def verify_svg_manifest(manifest_path: Path) -> Dict[str, Any]:
    """Verify SVG figure files listed in a manifest JSON match expected SHA-256 hashes."""
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = data.get("figures") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise ValueError("SVG manifest must be a JSON object with a 'figures' list.")
    base_dir = manifest_path.parent
    checked: List[Dict[str, Any]] = []
    errors: List[str] = []
    for entry in entries:
        rel = str(entry.get("path") or "")
        expected = str(entry.get("sha256") or "").lower()
        target = (base_dir / rel).resolve()
        if not rel or not target.is_file():
            errors.append(f"missing SVG file: {rel}")
            checked.append({"path": rel, "ok": False, "reason": "missing"})
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        ok = actual == expected
        if not ok:
            errors.append(f"hash mismatch for {rel}: expected={expected} actual={actual}")
        checked.append({"path": rel, "ok": ok, "sha256": actual})
    return {"ok": len(errors) == 0, "count": len(checked), "checked": checked, "errors": errors}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Reproduce NBS-v1 summary tables and verify SVG manifests from pairedstat JSONL rows."
    )
    parser.add_argument("rows", type=Path, help="pairedstat-compatible JSONL input file.")
    parser.add_argument("--svg-manifest", type=Path, default=None, help="Optional SVG manifest JSON to verify.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    rows = load_pairedstat_rows(args.rows)
    summary = summarize_rows(rows)
    manifest_res = verify_svg_manifest(args.svg_manifest) if args.svg_manifest else None

    if args.json:
        print(
            json.dumps(
                {"row_count": len(rows), "summary": summary, "svg_manifest": manifest_res},
                indent=2,
            )
        )
    else:
        print(format_markdown_table(summary))
        if manifest_res is not None:
            status = "OK" if manifest_res["ok"] else "FAILED"
            print(f"\nSVG manifest check: {status} ({manifest_res['count']} figure(s))")
            for err in manifest_res["errors"]:
                print(f"  - {err}")
    if manifest_res is not None and not manifest_res["ok"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
