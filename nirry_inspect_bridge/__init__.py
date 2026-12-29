"""nirry-inspect-bridge: zero-dependency interop for the Nirry Benchmark Standard (NBS-v1)."""

from .inbound import (
    DEFAULT_FIVE_ARMS,
    StageCheckCollisionError,
    convert_bigcodebench_task,
    convert_jsonl_file,
    convert_swebench_task,
    convert_task,
)
from .otel import (
    build_span,
    export_traces_to_jsonl,
    ledger_record_to_spans,
    work_run_to_spans,
)
from .outbound import (
    DEFAULT_EVALBOX_IMAGE,
    NonPublicSplitError,
    export_bundle_to_inspect_py,
    export_bundle_file,
)
from .playable_replay import (
    build_synthetic_swarm_run,
    render_swarm_replay_html,
    write_swarm_replay_html,
)

__version__ = "0.1.1"

__all__ = [
    "__version__",
    "DEFAULT_FIVE_ARMS",
    "DEFAULT_EVALBOX_IMAGE",
    "StageCheckCollisionError",
    "NonPublicSplitError",
    "convert_swebench_task",
    "convert_bigcodebench_task",
    "convert_task",
    "convert_jsonl_file",
    "export_bundle_to_inspect_py",
    "export_bundle_file",
    "build_span",
    "ledger_record_to_spans",
    "work_run_to_spans",
    "export_traces_to_jsonl",
    "build_synthetic_swarm_run",
    "render_swarm_replay_html",
    "write_swarm_replay_html",
]
