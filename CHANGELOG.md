# Changelog

All notable changes to `nirry-inspect-bridge` will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.2] - 2026-12-29

### Fixed
- Verified optional `git index` blob SHA prefixes (including exact final newlines), file modes, and duplicate or malformed `index` headers directly against sandbox file contents and Git blobs in `outbound.py` (`evalbox_patch_scorer`), preventing false-valid `git_metadata_valid` scores when `git apply --check` ignores bogus blob hashes without `--index`.

## [0.1.1] - 2026-12-29

### Changed
- Replaced placeholder `evalbox_patch_scorer` template in `outbound.py` with a 3-dimension split patch-applying scorer (`patch_applies`, `check_passed`, `git_metadata_valid`) that extracts real unified diffs (`---`/`+++`/`@@`), normalizes optional `git index` lines without breaking hunk application, executes `state.metadata["stage_check"]` inside the sandbox, and refuses unverified `1.0` scores when `stage_check` is empty.
- Updated generated `SYSTEM_PROMPT` to omit optional `git index` metadata lines rather than guessing blob hashes and to preserve exact function/module signatures expected by the external harness.

### Fixed
- Escaped HTML title interpolation (`html.escape(..., quote=True)`) and replaced dynamic `innerHTML` rendering with `document.createElement` + `textContent` and strict CSS class allowlists in `playable_replay.py`.
- Escaped `<!--` inside inline JSON script payloads in `playable_replay.py`.
- Rolled up child `gen_ai.usage.cache_read_input_tokens` onto the root span attributes in `work_run_to_spans`.
- Validated `budget_usd` in `_build_arms` to reject non-finite, boolean, zero, and negative budgets with `ValueError`.

## [0.1.0] - 2026-12-29

### Added
- Inbound converter from *SWE-bench Verified* and *BigCodeBench* JSONL task dictionaries into `NirryCore` 5-arm task bundles with strict `job.stage.check != block.check` collision guard.
- Outbound exporter from Nirry public open-audit task bundles into runnable UK AISI `Inspect AI` (`inspect_ai`) Python task files with `evalbox` Docker digest placeholders and scorer templates.
- OpenTelemetry GenAI semantic-convention JSONL span exporter capturing token usage, `cw5m`/`cw1h` cache writes, cost, and arm metadata.
- Zero-dependency Orthant-inspired dark-mode interactive HTML Swarm Replay Widget generator (`playable_replay.py`) plus `examples/sample_swarm_replay.html`.
- Formal `NBS-v1-SPEC.md` 3-Tier Nirry Benchmark Standard specification (`Nirry-Collab`, `Fourfold-Bench`, and prospective `LongHorizon-World`).
- JSON Schema Draft 2020-12 definitions in `schemas/leaderboard.schema.json` and `schemas/fourfold_belief_probe.schema.json`.
- `reproduce_figures.py` single-command summary table and SVG manifest verifier for `pairedstat`-compatible JSONL rows.
- Unified `nirry-bridge` CLI and comprehensive `unittest` suite.
