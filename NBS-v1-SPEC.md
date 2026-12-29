# Nirry Benchmark Standard — `NBS-v1` Specification

**Version:** `1.0.0-draft`  
**Status:** Active Track 1 specification (`LongHorizon-World` suite remains *prospective*, pending explicit owner Track 2 → Track 1 promotion)  
**Maintainer:** Nirry Labs (`labs@nirry.net`)  
**Reference Site:** `https://nirry.net`

---

## 1. Purpose

The **Nirry Benchmark Standard (`NBS-v1`)** defines a three-tier disclosure, contamination-control, and reproducibility protocol for multi-agent coding economics, multi-player strategic deliberation, and prospective long-horizon world-model evaluation.

Every benchmark suite released under `NBS-v1` separates **public transparency** (allowing external inspection, playable exploration, and independent replication) from **sealed evaluation validity** (protecting holdout items against memorization and leakage).

---

## 2. Three-Tier Architecture

| Tier | Name | Share of Suite | Distribution | Purpose |
| :--- | :--- | :---: | :--- | :--- |
| **Tier 1** | **Playable Taste** | 3–6 curated items | Interactive browser widget (`/test-kit/`) | Immediate human intuition: anyone can inspect, step through, and challenge a real task shape before citing a number. |
| **Tier 2** | **Public Open-Audit Split** | **20–25%** | Public JSONL + `Inspect AI` task exports (`nirry-dev`) | Full schema audit, harness verification, prompt/checker fairness review, and CI regression testing. |
| **Tier 3** | **Air-Gapped Sealed Holdout** | **75–80%** | Offline sealed storage + `sealedlog` hash chain | Official leaderboard scoring, paired statistical comparisons (`pairedstat`), and archival publications. Never pushed to public Git or training pipelines. |

### 2.1 Mandatory Invariants Across All Tiers

1. **Stage/Block Check Separation:** For software engineering tasks, `job.stage.check != block.check`. An executing stage may never see or run the sealed evaluation check used to score completion.
2. **Pre-Committed Digest Anchoring:** Before any scored run executes, the manifest hash of the sealed split, scoring container image digest (`evalbox`), and pricing table snapshot (`prices-YYYY-MM.json`) are appended to a tamper-evident `sealedlog` SHA-256 chain.
3. **Matched-Budget Accounting:** Cost claims report exact billed tokens (including `cache_write_5m`, `cache_write_1h`, and `cache_read`), wall-clock time, provider/model snapshots, and uncertainty intervals alongside pass rates.
4. **Honest Negative Reporting:** Runs that refute a pre-registered hypothesis, hit budget ceilings, or fail verification remain part of the denominator. Omitting failed arms violates `NBS-v1`.
5. **Canary Isolation:** Public-facing Tier 1 and Tier 2 artifacts carry clean-room canary identifiers and undergo automated OPSEC and leakage screening prior to publication.

---

## 3. Benchmark Suites

### 3.1 `Nirry-Collab` (Suite ID: `nirry-collab`)

- **Track:** Track 1 (Public Research Path)
- **Premise:** *The Economics of Collaborative Intelligence* — measuring how many affordable builder turns and verification steps are required to match or exceed a frontier solo model at matched USD budget.
- **Canonical Design (Study 01):** 60 coding tasks × 5 unbundled arms × 3 repeats = 900 matched-budget runs.
  - **Arm `A` — Frontier Solo:** Single high-capability model solving end-to-end.
  - **Arm `B` — Iterative Affordable Solo:** Lower-cost model iterating with local stage feedback (`B₁` / `B*`).
  - **Arm `C` — Prose Team:** Multi-role builders communicating through free-form natural-language handoffs.
  - **Arm `D` — Zero-Prose Symbolic Team:** Multi-role builders communicating strictly through structured symbolic witness artifacts (diffs, signatures, failing assertions, contract hashes).
  - **Arm `E` — Cross-Family Executing Verifier Team:** Builder team paired with an independent model family executing checks and issuing line-level bug citations.
