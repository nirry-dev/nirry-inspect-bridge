"""Inbound converters: SWE-bench Verified and BigCodeBench -> NirryCore 5-arm task bundles.

Enforces the NBS-v1 invariant that a stage execution check (`job.stage.check`)
can never collide with a sealed block / evaluation check (`block.check`).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

BUNDLE_SCHEMA_VERSION = "nirrycore.task_bundle.v1"

DEFAULT_FIVE_ARMS: Tuple[Dict[str, Any], ...] = (
    {
        "arm_id": "A",
        "name": "Frontier Solo",
        "topology": "solo",
        "handoff_mode": "none",
        "verifier_mode": "none",
        "description": "Single frontier model solving end-to-end.",
    },
    {
        "arm_id": "B",
        "name": "Iterative Affordable Solo",
        "topology": "solo_iterative",
        "handoff_mode": "none",
        "verifier_mode": "stage_check_only",
        "description": "Affordable model iterating locally against job.stage.check.",
    },
    {
        "arm_id": "C",
        "name": "Prose Team",
        "topology": "multi_builder",
        "handoff_mode": "prose",
        "verifier_mode": "stage_check_only",
        "description": "Multi-builder team exchanging natural-language handoffs.",
    },
    {
        "arm_id": "D",
        "name": "Zero-Prose Symbolic Team",
        "topology": "multi_builder",
        "handoff_mode": "symbolic_witness",
        "verifier_mode": "stage_check_only",
        "description": "Multi-builder team exchanging structured zero-prose witness artifacts only.",
    },
    {
        "arm_id": "E",
        "name": "Cross-Family Executing Verifier Team",
        "topology": "multi_builder_verified",
        "handoff_mode": "symbolic_witness",
        "verifier_mode": "cross_family_executing",
        "description": "Builder team paired with an independent-family executing verifier.",
    },
)


class StageCheckCollisionError(ValueError):
    """Raised when job.stage.check collides with block.check (NBS-v1 violation)."""


def _normalize_check(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).lower()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _extract_check_signature(check_obj: Any) -> Tuple[str, str]:
    """Return (normalized_command, sha256_digest) for a check string or dict."""
    if isinstance(check_obj, str):
        norm = _normalize_check(check_obj)
        return (norm, _sha256_text(norm))
    if isinstance(check_obj, Mapping):
        raw_cmd = str(check_obj.get("command") or check_obj.get("check") or check_obj.get("id") or "")
        norm = _normalize_check(raw_cmd)
        digest = str(check_obj.get("sha256") or _sha256_text(norm))
        return (norm, digest)
    raise TypeError(f"Unsupported check specification type: {type(check_obj).__name__}")


def assert_stage_block_disjoint(stage_check: Any, block_check: Any) -> None:
    """Enforce `job.stage.check != block.check` by both normalized text and SHA-256."""
    stage_norm, stage_sha = _extract_check_signature(stage_check)
    block_norm, block_sha = _extract_check_signature(block_check)
    if not stage_norm:
        raise ValueError("job.stage.check must be non-empty.")
    if not block_norm:
        raise ValueError("block.check must be non-empty.")
    if stage_norm == block_norm or stage_sha == block_sha:
        raise StageCheckCollisionError(
            "NBS-v1 violation: job.stage.check collides with block.check. "
            "Execution stage checks must be strictly disjoint from sealed evaluation checks."
        )


def _normalize_list_field(raw: Any) -> List[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x) for x in raw]
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return []
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return [str(x) for x in parsed]
            except json.JSONDecodeError:
                pass
        return [text]
    return [str(raw)]


def _derive_stratum(source: str, record: Mapping[str, Any]) -> str:
    explicit = record.get("stratum")
    if isinstance(explicit, str) and explicit.strip():
        return explicit.strip()
    if source == "swebench_verified":
        repo = str(record.get("repo") or "unknown/repo")
        owner = repo.split("/", 1)[0]
        difficulty = record.get("difficulty") or record.get("estimated_difficulty")
        if difficulty:
            return f"swebench:{owner}:{difficulty}"
        return f"swebench:{owner}"
    if source == "bigcodebench":
        split = str(record.get("split") or "complete")
        libs = _normalize_list_field(record.get("libs"))
        domain = libs[0] if libs else "stdlib"
        return f"bigcodebench:{split}:{domain}"
    return f"{source}:default"


def _build_arms(task_id: str, budget_usd: float) -> List[Dict[str, Any]]:
    if isinstance(budget_usd, bool):
        raise ValueError(f"budget_usd must be a positive finite number, got {budget_usd!r}.")
    budget = float(budget_usd)
    if not math.isfinite(budget) or budget <= 0.0:
        raise ValueError(f"budget_usd must be a positive finite number, got {budget_usd!r}.")
    rounded_budget = round(budget, 4)
    arms: List[Dict[str, Any]] = []
    for template in DEFAULT_FIVE_ARMS:
        arm = dict(template)
        arm["run_key"] = f"{task_id}::arm-{template['arm_id']}"
        arm["budget_cap_usd"] = rounded_budget
        arms.append(arm)
    return arms


def convert_swebench_task(
    record: Mapping[str, Any],
    *,
    stage_check: Optional[str] = None,
    split: str = "public_open_audit",
    budget_usd: float = 0.75,
) -> Dict[str, Any]:
    """Convert a SWE-bench Verified JSON dict into a NirryCore 5-arm task bundle."""
    instance_id = str(record.get("instance_id") or "").strip()
    repo = str(record.get("repo") or "").strip()
    base_commit = str(record.get("base_commit") or "").strip()
    problem_statement = str(record.get("problem_statement") or "").strip()
    test_patch = str(record.get("test_patch") or "").strip()

    for field_name, val in (
        ("instance_id", instance_id),
        ("repo", repo),
        ("base_commit", base_commit),
        ("problem_statement", problem_statement),
        ("test_patch", test_patch),
    ):
        if not val:
            raise ValueError(f"SWE-bench record missing required field: {field_name}")

    # Allow explicit block_check override or derive from the sealed test_patch hash.
    block_check_spec = {
        "id": str(record.get("block_check") or f"swebench-block:{instance_id}"),
        "command": str(record.get("block_check") or f"apply_and_verify:{_sha256_text(test_patch)[:16]}"),
        "sha256": _sha256_text(test_patch),
    }
    resolved_stage_check = stage_check or str(
        record.get("stage_check") or "python -m compileall -q ."
    )
    assert_stage_block_disjoint(resolved_stage_check, block_check_spec)

    stratum = _derive_stratum("swebench_verified", record)
    bundle: Dict[str, Any] = {
        "schema_version": BUNDLE_SCHEMA_VERSION,
        "standard": "NBS-v1",
        "suite_id": "nirry-collab",
        "source_benchmark": "swebench_verified",
        "task_id": instance_id,
        "split": split,
        "stratum": stratum,
        "repo": repo,
        "base_commit": base_commit,
        "problem_statement": problem_statement,
        "hints_text": str(record.get("hints_text") or ""),
        "test_patch": test_patch,
        "test_patch_sha256": _sha256_text(test_patch),
        "fail_to_pass": _normalize_list_field(record.get("FAIL_TO_PASS") or record.get("fail_to_pass")),
        "pass_to_pass": _normalize_list_field(record.get("PASS_TO_PASS") or record.get("pass_to_pass")),
        "job": {
            "stage": {
                "check": resolved_stage_check,
                "check_sha256": _sha256_text(_normalize_check(resolved_stage_check)),
                "visibility": "builder_visible",
            }
        },
        "block": {
            "check": block_check_spec["command"],
            "check_id": block_check_spec["id"],
            "check_sha256": block_check_spec["sha256"],
            "visibility": "sealed_eval_only",
        },
        "arms": _build_arms(instance_id, budget_usd),
        "metadata": {
            "version": record.get("version"),
            "environment_setup_commit": record.get("environment_setup_commit"),
            "created_at": record.get("created_at"),
            "stratum": stratum,
        },
    }
    return bundle


def convert_bigcodebench_task(
    record: Mapping[str, Any],
    *,
    stage_check: Optional[str] = None,
    split: str = "public_open_audit",
    budget_usd: float = 0.50,
) -> Dict[str, Any]:
    """Convert a BigCodeBench JSON dict into a NirryCore 5-arm task bundle."""
    task_id = str(record.get("task_id") or "").strip()
    problem_statement = str(
        record.get("complete_prompt") or record.get("instruct_prompt") or record.get("problem_statement") or ""
    ).strip()
    test_patch = str(record.get("test") or record.get("test_patch") or "").strip()
    repo = str(record.get("repo") or "bigcodebench/standalone").strip()
    base_commit = str(record.get("base_commit") or record.get("version") or "head").strip()

    for field_name, val in (
        ("task_id", task_id),
        ("problem_statement (complete_prompt/instruct_prompt)", problem_statement),
        ("test (test_patch)", test_patch),
    ):
        if not val:
            raise ValueError(f"BigCodeBench record missing required field: {field_name}")

    block_check_spec = {
        "id": str(record.get("block_check") or f"bigcodebench-block:{task_id}"),
        "command": str(record.get("block_check") or f"eval_unittest:{_sha256_text(test_patch)[:16]}"),
        "sha256": _sha256_text(test_patch),
    }
    resolved_stage_check = stage_check or str(
        record.get("stage_check") or "python -m py_compile solution.py"
    )
    assert_stage_block_disjoint(resolved_stage_check, block_check_spec)

    stratum = _derive_stratum("bigcodebench", record)
    bundle: Dict[str, Any] = {
        "schema_version": BUNDLE_SCHEMA_VERSION,
        "standard": "NBS-v1",
        "suite_id": "nirry-collab",
        "source_benchmark": "bigcodebench",
        "task_id": task_id,
        "split": split,
        "stratum": stratum,
        "repo": repo,
        "base_commit": base_commit,
        "problem_statement": problem_statement,
        "entry_point": str(record.get("entry_point") or ""),
        "code_prompt": str(record.get("code_prompt") or ""),
        "test_patch": test_patch,
        "test_patch_sha256": _sha256_text(test_patch),
        "libs": _normalize_list_field(record.get("libs")),
        "job": {
            "stage": {
                "check": resolved_stage_check,
                "check_sha256": _sha256_text(_normalize_check(resolved_stage_check)),
                "visibility": "builder_visible",
            }
        },
        "block": {
            "check": block_check_spec["command"],
            "check_id": block_check_spec["id"],
            "check_sha256": block_check_spec["sha256"],
            "visibility": "sealed_eval_only",
        },
        "arms": _build_arms(task_id, budget_usd),
        "metadata": {
            "doc_struct": record.get("doc_struct"),
            "stratum": stratum,
        },
    }
    return bundle


def detect_source_benchmark(record: Mapping[str, Any]) -> str:
    """Detect whether a dict resembles SWE-bench Verified or BigCodeBench."""
    if "instance_id" in record and ("problem_statement" in record or "test_patch" in record):
        return "swebench_verified"
    if "task_id" in record and ("complete_prompt" in record or "instruct_prompt" in record or "entry_point" in record):
        return "bigcodebench"
    raise ValueError(
        "Unable to auto-detect benchmark source; specify source='swebench_verified' or 'bigcodebench'."
    )


def convert_task(
    record: Mapping[str, Any],
    *,
    source: str = "auto",
    stage_check: Optional[str] = None,
    split: str = "public_open_audit",
    budget_usd: float = 0.75,
) -> Dict[str, Any]:
    """Convert a single SWE-bench Verified or BigCodeBench task dict."""
    resolved = detect_source_benchmark(record) if source == "auto" else source
    if resolved in ("swebench", "swebench_verified"):
        return convert_swebench_task(
            record, stage_check=stage_check, split=split, budget_usd=budget_usd
        )
    if resolved == "bigcodebench":
        return convert_bigcodebench_task(
            record, stage_check=stage_check, split=split, budget_usd=budget_usd
        )
    raise ValueError(f"Unsupported source benchmark: {resolved!r}")


def convert_jsonl_file(
    input_path: Path,
    output_path: Path,
    *,
    source: str = "auto",
    stage_check: Optional[str] = None,
    split: str = "public_open_audit",
    budget_usd: float = 0.75,
) -> int:
    """Stream-convert a JSONL file of benchmark tasks into NirryCore bundle JSONL."""
    count = 0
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
            bundle = convert_task(
                rec,
                source=source,
                stage_check=stage_check,
                split=split,
                budget_usd=budget_usd,
            )
            dst.write(json.dumps(bundle, ensure_ascii=False) + "\n")
            count += 1
    return count
