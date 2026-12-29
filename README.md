# nirry-inspect-bridge

Zero-dependency interoperability bridge for the **Nirry Benchmark Standard (`NBS-v1`)**.

Connects Nirry evaluation suites with:
- **Inbound (`nirry_inspect_bridge.inbound`):** *SWE-bench Verified* and *BigCodeBench* JSONL task dictionaries → `NirryCore` 5-arm task bundle JSON specs (`A`, `B`, `C`, `D`, `E`), enforcing `job.stage.check != block.check` collision protection.
- **Outbound (`nirry_inspect_bridge.outbound`):** Nirry public open-audit task bundles → runnable UK AISI **Inspect AI** (`inspect_ai`) Python task modules with `evalbox` Docker digest placeholders and scorer templates.
- **Telemetry (`nirry_inspect_bridge.otel`):** `Study01Ledger` / `WorkRun` trace dicts → **OpenTelemetry GenAI** semantic-convention JSONL spans (including `nirry.cache.write_5m_tokens`, `nirry.cache.write_1h_tokens`, `nirry.cost_usd`, and `nirry.arm`).
- **Playable Science (`nirry_inspect_bridge.playable_replay`):** Self-contained, Orthant-inspired dark-mode interactive HTML Swarm Replay Widget generator (zero external CDNs, strict OPSEC cleanliness). Open [`examples/sample_swarm_replay.html`](examples/sample_swarm_replay.html) directly in any browser.
- **Specification & Schemas:** [`NBS-v1-SPEC.md`](NBS-v1-SPEC.md), [`schemas/leaderboard.schema.json`](schemas/leaderboard.schema.json), and [`schemas/fourfold_belief_probe.schema.json`](schemas/fourfold_belief_probe.schema.json).
- **Figure Reproduction (`reproduce_figures.py`):** Single-command summary tables and SVG manifest checker over `pairedstat`-compatible JSONL rows.

## Installation

Pure Python 3.9+ standard library — zero runtime dependencies.

```bash
pip install -e .
```

## CLI Usage

```bash
# Convert SWE-bench Verified or BigCodeBench JSONL -> NirryCore 5-arm bundle JSONL
nirry-bridge inbound tasks.jsonl -o nirry_bundles.jsonl --source auto

# Export public open-audit NirryCore bundle JSON -> Inspect AI Python task file
nirry-bridge outbound bundle.json -o eval_task.py

# Convert Study01Ledger / WorkRun JSONL traces -> OpenTelemetry GenAI JSONL spans
nirry-bridge otel ledger.jsonl -o otel_spans.jsonl

# Generate a self-contained dark-mode HTML swarm replay widget
nirry-bridge replay -o examples/sample_swarm_replay.html

# Reproduce summary table and verify SVG manifest from pairedstat JSONL rows
python reproduce_figures.py rows.jsonl --svg-manifest manifest.json
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT © Nirry (`labs@nirry.net`). See [`CITATION.cff`](CITATION.cff) for citation metadata.
