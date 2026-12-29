"""Zero-dependency generator for the Orthant-inspired dark-mode HTML Swarm Replay Widget.

Produces a completely self-contained HTML file with:
  - #06070a ground, crisp system monospace/sans typography, #1e293b borders
  - Restrained teal (#2fe6d0), amber (#f59e0b), and rose (#fb7185) accents
  - Timeline scrubber across a synthetic 5-arm coding run (A, B, C, D, E)
  - Live cent-by-cent USD ticker & Builder 2-4 prompt-cache visualization (cw1h vs cache_read)
  - Interactive toggle comparing Arm C (prose handoff) vs Arm D (zero-prose symbolic witness)
  - Clickable line-level cross-family verifier bug citation card
  - Zero external CDN dependencies and strict OPSEC cleanliness (publish-check compatible)
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional


def build_synthetic_swarm_run() -> Dict[str, Any]:
    """Return an illustrative synthetic 5-arm coding run for interactive replay."""
    return {
        "schema": "nirry.swarm_replay.v1",
        "title": "Bounded Sliding Window Rate Gate",
        "subtitle": "Illustrative synthetic 5-arm run · Playable Science replay",
        "synthetic": True,
        "budget_cap_usd": 0.40,
        "arms": [
            {
                "id": "A",
                "label": "Arm A",
                "name": "Frontier Solo",
                "accent": "amber",
                "status": "passed",
                "total_usd": 0.34,
                "handoff_tokens": 0,
                "notes": "Single frontier pass solved cleanly at higher unit cost.",
            },
            {
                "id": "B",
                "label": "Arm B",
                "name": "Iterative Affordable Solo",
                "accent": "amber",
                "status": "partial",
                "total_usd": 0.14,
                "handoff_tokens": 0,
                "notes": "Missed burst-boundary wrap-around after local stage check.",
            },
            {
                "id": "C",
                "label": "Arm C",
                "name": "Prose Team",
                "accent": "rose",
                "status": "partial",
                "total_usd": 0.21,
                "handoff_tokens": 1140,
                "notes": "Verbose prose handoff obscured strict inclusive boundary rule.",
            },
            {
                "id": "D",
                "label": "Arm D",
                "name": "Zero-Prose Symbolic Team",
                "accent": "teal",
                "status": "passed",
                "total_usd": 0.16,
                "handoff_tokens": 168,
                "notes": "Compact typed witness preserved exact boundary invariant.",
            },
            {
                "id": "E",
                "label": "Arm E",
                "name": "Cross-Family Verifier Team",
                "accent": "teal",
                "status": "passed",
                "total_usd": 0.19,
                "handoff_tokens": 212,
                "notes": "Independent verifier caught off-by-one eviction before commit.",
            },
        ],
        "handoff_comparison": {
            "arm_c": {
                "title": "Arm C · Prose Handoff",
                "tokens": 1140,
                "bytes": 4680,
                "ambiguity_flags": 3,
                "cache_reuse_pct": 42,
                "excerpt": (
                    "Builder 1 note: I drafted the sliding window helper and tried to "
                    "handle older timestamps carefully. Mostly it drops items that look "
                    "expired when the new request arrives, though double-check whether "
                    "equal timestamps count as inside the window or should be trimmed "
                    "first before measuring capacity. Also watch clock jitter when two "
                    "events arrive back to back."
                ),
            },
            "arm_d": {
                "title": "Arm D · Zero-Prose Symbolic Witness",
                "tokens": 168,
                "bytes": 512,
                "ambiguity_flags": 0,
                "cache_reuse_pct": 89,
                "excerpt": (
                    "contract: allow(ts_ms, limit, win_ms) -> bool\n"
                    "invariant: evict while head <= ts_ms - win_ms\n"
                    "boundary:  (ts=1000, head=0, win=1000) => evict\n"
                    "capacity:  len(buf) < limit before push\n"
                    "stage_chk: pass(4/4)  hash: 9f4c21a8"
                ),
            },
        },
        "cache_builders": [
            {"builder": "Builder 1", "cw1h": 18400, "cache_read": 0, "uncached": 2100},
            {"builder": "Builder 2", "cw1h": 1200, "cache_read": 18400, "uncached": 950},
            {"builder": "Builder 3", "cw1h": 800, "cache_read": 19600, "uncached": 720},
            {"builder": "Builder 4", "cw1h": 600, "cache_read": 20400, "uncached": 640},
        ],
        "verifier_citation": {
            "badge": "Cross-Family Verifier · Line-Level Citation",
            "verifier_family": "Independent Model Family (Executing Check)",
            "severity": "high",
            "module_label": "window/gate_core",
            "line_range": "lines 42 to 45",
            "summary": "Inclusive subtraction leaves expired boundary entry in window queue.",
            "rationale": (
                "Using strict less-than keeps an entry stamped exactly one full window "
                "behind the incoming timestamp, rejecting a legal request at burst reset."
            ),
            "resolution": "Switched eviction condition from '<' to '<=' and added exact-edge test.",
            "diff_lines": [
                {"num": 40, "kind": "ctx", "text": "  cutoff = now_ms - window_ms"},
                {"num": 41, "kind": "ctx", "text": "  while queue:"},
                {"num": 42, "kind": "del", "text": "-   if queue[0] < cutoff: queue.popleft()"},
                {"num": 43, "kind": "add", "text": "+   if queue[0] <= cutoff: queue.popleft()"},
                {"num": 44, "kind": "ctx", "text": "    else: break"},
                {"num": 45, "kind": "ctx", "text": "  if len(queue) >= limit: return False"},
            ],
        },
        "events": [
            {
                "step": 0,
                "t_sec": 0,
                "arm": "A",
                "actor": "Coordinator",
                "phase": "Dispatch",
                "summary": "Sealed holdout separated from visible stage check; 5 arms launched at matched budget.",
                "usd_cumulative": 0.00,
                "cache_event": "cold",
                "tokens_in": 0,
                "tokens_out": 0,
                "has_citation": False,
            },
            {
                "step": 1,
                "t_sec": 6,
                "arm": "A",
                "actor": "Frontier Solo",
                "phase": "Plan + Patch",
                "summary": "Arm A generates single-pass solution with explicit inclusive cutoff guard.",
                "usd_cumulative": 0.07,
                "cache_event": "cw1h",
                "tokens_in": 18400,
                "tokens_out": 1420,
                "has_citation": False,
            },
            {
                "step": 2,
                "t_sec": 12,
                "arm": "B",
                "actor": "Affordable Solo",
                "phase": "Draft Patch",
                "summary": "Arm B writes initial queue evictor using strict '<' comparison.",
                "usd_cumulative": 0.10,
                "cache_event": "cw1h",
                "tokens_in": 12200,
                "tokens_out": 860,
                "has_citation": False,
            },
            {
                "step": 3,
                "t_sec": 18,
                "arm": "C",
                "actor": "Builder 1 (Arm C)",
                "phase": "Prose Handoff",
                "summary": "Arm C emits 1,140-token prose memo leaving exact timestamp equality ambiguous.",
                "usd_cumulative": 0.14,
                "cache_event": "cw1h",
                "tokens_in": 15600,
                "tokens_out": 1140,
                "has_citation": False,
            },
            {
                "step": 4,
                "t_sec": 24,
                "arm": "D",
                "actor": "Builder 2 (Arm D)",
                "phase": "Cache Read + Witness",
                "summary": "Arm D consumes 168-token symbolic witness with 18.4k warm cache_read tokens.",
                "usd_cumulative": 0.17,
                "cache_event": "cache_read",
                "tokens_in": 19600,
                "tokens_out": 310,
                "has_citation": False,
            },
            {
                "step": 5,
                "t_sec": 31,
                "arm": "D",
                "actor": "Builder 3 (Arm D)",
                "phase": "Patch Synthesis",
                "summary": "Builder 3 extends warm prefix (19.6k cache_read) and satisfies all stage checks.",
                "usd_cumulative": 0.21,
                "cache_event": "cache_read",
                "tokens_in": 20400,
                "tokens_out": 420,
                "has_citation": False,
            },
            {
                "step": 6,
                "t_sec": 38,
                "arm": "E",
                "actor": "Cross-Family Verifier",
                "phase": "Bug Citation",
                "summary": "Verifier executes boundary probe, flags line 42 strict '<' bug with patch citation.",
                "usd_cumulative": 0.26,
                "cache_event": "cache_read",
                "tokens_in": 21000,
                "tokens_out": 540,
                "has_citation": True,
            },
            {
                "step": 7,
                "t_sec": 45,
                "arm": "E",
                "actor": "Builder 4 (Arm E)",
                "phase": "Targeted Repair",
                "summary": "Builder 4 applies 1-line '<=' repair using warm 20.4k cache_read prefix.",
                "usd_cumulative": 0.31,
                "cache_event": "cache_read",
                "tokens_in": 21040,
                "tokens_out": 190,
                "has_citation": True,
            },
            {
                "step": 8,
                "t_sec": 52,
                "arm": "E",
                "actor": "Sealed Grader",
                "phase": "Final Verdict",
                "summary": "Holdout verdicts recorded: A, D, and E pass; B and C fail burst-edge check.",
                "usd_cumulative": 0.34,
                "cache_event": "cache_read",
                "tokens_in": 21040,
                "tokens_out": 0,
                "has_citation": True,
            },
        ],
    }


def _safe_json_for_script(data: Mapping[str, Any]) -> str:
    return (
        json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        .replace("</", "<\\/")
        .replace("<!--", "\\u003c!--")
    )


def render_swarm_replay_html(run_data: Optional[Mapping[str, Any]] = None) -> str:
    """Render a self-contained dark-mode interactive HTML Swarm Replay Widget."""
    payload = dict(run_data) if run_data is not None else build_synthetic_swarm_run()
    title = str(payload.get("title") or "Swarm Replay")
    safe_title = html.escape(title, quote=True)
    json_blob = _safe_json_for_script(payload)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} · Nirry Playable Science</title>
<style>
  :root {{
    --bg: #06070a;
    --surface: #0c0f16;
    --surface-2: #111622;
    --line: #1e293b;
    --line-bright: #334155;
    --fg: #e2e8f0;
    --muted: #8b9bb4;
    --accent: #2fe6d0;
    --accent-dim: rgba(47, 230, 208, 0.14);
    --amber: #f59e0b;
    --amber-dim: rgba(245, 158, 11, 0.14);
    --rose: #fb7185;
    --rose-dim: rgba(251, 113, 133, 0.14);
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    --sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--fg);
    font-family: var(--sans);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }}
  .shell {{
    max-width: 1120px;
    margin: 0 auto;
    padding: 28px 20px 44px;
  }}
  .topbar {{
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    border-bottom: 1px solid var(--line);
    padding-bottom: 18px;
    margin-bottom: 20px;
  }}
  .kicker {{
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 4px;
  }}
  h1 {{
    margin: 0;
    font-size: 24px;
    font-weight: 600;
    letter-spacing: -0.02em;
  }}
  .subtitle {{
    color: var(--muted);
    font-size: 13px;
    margin-top: 4px;
  }}
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--mono);
    font-size: 11px;
    padding: 4px 10px;
    border: 1px solid var(--line-bright);
    border-radius: 999px;
    color: var(--muted);
    background: var(--surface);
  }}
  .badge-dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
  }}
  .grid-top {{
    display: grid;
    grid-template-columns: 1.4fr 1fr;
    gap: 16px;
    margin-bottom: 16px;
  }}
  .grid-mid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 16px;
  }}
  @media (max-width: 840px) {{
    .grid-top, .grid-mid {{ grid-template-columns: 1fr; }}
  }}
  .panel {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px 18px;
  }}
  .panel-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 12px;
  }}
  .panel-title {{
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
  }}
  .ticker-row {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
  }}
  .usd-ticker {{
    font-family: var(--mono);
    font-size: 32px;
    font-weight: 600;
    color: var(--accent);
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
  }}
  .cap-meta {{
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
  }}
  .controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }}
  button {{
    font-family: var(--mono);
    font-size: 12px;
    color: var(--fg);
    background: var(--surface-2);
    border: 1px solid var(--line-bright);
    border-radius: 6px;
    padding: 6px 11px;
    cursor: pointer;
    transition: border-color 140ms ease, background 140ms ease, color 140ms ease;
  }}
  button:hover {{
    border-color: var(--accent);
    color: var(--accent);
  }}
  button.active {{
    background: var(--accent-dim);
    border-color: var(--accent);
    color: var(--accent);
  }}
  input[type="range"] {{
    width: 100%;
    accent-color: var(--accent);
    cursor: pointer;
    margin: 6px 0 8px;
  }}
  .timeline-meta {{
    display: flex;
    justify-content: space-between;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
  }}
  .event-card {{
    margin-top: 12px;
    padding: 12px;
    border-radius: 8px;
    background: var(--surface-2);
    border: 1px solid var(--line);
  }}
  .event-top {{
    display: flex;
    justify-content: space-between;
    gap: 8px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    margin-bottom: 6px;
  }}
  .event-actor {{ color: var(--fg); font-weight: 600; }}
  .event-summary {{ font-size: 13px; color: var(--fg); margin: 0; }}
  .arm-list {{
    display: grid;
    gap: 8px;
  }}
  .arm-row {{
    display: grid;
    grid-template-columns: 58px 1fr 70px 64px;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    border-radius: 7px;
    border: 1px solid var(--line);
    background: var(--surface-2);
    font-size: 12px;
  }}
  .arm-row.current {{ border-color: var(--accent); box-shadow: inset 2px 0 0 var(--accent); }}
  .arm-id {{ font-family: var(--mono); font-weight: 600; }}
  .arm-usd {{ font-family: var(--mono); text-align: right; font-variant-numeric: tabular-nums; }}
  .pill {{
    font-family: var(--mono);
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 2px 7px;
    border-radius: 999px;
    text-align: center;
  }}
  .pill.teal {{ background: var(--accent-dim); color: var(--accent); }}
  .pill.amber {{ background: var(--amber-dim); color: var(--amber); }}
  .pill.rose {{ background: var(--rose-dim); color: var(--rose); }}
  .cache-bars {{
    display: grid;
    gap: 11px;
  }}
  .cache-label-row {{
    display: flex;
    justify-content: space-between;
    font-family: var(--mono);
    font-size: 11px;
    margin-bottom: 4px;
  }}
  .bar-track {{
    display: flex;
    height: 12px;
    border-radius: 4px;
    overflow: hidden;
    background: #080a0f;
    border: 1px solid var(--line);
  }}
  .seg-cw1h {{ background: var(--amber); }}
  .seg-read {{ background: var(--accent); }}
  .seg-uncached {{ background: #475569; }}
  .legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 12px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
  }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 6px; }}
  .swatch {{ width: 9px; height: 9px; border-radius: 2px; display: inline-block; }}
  .stat-strip {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 10px 0 12px;
  }}
  .stat-box {{
    background: var(--surface-2);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 8px 10px;
  }}
  .stat-label {{ font-family: var(--mono); font-size: 10px; color: var(--muted); text-transform: uppercase; }}
  .stat-val {{ font-family: var(--mono); font-size: 17px; font-weight: 600; margin-top: 2px; }}
  pre.payload {{
    margin: 0;
    padding: 12px;
    border-radius: 7px;
    border: 1px solid var(--line);
    background: #080a0f;
    color: var(--fg);
    font-family: var(--mono);
    font-size: 12px;
    line-height: 1.5;
    white-space: pre-wrap;
    word-break: break-word;
  }}
  .citation-card {{
    width: 100%;
    text-align: left;
    padding: 14px 16px;
    background: var(--surface-2);
    border: 1px solid var(--line-bright);
    border-radius: 8px;
    color: var(--fg);
  }}
  .citation-card:hover {{ border-color: var(--rose); }}
  .citation-card.open {{ border-color: var(--accent); }}
  .citation-head {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }}
  .citation-body {{
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid var(--line);
    display: none;
  }}
  .citation-card.open .citation-body {{ display: block; }}
  .diff-box {{
    margin: 10px 0;
    border: 1px solid var(--line);
    border-radius: 6px;
    overflow: hidden;
    background: #080a0f;
    font-family: var(--mono);
    font-size: 12px;
  }}
  .diff-line {{
    display: grid;
    grid-template-columns: 38px 1fr;
    gap: 10px;
    padding: 3px 10px;
  }}
  .diff-line .ln {{ color: var(--muted); text-align: right; user-select: none; }}
  .diff-line.del {{ background: var(--rose-dim); color: #fecdd3; }}
  .diff-line.add {{ background: var(--accent-dim); color: #ccfbf1; }}
  .foot {{
    margin-top: 22px;
    padding-top: 12px;
    border-top: 1px solid var(--line);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 8px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
  }}
</style>
</head>
<body>
<div class="shell">
  <header class="topbar">
    <div>
      <div class="kicker">Nirry Labs · Playable Science Replay</div>
      <h1 id="replay-title">{safe_title}</h1>
      <div class="subtitle" id="replay-subtitle"></div>
    </div>
    <div class="badge"><span class="badge-dot"></span><span>Zero-CDN · Self-Contained Synthetic Replay</span></div>
  </header>

  <section class="grid-top">
    <div class="panel">
      <div class="panel-head">
        <span class="panel-title">Timeline Scrubber &amp; Live USD Ticker</span>
        <span class="cap-meta" id="step-counter">Step 1 / 1</span>
      </div>
      <div class="ticker-row">
        <div class="usd-ticker" id="usd-ticker">$0.00</div>
        <div class="cap-meta" id="cap-meta">cap $0.40</div>
      </div>
      <div class="controls">
        <button id="btn-prev" type="button" aria-label="Previous step">Prev</button>
        <button id="btn-play" type="button" class="active">Play</button>
        <button id="btn-next" type="button" aria-label="Next step">Next</button>
        <button id="btn-reset" type="button">Reset</button>
      </div>
      <input id="scrubber" type="range" min="0" max="0" value="0" aria-label="Replay timeline scrubber">
      <div class="timeline-meta">
        <span id="time-elapsed">t = 0s</span>
        <span id="cache-badge">cache: cold</span>
      </div>
      <div class="event-card">
        <div class="event-top">
          <span class="event-actor" id="event-actor"></span>
          <span id="event-phase"></span>
        </div>
        <p class="event-summary" id="event-summary"></p>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <span class="panel-title">Five-Arm Comparison</span>
        <span class="cap-meta">matched budget</span>
      </div>
      <div class="arm-list" id="arm-list"></div>
    </div>
  </section>

  <section class="grid-mid">
    <div class="panel">
      <div class="panel-head">
        <span class="panel-title">Prompt Cache Reuse · Builders 1 to 4</span>
        <span class="cap-meta">cw1h vs cache read</span>
      </div>
      <div class="cache-bars" id="cache-bars"></div>
      <div class="legend">
        <span class="legend-item"><span class="swatch seg-cw1h"></span>cw1h write</span>
        <span class="legend-item"><span class="swatch seg-read"></span>cache read</span>
        <span class="legend-item"><span class="swatch seg-uncached"></span>uncached input</span>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <span class="panel-title">Handoff Mode Inspector</span>
        <div class="controls" style="margin:0;">
          <button id="toggle-c" type="button">Arm C (Prose)</button>
          <button id="toggle-d" type="button" class="active">Arm D (Symbolic)</button>
        </div>
      </div>
      <div id="handoff-title" style="font-size:13px;font-weight:600;"></div>
      <div class="stat-strip">
        <div class="stat-box"><div class="stat-label">Tokens</div><div class="stat-val" id="ho-tokens">0</div></div>
        <div class="stat-box"><div class="stat-label">Bytes</div><div class="stat-val" id="ho-bytes">0</div></div>
        <div class="stat-box"><div class="stat-label">Cache Reuse</div><div class="stat-val" id="ho-cache">0%</div></div>
      </div>
      <pre class="payload" id="ho-excerpt"></pre>
    </div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <span class="panel-title">Cross-Family Executing Verifier</span>
      <span class="cap-meta">click card to inspect diff</span>
    </div>
    <button id="citation-card" class="citation-card" type="button" aria-expanded="false">
      <div class="citation-head">
        <strong id="cit-badge" style="font-family:var(--mono);font-size:12px;"></strong>
        <span class="pill rose" id="cit-severity"></span>
      </div>
      <div id="cit-summary" style="font-size:13px;color:var(--fg);"></div>
      <div id="cit-loc" style="font-family:var(--mono);font-size:11px;color:var(--muted);margin-top:4px;"></div>
      <div class="citation-body" id="cit-body">
        <div id="cit-rationale" style="font-size:13px;color:var(--muted);"></div>
        <div class="diff-box" id="cit-diff"></div>
        <div id="cit-resolution" style="font-family:var(--mono);font-size:12px;color:var(--accent);"></div>
      </div>
    </button>
  </section>

  <footer class="foot">
    <span>Nirry Labs · labs@nirry.net</span>
    <span>Synthetic illustration only · keyboard: left/right to step, space to play</span>
  </footer>
</div>

<script id="replay-data" type="application/json">{json_blob}</script>
<script>
(function () {{
  "use strict";
  const data = JSON.parse(document.getElementById("replay-data").textContent);
  const events = data.events || [];
  let idx = 0;
  let timer = null;
  let handoffMode = "arm_d";

  const elTitle = document.getElementById("replay-title");
  const elSub = document.getElementById("replay-subtitle");
  const elTicker = document.getElementById("usd-ticker");
  const elCap = document.getElementById("cap-meta");
  const elStep = document.getElementById("step-counter");
  const elScrub = document.getElementById("scrubber");
  const elTime = document.getElementById("time-elapsed");
  const elCacheBadge = document.getElementById("cache-badge");
  const elActor = document.getElementById("event-actor");
  const elPhase = document.getElementById("event-phase");
  const elSummary = document.getElementById("event-summary");
  const elArms = document.getElementById("arm-list");
  const elBars = document.getElementById("cache-bars");
  const btnPrev = document.getElementById("btn-prev");
  const btnPlay = document.getElementById("btn-play");
  const btnNext = document.getElementById("btn-next");
  const btnReset = document.getElementById("btn-reset");
  const btnC = document.getElementById("toggle-c");
  const btnD = document.getElementById("toggle-d");
  const citCard = document.getElementById("citation-card");

  function isFiniteNum(v) {{
    return typeof v === "number" && Number.isFinite(v);
  }}

  function fmtUsd(v, missingLabel) {{
    return isFiniteNum(v) ? ("$" + v.toFixed(2)) : (missingLabel || "cost unknown");
  }}

  function fmtInt(v, missingLabel) {{
    return isFiniteNum(v) ? v.toLocaleString() : (missingLabel || "unavailable");
  }}

  elTitle.textContent = data.title || "Swarm Replay";
  elSub.textContent = data.subtitle || "";
  elCap.textContent = isFiniteNum(data.budget_cap_usd)
    ? ("budget cap $" + data.budget_cap_usd.toFixed(2))
    : "budget cap: uncapped";
  elScrub.max = String(Math.max(0, events.length - 1));

  const ALLOWED_ACCENTS = new Set(["teal", "amber", "rose"]);
  const ALLOWED_DIFF_KINDS = new Set(["ctx", "add", "del"]);

  function renderCacheBars() {{
    elBars.textContent = "";
    const builders = Array.isArray(data.cache_builders) ? data.cache_builders : [];
    if (builders.length === 0) {{
      const empty = document.createElement("div");
      empty.style.color = "#8b9bb4";
      empty.style.fontSize = "12px";
      empty.textContent = "No prompt-cache breakdown recorded for this run.";
      elBars.appendChild(empty);
      return;
    }}
    builders.forEach(function (b) {{
      const wrap = document.createElement("div");
      const label = document.createElement("div");
      label.className = "cache-label-row";
      const nameSpan = document.createElement("span");
      nameSpan.textContent = String(b.builder || "Worker");
      const metaSpan = document.createElement("span");
      metaSpan.style.color = "#8b9bb4";
      const hasAll = isFiniteNum(b.cw1h) && isFiniteNum(b.cache_read) && isFiniteNum(b.uncached);
      label.appendChild(nameSpan);
      label.appendChild(metaSpan);
      const track = document.createElement("div");
      track.className = "bar-track";
      if (!hasAll) {{
        metaSpan.textContent = "stats unavailable";
      }} else {{
        const total = b.cw1h + b.cache_read + b.uncached;
        if (total <= 0) {{
          metaSpan.textContent = "0 tok";
        }} else {{
          const hitPct = Math.round((b.cache_read / total) * 100);
          metaSpan.textContent = hitPct + "% hit · " + total.toLocaleString() + " tok";
          [
            ["seg-cw1h", b.cw1h],
            ["seg-read", b.cache_read],
            ["seg-uncached", b.uncached]
          ].forEach(function (pair) {{
            if (pair[1] <= 0) return;
            const seg = document.createElement("div");
            seg.className = pair[0];
            seg.style.width = ((pair[1] / total) * 100).toFixed(2) + "%";
            track.appendChild(seg);
          }});
        }}
      }}
      wrap.appendChild(label);
      wrap.appendChild(track);
      elBars.appendChild(wrap);
    }});
  }}

  function renderArms(activeArm) {{
    elArms.textContent = "";
    (data.arms || []).forEach(function (arm) {{
      const row = document.createElement("div");
      row.className = "arm-row" + (activeArm !== null && arm.id === activeArm ? " current" : "");
      const idSpan = document.createElement("span");
      idSpan.className = "arm-id";
      idSpan.textContent = String(arm.label || arm.id || "Arm");
      const nameSpan = document.createElement("span");
      nameSpan.style.color = "#cbd5e1";
      nameSpan.textContent = String(arm.name || "");
      const usdSpan = document.createElement("span");
      usdSpan.className = "arm-usd";
      usdSpan.textContent = fmtUsd(arm.total_usd, "cost unknown");
      const pillSpan = document.createElement("span");
      const accent = ALLOWED_ACCENTS.has(arm.accent) ? arm.accent : "teal";
      pillSpan.className = "pill " + accent;
      pillSpan.textContent = String(arm.status || "unknown");
      row.appendChild(idSpan);
      row.appendChild(nameSpan);
      row.appendChild(usdSpan);
      row.appendChild(pillSpan);
      elArms.appendChild(row);
    }});
  }}

  function renderHandoff() {{
    const cmp = data.handoff_comparison;
    const hasC = !!(cmp && cmp.arm_c);
    const hasD = !!(cmp && cmp.arm_d);
    btnC.disabled = !hasC;
    btnD.disabled = !hasD;
    if (!hasC && !hasD) {{
      document.getElementById("handoff-title").textContent = "No paired handoff comparison recorded for this run.";
      document.getElementById("ho-tokens").textContent = "unavailable";
      document.getElementById("ho-bytes").textContent = "unavailable";
      document.getElementById("ho-cache").textContent = "unavailable";
      document.getElementById("ho-excerpt").textContent = "";
      btnC.classList.remove("active");
      btnD.classList.remove("active");
      return;
    }}
    if (handoffMode === "arm_d" && !hasD) handoffMode = "arm_c";
    if (handoffMode === "arm_c" && !hasC) handoffMode = "arm_d";
    const item = cmp[handoffMode];
    document.getElementById("handoff-title").textContent = item.title || "";
    document.getElementById("ho-tokens").textContent = fmtInt(item.tokens, "unavailable");
    document.getElementById("ho-bytes").textContent = fmtInt(item.bytes, "unavailable");
    document.getElementById("ho-cache").textContent = isFiniteNum(item.cache_reuse_pct)
      ? (item.cache_reuse_pct + "%")
      : "unavailable";
    document.getElementById("ho-excerpt").textContent = item.excerpt || "";
    btnC.classList.toggle("active", handoffMode === "arm_c");
    btnD.classList.toggle("active", handoffMode === "arm_d");
  }}

  function renderCitation() {{
    const cit = data.verifier_citation;
    const diffEl = document.getElementById("cit-diff");
    diffEl.textContent = "";
    if (!cit) {{
      document.getElementById("cit-badge").textContent = "Verifier Citation";
      document.getElementById("cit-severity").textContent = "none";
      document.getElementById("cit-summary").textContent = "No verifier citation recorded for this run.";
      document.getElementById("cit-loc").textContent = "";
      document.getElementById("cit-rationale").textContent = "";
      document.getElementById("cit-resolution").textContent = "";
      citCard.disabled = true;
      return;
    }}
    citCard.disabled = false;
    document.getElementById("cit-badge").textContent = cit.badge || "Verifier Citation";
    document.getElementById("cit-severity").textContent = cit.severity || "";
    document.getElementById("cit-summary").textContent = cit.summary || "";
    document.getElementById("cit-loc").textContent = [cit.module_label, cit.line_range, cit.verifier_family].filter(Boolean).join(" · ");
    document.getElementById("cit-rationale").textContent = cit.rationale || "";
    document.getElementById("cit-resolution").textContent = cit.resolution ? ("Resolution: " + cit.resolution) : "";
    (cit.diff_lines || []).forEach(function (dl) {{
      const row = document.createElement("div");
      const kind = ALLOWED_DIFF_KINDS.has(dl.kind) ? dl.kind : "ctx";
      row.className = "diff-line " + kind;
      const ln = document.createElement("span");
      ln.className = "ln";
      ln.textContent = String(dl.num);
      const tx = document.createElement("span");
      tx.textContent = dl.text;
      row.appendChild(ln);
      row.appendChild(tx);
      diffEl.appendChild(row);
    }});
  }}

  function renderStep(nextIdx) {{
    if (events.length === 0) {{
      idx = 0;
      elScrub.value = "0";
      elScrub.disabled = true;
      btnPrev.disabled = true;
      btnNext.disabled = true;
      btnPlay.disabled = true;
      btnReset.disabled = true;
      elStep.textContent = "Step 0 / 0";
      elTicker.textContent = "cost unknown";
      elTime.textContent = "t = —";
      elCacheBadge.textContent = "stats unavailable";
      elActor.textContent = "No timeline events";
      elPhase.textContent = "empty";
      elSummary.textContent = "No recorded timeline events for this run.";
      renderArms(null);
      return;
    }}
    elScrub.disabled = false;
    btnPrev.disabled = false;
    btnNext.disabled = false;
    btnPlay.disabled = false;
    btnReset.disabled = false;
    idx = Math.max(0, Math.min(events.length - 1, nextIdx));
    const ev = events[idx];
    elScrub.value = String(idx);
    elStep.textContent = "Step " + (idx + 1) + " / " + events.length;
    elTicker.textContent = fmtUsd(ev.usd_cumulative, "cost unknown");
    elTime.textContent = isFiniteNum(ev.t_sec) ? ("t = " + ev.t_sec + "s") : "t = unavailable";
    const cacheLabel = ev.cache_event ? String(ev.cache_event) : "unavailable";
    const tokLabel = (isFiniteNum(ev.tokens_in) && isFiniteNum(ev.tokens_out))
      ? ("in " + ev.tokens_in.toLocaleString() + " / out " + ev.tokens_out.toLocaleString())
      : "tokens unavailable";
    elCacheBadge.textContent = "cache: " + cacheLabel + " · " + tokLabel;
    elActor.textContent = String(ev.actor || "Worker") + " (Arm " + String(ev.arm || "?") + ")";
    elPhase.textContent = String(ev.phase || "");
    elSummary.textContent = String(ev.summary || "");
    renderArms(ev.arm);
    if (ev.has_citation && data.verifier_citation && !citCard.classList.contains("open")) {{
      citCard.classList.add("open");
      citCard.setAttribute("aria-expanded", "true");
    }}
  }}

  function stopPlay() {{
    if (timer !== null) {{
      clearInterval(timer);
      timer = null;
    }}
    btnPlay.textContent = "Play";
  }}

  function togglePlay() {{
    if (events.length === 0) return;
    if (timer !== null) {{
      stopPlay();
      return;
    }}
    if (idx >= events.length - 1) idx = 0;
    btnPlay.textContent = "Pause";
    timer = setInterval(function () {{
      if (idx >= events.length - 1) {{
        stopPlay();
        return;
      }}
      renderStep(idx + 1);
    }}, 1250);
  }}

  btnPrev.addEventListener("click", function () {{ stopPlay(); renderStep(idx - 1); }});
  btnNext.addEventListener("click", function () {{ stopPlay(); renderStep(idx + 1); }});
  btnReset.addEventListener("click", function () {{ stopPlay(); renderStep(0); }});
  btnPlay.addEventListener("click", togglePlay);
  elScrub.addEventListener("input", function () {{ stopPlay(); renderStep(Number(elScrub.value)); }});
  btnC.addEventListener("click", function () {{ handoffMode = "arm_c"; renderHandoff(); }});
  btnD.addEventListener("click", function () {{ handoffMode = "arm_d"; renderHandoff(); }});
  citCard.addEventListener("click", function () {{
    const open = citCard.classList.toggle("open");
    citCard.setAttribute("aria-expanded", open ? "true" : "false");
  }});
  document.addEventListener("keydown", function (e) {{
    if (e.key === "ArrowRight") {{ stopPlay(); renderStep(idx + 1); }}
    else if (e.key === "ArrowLeft") {{ stopPlay(); renderStep(idx - 1); }}
    else if (e.key === " ") {{
      if (document.activeElement && document.activeElement.tagName === "BUTTON") return;
      e.preventDefault();
      togglePlay();
    }}
  }});

  renderCacheBars();
  renderHandoff();
  renderCitation();
  renderStep(0);
}})();
</script>
</body>
</html>
"""


def write_swarm_replay_html(output_path: Path, run_data: Optional[Mapping[str, Any]] = None) -> Path:
    """Write the self-contained HTML Swarm Replay Widget to output_path."""
    html = render_swarm_replay_html(run_data)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    return output_path
