"""Command-line interface for nirry-inspect-bridge (`nirry-bridge`)."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .inbound import convert_jsonl_file
from .otel import export_traces_to_jsonl
from .outbound import DEFAULT_EVALBOX_IMAGE, export_bundle_file
from .playable_replay import write_swarm_replay_html


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nirry-bridge",
        description="Interop bridge for NBS-v1: SWE-bench/BigCodeBench, Inspect AI, OTel GenAI, and HTML swarm replays.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_in = sub.add_parser("inbound", help="Convert SWE-bench / BigCodeBench JSONL -> NirryCore 5-arm bundle JSONL.")
    p_in.add_argument("input", type=Path, help="Input JSONL file.")
    p_in.add_argument("-o", "--output", type=Path, required=True, help="Output bundle JSONL file.")
    p_in.add_argument("--source", default="auto", choices=["auto", "swebench_verified", "bigcodebench"])
    p_in.add_argument("--stage-check", default=None, help="Override job.stage.check command.")
    p_in.add_argument("--split", default="public_open_audit", help="Target NBS-v1 split name.")
    p_in.add_argument("--budget-usd", type=float, default=0.75, help="Per-arm budget cap USD.")

    p_out = sub.add_parser("outbound", help="Export public open-audit bundles -> UK AISI Inspect AI Python task.")
    p_out.add_argument("input", type=Path, help="Input bundle JSON or JSONL file.")
    p_out.add_argument("-o", "--output", type=Path, required=True, help="Output Python task file.")
    p_out.add_argument("--task-name", default="nirry_open_audit", help="Inspect AI @task function name.")
    p_out.add_argument("--evalbox-image", default=DEFAULT_EVALBOX_IMAGE, help="Pinned evalbox Docker image digest.")
    p_out.add_argument("--timeout", type=int, default=300, help="Sandbox exec timeout seconds.")
    p_out.add_argument("--allow-non-public", action="store_true", help="Override public-split guard.")

    p_otel = sub.add_parser("otel", help="Convert Study01Ledger / WorkRun JSONL -> OpenTelemetry GenAI JSONL spans.")
    p_otel.add_argument("input", type=Path, help="Input trace JSONL file.")
    p_otel.add_argument("-o", "--output", type=Path, required=True, help="Output OTel spans JSONL file.")

    p_rep = sub.add_parser("replay", help="Generate self-contained dark-mode HTML Swarm Replay Widget.")
    p_rep.add_argument("-o", "--output", type=Path, default=Path("examples/sample_swarm_replay.html"))

    args = parser.parse_args(argv)
    if args.command == "inbound":
        n = convert_jsonl_file(
            args.input,
            args.output,
            source=args.source,
            stage_check=args.stage_check,
            split=args.split,
            budget_usd=args.budget_usd,
        )
        print(f"Converted {n} task(s) -> {args.output}")
        return 0

    if args.command == "outbound":
        n = export_bundle_file(
            args.input,
            args.output,
            task_name=args.task_name,
            evalbox_image=args.evalbox_image,
            sandbox_timeout_sec=args.timeout,
            allow_non_public=args.allow_non_public,
        )
        print(f"Exported {n} bundle(s) -> {args.output}")
        return 0

    if args.command == "otel":
        n = export_traces_to_jsonl(args.input, args.output)
        print(f"Exported {n} OpenTelemetry span(s) -> {args.output}")
        return 0

    if args.command == "replay":
        out = write_swarm_replay_html(args.output)
        print(f"Wrote swarm replay widget -> {out}")
        return 0

    return 2