- **Grading:** Rootless Linux container grader (`evalbox`) with pinned image digest, hidden Tier 3 test patches, and mutation-kill target (≥ 90% on eligible verification suites).
- **Tier Breakdown:**
  - Tier 1: Playable interactive swarm replay (`examples/sample_swarm_replay.html` / `/test-kit/`).
  - Tier 2: 20–25% open-audit task bundles exportable via `nirry-bridge outbound` to UK AISI `Inspect AI`.
  - Tier 3: 75–80% air-gapped holdout verified via `nirry-bridge inbound` stage/block collision guard and sealed scoring ledger.
- **Primary Metrics:** Verified pass rate, cost per solved task (USD), cache reuse ratio (`cache_read / prompt_tokens`), tokens per handoff (`Arm C` vs `Arm D`), cross-family verifier precision/recall, paired difference with bootstrap CI.

### 3.2 `Fourfold-Bench` (Suite ID: `fourfold-bench`)

- **Track:** Track 1 (Public Research Path)
- **Premise:** Controlled multi-agent strategic evaluation examining reasoning, coordination, belief updating, and commitment fidelity across repeated structured interactions.
- **Design Features:**
  - Fixed-seed scenario scheduling with role rotation and symmetry checks.
  - Deterministic rule engine with full event replay and hash-chained match transcripts.
  - Optional private **pre-turn belief/intent probe** records (`schemas/fourfold_belief_probe.schema.json`) captured before an agent's public action so epistemic calibration can be audited separately from post-hoc rationalization.
- **Tier Breakdown:**
  - Tier 1: Curated interactive match replay showcasing a pivotal strategic turn.
  - Tier 2: 20–25% open-audit rulebook scenarios, reference bots, and probe schemas.
  - Tier 3: 75–80% sealed evaluation seeds and matched panel schedules.
- **Primary Metrics:** Elo / Bradley-Terry rating with bootstrap CIs, win/draw/loss margins by seat, Brier score / calibration error on optional pre-turn probes, protocol violation rate, and token/cost efficiency.

### 3.3 `LongHorizon-World` (Suite ID: `longhorizon-world`) — *PROSPECTIVE*

> **Compartmentalization Notice:** `LongHorizon-World` is **prospective only** and is **explicitly pending owner Track 2 → Track 1 promotion**. No private Track 2 archives, local self-study histories, or observer logs are included in, referenced by, or released under `NBS-v1` unless explicitly promoted and authorized by the owner.

- **Track:** Track 2 (Private Self-Study) → Prospective Track 1 candidate
- **Premise:** Prospective fresh-history evaluation of world-model next-state prediction over long consecutive sequences with strict historical exclusion boundaries.
- **Prospective Qualification Rules (if promoted):**
  - Historical data prior to a hash-chained cutoff manifest are permanently excluded.
  - Gaps may never be bridged; consecutive run lengths must meet pre-registered practice + scored block minimums prior to inference.
  - Exact input schema and timing checks must pass before scoring.
- **Tier Breakdown (upon promotion):**
  - Tier 1: Synthetic toy dynamics explorer illustrating prediction-error feedback modes.
  - Tier 2: 20–25% synthetic/open-audit validation traces and scoring code.
  - Tier 3: 75–80% strictly fresh, uninspected holdout horizons sealed prior to collection.

---

## 4. Telemetry & Submission Formats

- **Trace Telemetry:** OpenTelemetry GenAI semantic-convention JSONL spans emitted by `nirry_inspect_bridge.otel` (carrying `gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `nirry.cache.write_5m_tokens`, `nirry.cache.write_1h_tokens`, `nirry.cost_usd`, and `nirry.arm`).
- **Public Leaderboard Entry:** Validated against `schemas/leaderboard.schema.json` (JSON Schema Draft 2020-12).
- **Pre-Turn Belief/Intent Probe (Fourfold v2):** Validated against `schemas/fourfold_belief_probe.schema.json` (JSON Schema Draft 2020-12).
- **Figure Reproduction:** Summary tables and SVG manifest verification executed via `reproduce_figures.py` over `pairedstat`-compatible JSONL rows.

---

## 5. Versioning & Governance

- Breaking changes to task schema, grading container contracts, or split ratios require a major standard bump (`NBS-v2`).
- Additive optional fields (such as optional probe fields or additional telemetry attributes) increment the minor version.
- Every published benchmark result cites the exact `NBS-v1` spec version, suite ID, container image digest, and `sealedlog` head seal.
