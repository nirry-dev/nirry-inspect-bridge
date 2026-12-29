"""Outbound exporter: Nirry public open-audit bundles -> UK AISI Inspect AI Python tasks."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

DEFAULT_EVALBOX_IMAGE = (
    "ghcr.io/nirry-dev/evalbox@sha256:"
    "0000000000000000000000000000000000000000000000000000000000000000"
)
PUBLIC_SPLITS = ("playable_taste", "public_open_audit")

_FENCED_BLOCK_RE = re.compile(r"```(?:diff|patch)?[ \t]*\r?\n(.*?)```", re.DOTALL | re.IGNORECASE)
_GIT_INDEX_LINE_RE = re.compile(r"^index(?:[ \t]|$)")


def _extract_unified_diff(text: str) -> str:
    """Extract a unified diff containing ---, +++, and @@ hunk headers, or ''."""
    if not text or not text.strip():
        return ""

    def _has_hunks(candidate: str) -> bool:
        lines = candidate.splitlines()
        has_old = any(line.startswith("--- ") for line in lines)
        has_new = any(line.startswith("+++ ") for line in lines)
        has_hunk = any(line.startswith("@@ ") for line in lines)
        return has_old and has_new and has_hunk

    candidates: List[str] = [m.group(1) for m in _FENCED_BLOCK_RE.finditer(text)]
    candidates.append(text)

    for candidate in candidates:
        if not _has_hunks(candidate):
            continue
        lines = candidate.splitlines()
        start = 0
        for idx, line in enumerate(lines):
            if line.startswith(("diff --git ", "--- ")) or _GIT_INDEX_LINE_RE.match(line):
                start = idx
                break
        cleaned = "\n".join(lines[start:]).rstrip("\n")
        return cleaned + "\n" if cleaned else ""
    return ""


def _normalize_unified_diff(diff_text: str) -> tuple[str, bool]:
    """Strip optional git index metadata lines; return (normalized_diff, had_index_line)."""
    lines = diff_text.splitlines()
    kept: List[str] = []
    has_index_line = False
    for line in lines:
        if _GIT_INDEX_LINE_RE.match(line):
            has_index_line = True
            continue
        kept.append(line)
    normalized = "\n".join(kept)
    if diff_text.endswith("\n") and normalized:
        normalized += "\n"
    return normalized, has_index_line


class NonPublicSplitError(ValueError):
    """Raised when attempting to export a sealed/private bundle as a public Inspect AI task."""


def _safe_identifier(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
    if not cleaned:
        cleaned = "nirry_eval_task"
    if cleaned[0].isdigit():
        cleaned = f"task_{cleaned}"
    return cleaned


def _validate_bundles(
    bundles: Sequence[Mapping[str, Any]],
    *,
    allow_non_public: bool,
) -> List[Dict[str, Any]]:
    if not bundles:
        raise ValueError("Cannot export an empty list of task bundles.")
    validated: List[Dict[str, Any]] = []
    for idx, bundle in enumerate(bundles):
        task_id = str(bundle.get("task_id") or "").strip()
        problem_statement = str(bundle.get("problem_statement") or "").strip()
        if not task_id:
            raise ValueError(f"Bundle at index {idx} missing task_id.")
        if not problem_statement:
            raise ValueError(f"Bundle {task_id!r} missing problem_statement.")
        split = str(bundle.get("split") or "sealed_holdout")
        if not allow_non_public and split not in PUBLIC_SPLITS:
            raise NonPublicSplitError(
                f"Refusing to export bundle {task_id!r} with split={split!r}. "
                f"Public Inspect AI exports allow only {PUBLIC_SPLITS}."
            )
        validated.append(dict(bundle))
    return validated


def _bundle_to_sample_dict(bundle: Mapping[str, Any]) -> Dict[str, Any]:
    job = bundle.get("job") if isinstance(bundle.get("job"), Mapping) else {}
    stage = job.get("stage") if isinstance(job.get("stage"), Mapping) else {}
    block = bundle.get("block") if isinstance(bundle.get("block"), Mapping) else {}
    metadata = {
        "suite_id": str(bundle.get("suite_id") or "nirry-collab"),
        "source_benchmark": str(bundle.get("source_benchmark") or "nirry"),
        "split": str(bundle.get("split") or "public_open_audit"),
        "stratum": str(bundle.get("stratum") or "default"),
        "repo": str(bundle.get("repo") or ""),
        "base_commit": str(bundle.get("base_commit") or ""),
        "stage_check": str(stage.get("check") or ""),
        "block_check_sha256": str(block.get("check_sha256") or ""),
        "test_patch_sha256": str(bundle.get("test_patch_sha256") or ""),
    }
    return {
        "id": str(bundle["task_id"]),
        "input": str(bundle["problem_statement"]),
        "target": str(bundle.get("test_patch_sha256") or "PASS"),
        "metadata": metadata,
    }


_GIT_METADATA_HELPERS = r'''
# The patch and its optional blob claims are independent. A successful Git
# dry run checks hunks but can ignore bad object IDs and warn about file modes.
_BLOB_PROBE = r"""file=./$1
part=$file
while [ "$part" != . ]; do
    [ ! -L "$part" ] || exit 2
    part=${part%/*}
done
if [ ! -e "$file" ]; then
    printf 'absent\n'
    exit 0
fi
[ -f "$file" ] || exit 2
# Git records the owner's executable bit, independently of our effective user.
permissions=$(LC_ALL=C command -p ls -ld "$file") || exit 2
case "$permissions" in
    -??[xs]*) mode=100755 ;;
    -??[-S]*) mode=100644 ;;
    *) exit 2 ;;
esac
oid=$(git hash-object --no-filters -- "$file") || exit 2
printf '%s %s\n' "$oid" "$mode"
"""
_INDEX_FIELDS = re.compile(r"index ([0-9a-fA-F]{4,64})\.\.([0-9a-fA-F]{4,64})(?: ([0-7]{6}))?")


def _index_plan(diff: str):
    """Map each optional index to the actual file named by its hunk headers."""
    claims = {}
    for block in re.split(r"(?m)(?=^diff --git )", diff):
        lines = block.splitlines()
        indices = [i for i, line in enumerate(lines) if _GIT_INDEX_LINE_RE.match(line)]
        if not indices:
            continue
        if len(indices) != 1:
            return {}, "duplicate_index"
        index = indices[0]
        match = _INDEX_FIELDS.fullmatch(lines[index])
        if not match:
            return {}, "malformed_index"
        headers = [
            i for i in range(len(lines) - 2)
            if lines[i].startswith("--- ") and lines[i + 1].startswith("+++ ")
            and lines[i + 2].startswith("@@ ")
        ]
        if len(headers) != 1:
            return {}, "unverified_path"
        h = headers[0]
        if index >= h:
            return {}, "malformed_index"
        old, new = (line[4:].split("\t")[0] for line in lines[h:h + 2])
        created, deleted = old == "/dev/null", new == "/dev/null"
        path = (new if created else old)[2:]
        # Report unsupported path shapes separately. Never guess which bytes Git changed.
        if ((not created and old != "a/" + path) or (not deleted and new != "b/" + path)
                or (created and deleted) or path in claims or len(claims) >= 64
                or not re.fullmatch(r"[\w./ +@-]+", path)
                or any(part in ("", ".", "..", ".git") for part in path.lower().split("/"))):
            return {}, "unverified_path"
        if lines[0].startswith("diff --git ") and lines[0] != f"diff --git a/{path} b/{path}":
            return {}, "unverified_path"
        claims[path] = (match.groups(), created, deleted)
    return claims, None


async def _blob(sbx: Any, path: str):
    # Never interpolate a proposed path into shell source. Read only regular
    # files inside the same sandbox used for application, before any tests run.
    try:
        result = await sbx.exec(
            ["sh", "-c", _BLOB_PROBE, "nirry-blob", path], timeout=SANDBOX_TIMEOUT_SEC
        )
    except (OSError, RuntimeError, TimeoutError, UnicodeError):
        return None
    if not result.success or not isinstance(result.stdout, str):
        return None
    row = result.stdout.strip()
    if row == "absent":
        return ("", "")
    found = re.fullmatch(r"([0-9a-f]{40}|[0-9a-f]{64}) (100644|100755)", row)
    return found.groups() if found else None


async def _metadata_score(sbx: Any, claims, problem, before, applied: bool):
    if problem:
        return (None if problem == "unverified_path" else 0), problem
    if not claims:
        return None, "omitted_unscored"
    if not applied:
        return None, "unverified_apply_failed"
    unknown = False
    for path, ((old, new, mode), created, deleted) in claims.items():
        after = await _blob(sbx, path)
        for actual, prefix, absent in ((before[path], old, created), (after, new, deleted)):
            if actual is None:
                unknown = True
                continue
            oid, actual_mode = actual
            if absent:
                if oid or prefix.strip("0") or mode:
                    return 0, "invalid_blob_or_mode"
            elif not oid:
                unknown = True
            elif not oid.startswith(prefix.lower()) or (mode and mode != actual_mode):
                return 0, "invalid_blob_or_mode"
    return (None, "unverified_blob") if unknown else (1, "valid")
'''


def export_bundle_to_inspect_py(
    bundles: Sequence[Mapping[str, Any]],
    *,
    task_name: str = "nirry_open_audit",
    evalbox_image: str = DEFAULT_EVALBOX_IMAGE,
    sandbox_timeout_sec: int = 300,
    allow_non_public: bool = False,
) -> str:
    """Render runnable UK AISI Inspect AI Python task source for public Nirry bundles.

    Verifies generated Python syntax via `ast.parse` before returning.
    """
    clean_bundles = _validate_bundles(bundles, allow_non_public=allow_non_public)
    fn_name = _safe_identifier(task_name)
    samples_payload = [_bundle_to_sample_dict(b) for b in clean_bundles]
    samples_literal = repr(samples_payload)

    source = f'''"""Auto-generated UK AISI Inspect AI task from Nirry NBS-v1 public open-audit bundles.

Generated by nirry-inspect-bridge.
Replace the evalbox image SHA-256 digest placeholder with the pinned release digest
before executing scored runs inside a rootless Linux Docker environment.
"""

from __future__ import annotations

import base64
import re
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.scorer import Score, Scorer, Target, accuracy, scorer, stderr
from inspect_ai.solver import TaskState, generate, system_message
from inspect_ai.util import SandboxEnvironmentSpec, sandbox

EVALBOX_IMAGE = {evalbox_image!r}
SANDBOX_TIMEOUT_SEC = {int(sandbox_timeout_sec)}
RAW_SAMPLES: list[dict[str, Any]] = {samples_literal}

SYSTEM_PROMPT = (
    "You are solving a Nirry Benchmark Standard (NBS-v1) open-audit coding task. "
    "Emit a minimal unified diff patch (--- a/<path>, +++ b/<path>, @@ ... @@) "
    "matching the task specification. Omit optional git index metadata lines rather "
    "than guessing blob hashes, and preserve exact function and module call signatures "
    "expected by the external test harness."
)

_FENCED_BLOCK_RE = re.compile(r"```(?:diff|patch)?[ \\t]*\\r?\\n(.*?)```", re.DOTALL | re.IGNORECASE)
_GIT_INDEX_LINE_RE = re.compile({_GIT_INDEX_LINE_RE.pattern!r})


def _extract_unified_diff(text: str) -> str:
    """Extract a unified diff containing ---, +++, and @@ hunk headers, or ''."""
    if not text or not text.strip():
        return ""

    def _has_hunks(candidate: str) -> bool:
        lines = candidate.splitlines()
        return (
            any(line.startswith("--- ") for line in lines)
            and any(line.startswith("+++ ") for line in lines)
            and any(line.startswith("@@ ") for line in lines)
        )

    candidates = [m.group(1) for m in _FENCED_BLOCK_RE.finditer(text)]
    candidates.append(text)
    for candidate in candidates:
        if not _has_hunks(candidate):
            continue
        lines = candidate.splitlines()
        start = 0
        for idx, line in enumerate(lines):
            if line.startswith(("diff --git ", "--- ")) or _GIT_INDEX_LINE_RE.match(line):
                start = idx
                break
        cleaned = "\\n".join(lines[start:]).rstrip("\\n")
        return cleaned + "\\n" if cleaned else ""
    return ""


def _normalize_unified_diff(diff_text: str) -> tuple[str, bool]:
    """Strip optional git index metadata lines; return (normalized_diff, had_index_line)."""
    kept: list[str] = []
    has_index_line = False
    for line in diff_text.splitlines():
        if _GIT_INDEX_LINE_RE.match(line):
            has_index_line = True
            continue
        kept.append(line)
    normalized = "\\n".join(kept)
    if diff_text.endswith("\\n") and normalized:
        normalized += "\\n"
    return normalized, has_index_line


{_GIT_METADATA_HELPERS}

async def _stage_patch(sbx: Any, path: str, content: str) -> None:
    if hasattr(sbx, "write_file"):
        await sbx.write_file(path, content)
    else:
        b64 = base64.b64encode(content.encode("utf-8")).decode("ascii")
        await sbx.exec(
            ["sh", "-lc", f"printf '%s' {{b64!r}} | base64 -d > {{path}}"],
            timeout=SANDBOX_TIMEOUT_SEC,
        )


def _build_samples() -> list[Sample]:
    return [
        Sample(
            id=row["id"],
            input=row["input"],
            target=row["target"],
            metadata=row["metadata"],
        )
        for row in RAW_SAMPLES
    ]


@scorer(metrics=[accuracy(), stderr()])
def evalbox_patch_scorer() -> Scorer:
    """Split 3-dimension patch-applying scorer inside the pinned evalbox sandbox."""

    async def score(state: TaskState, target: Target) -> Score:
        completion = state.output.completion or ""
        raw_diff = _extract_unified_diff(completion)
        if not raw_diff:
            return Score(
                value=0.0,
                answer=completion[:2000],
                explanation="No valid unified diff (missing ---/+++/@@ hunks) found in completion.",
                metadata={{
                    "patch_applies": 0,
                    "check_passed": 0,
                    "git_metadata_valid": None,
                    "git_metadata_status": "no_diff",
                }},
            )

        normalized_diff, has_index_line = _normalize_unified_diff(raw_diff)
        sbx = sandbox()

        claims, problem = _index_plan(raw_diff) if has_index_line else ({{}}, None)
        before = {{path: await _blob(sbx, path) for path in claims}}

        await _stage_patch(sbx, "/tmp/nirry_candidate.patch", normalized_diff)
        apply_res = await sbx.exec(
            [
                "sh",
                "-lc",
                "(git apply --check /tmp/nirry_candidate.patch && git apply /tmp/nirry_candidate.patch) "
                "|| (patch --dry-run --batch --forward -p1 -i /tmp/nirry_candidate.patch "
                "&& patch --batch --forward -p1 -i /tmp/nirry_candidate.patch)",
            ],
            timeout=SANDBOX_TIMEOUT_SEC,
        )
        git_metadata_valid, git_metadata_status = await _metadata_score(
            sbx, claims, problem, before, apply_res.success
        )
        if not apply_res.success:
            return Score(
                value=0.0,
                answer=normalized_diff[:2000],
                explanation=f"Unified diff failed to apply in sandbox (exit={{apply_res.returncode}}).",
                metadata={{
                    "patch_applies": 0,
                    "check_passed": 0,
                    "git_metadata_valid": git_metadata_valid,
                    "git_metadata_status": git_metadata_status,
                }},
            )

        stage_check = str((state.metadata or {{}}).get("stage_check") or "").strip()
        if not stage_check:
            return Score(
                value=0.0,
                answer=normalized_diff[:2000],
                explanation=(
                    "Patch applied cleanly, but sample metadata defines no stage_check command; "
                    "refusing unverified 1.0."
                ),
                metadata={{
                    "patch_applies": 1,
                    "check_passed": None,
                    "git_metadata_valid": git_metadata_valid,
                    "git_metadata_status": git_metadata_status,
                }},
            )

        chk_res = await sbx.exec(
            ["sh", "-lc", stage_check],
            timeout=SANDBOX_TIMEOUT_SEC,
        )
        check_passed = 1 if chk_res.success else 0
        return Score(
            value=1.0 if chk_res.success else 0.0,
            answer=normalized_diff[:2000],
            explanation=(
                f"Patch applied; stage_check {{'passed' if chk_res.success else 'failed'}} "
                f"(exit={{chk_res.returncode}}, git_metadata={{git_metadata_status}})."
            ),
            metadata={{
                "patch_applies": 1,
                "check_passed": check_passed,
                "git_metadata_valid": git_metadata_valid,
                "git_metadata_status": git_metadata_status,
            }},
        )

    return score


@task
def {fn_name}() -> Task:
    """Nirry public open-audit task exported for UK AISI Inspect AI."""
    return Task(
        dataset=MemoryDataset(_build_samples(), name={fn_name!r}),
        solver=[system_message(SYSTEM_PROMPT), generate()],
        scorer=evalbox_patch_scorer(),
        sandbox=SandboxEnvironmentSpec(
            type="docker",
            config=EVALBOX_IMAGE,
        ),
        metadata={{
            "standard": "NBS-v1",
            "evalbox_image": EVALBOX_IMAGE,
            "sample_count": len(RAW_SAMPLES),
        }},
    )
'''
    ast.parse(source, filename=f"{fn_name}.py")
    return source


def export_bundle_file(
    input_path: Path,
    output_path: Path,
    *,
    task_name: str = "nirry_open_audit",
    evalbox_image: str = DEFAULT_EVALBOX_IMAGE,
    sandbox_timeout_sec: int = 300,
    allow_non_public: bool = False,
) -> int:
    """Load bundle JSON or JSONL file and write an Inspect AI Python task file."""
    raw = input_path.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError(f"Empty input bundle file: {input_path}")
    bundles: List[Dict[str, Any]]
    if input_path.suffix.lower() == ".jsonl":
        bundles = [json.loads(line) for line in raw.splitlines() if line.strip()]
    else:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            bundles = parsed
        elif isinstance(parsed, dict):
            bundles = [parsed]
        else:
            raise ValueError(f"Expected JSON object or list in {input_path}")
    code = export_bundle_to_inspect_py(
        bundles,
        task_name=task_name,
        evalbox_image=evalbox_image,
        sandbox_timeout_sec=sandbox_timeout_sec,
        allow_non_public=allow_non_public,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(code)
    return len(bundles)
