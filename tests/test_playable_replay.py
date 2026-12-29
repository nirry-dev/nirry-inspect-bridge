"""Unit tests for playable_replay HTML generator and strict OPSEC compliance."""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from nirry_inspect_bridge.playable_replay import (
    build_synthetic_swarm_run,
    render_swarm_replay_html,
    write_swarm_replay_html,
)


def _strip_style_and_non_json_script(html: str) -> str:
    blank = lambda m: "\n" * m.group(0).count("\n")
    html = re.sub(r"<style\b.*?</style>", blank, html, flags=re.S)

    def keep(m: re.Match[str]) -> str:
        return m.group(0) if 'type="application/json"' in m.group(1) else blank(m)

    return re.sub(r"<script\b([^>]*)>.*?</script>", keep, html, flags=re.S)


class PlayableReplayTests(unittest.TestCase):
    def test_html_is_self_contained_with_expected_widgets(self) -> None:
        html = render_swarm_replay_html()
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("#06070a", html)
        self.assertIn("#2fe6d0", html)
        self.assertIn("#f59e0b", html)
        self.assertIn("#fb7185", html)
        self.assertIn("#1e293b", html)
        self.assertIn('id="scrubber"', html)
        self.assertIn('id="usd-ticker"', html)
        self.assertIn('id="cache-bars"', html)
        self.assertIn('id="toggle-c"', html)
        self.assertIn('id="toggle-d"', html)
        self.assertIn('id="citation-card"', html)
        self.assertIn('id="replay-data"', html)
        # Zero external CDN links
        self.assertNotRegex(html, r'https?://[^\s"\'<>]+')

    def test_title_is_html_escaped_and_js_avoids_innerhtml(self) -> None:
        run = build_synthetic_swarm_run()
        xss_title = '<script>alert("xss")</script> & More'
        run["title"] = xss_title
        html = render_swarm_replay_html(run)
        self.assertNotIn("<title>" + xss_title, html)
        self.assertNotIn('id="replay-title">' + xss_title, html)
        self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt; &amp; More", html)
        self.assertNotIn(".innerHTML", html)
        self.assertIn("ALLOWED_ACCENTS", html)

    def test_nullable_stats_and_empty_timeline_do_not_report_false_zeroes(self) -> None:
        empty_run = {
            "schema": "nirry.swarm_replay.v1",
            "title": "Local Dev Run",
            "subtitle": "Ordinary development run without budget cap or citations",
            "synthetic": False,
            "budget_cap_usd": None,
            "arms": [
                {
                    "id": "A",
                    "label": "Run",
                    "name": "Local Dev",
                    "accent": "teal",
                    "status": "partial",
                    "total_usd": None,
                }
            ],
            "handoff_comparison": None,
            "cache_builders": [],
            "verifier_citation": None,
            "events": [],
        }
        rendered = render_swarm_replay_html(empty_run)
        self.assertIn("cost unknown", rendered)
        self.assertIn("budget cap: uncapped", rendered)
        self.assertIn("No recorded timeline events", rendered)
        self.assertNotIn("Math.max(1, b.cw1h + b.cache_read + b.uncached)", rendered)

        nullable_events_run = {
            "schema": "nirry.swarm_replay.v1",
            "title": "Partial Telemetry Run",
            "subtitle": "Run with null token and cost counters",
            "synthetic": False,
            "budget_cap_usd": 0.0,
            "arms": [
                {
                    "id": "A",
                    "label": "Run",
                    "name": "Zero Cost Local",
                    "accent": "teal",
                    "status": "passed",
                    "total_usd": 0.0,
                }
            ],
            "handoff_comparison": {
                "arm_c": {
                    "title": "Prose",
                    "tokens": None,
                    "bytes": None,
                    "cache_reuse_pct": None,
                    "excerpt": "note",
                },
                "arm_d": None,
            },
            "cache_builders": [
                {"builder": "Builder 1", "cw1h": None, "cache_read": None, "uncached": None},
                {"builder": "Builder 2", "cw1h": 0, "cache_read": 0, "uncached": 0},
            ],
            "verifier_citation": None,
            "events": [
                {
                    "step": 0,
                    "t_sec": None,
                    "arm": "A",
                    "actor": "Worker",
                    "phase": "Step",
                    "summary": "Missing telemetry fields",
                    "usd_cumulative": None,
                    "cache_event": None,
                    "tokens_in": None,
                    "tokens_out": None,
                    "has_citation": False,
                }
            ],
        }
        rendered_nullable = render_swarm_replay_html(nullable_events_run)
        node_bin = shutil.which("node")
        if node_bin:
            # Execute the embedded JS against a minimal DOM stub to verify runtime behavior.
            for label, doc, check_js in (
                (
                    "empty",
                    rendered,
                    """
assert.equal(get('cap-meta').textContent, 'budget cap: uncapped');
assert.equal(get('step-counter').textContent, 'Step 0 / 0');
assert.equal(get('usd-ticker').textContent, 'cost unknown');
assert.equal(get('time-elapsed').textContent, 't = —');
assert.equal(get('cache-badge').textContent, 'stats unavailable');
assert.equal(get('event-actor').textContent, 'No timeline events');
assert.equal(get('btn-play').disabled, true);
assert.equal(get('btn-prev').disabled, true);
assert.equal(get('btn-next').disabled, true);
assert.equal(get('btn-reset').disabled, true);
assert.equal(get('scrubber').disabled, true);
assert.ok(get('arm-list').innerText.includes('cost unknown'));
assert.ok(!get('arm-list').innerText.includes('$0.00'));
assert.ok(get('cache-bars').innerText.includes('No prompt-cache breakdown'));
assert.ok(get('handoff-title').textContent.includes('No paired handoff'));
assert.ok(get('cit-summary').textContent.includes('No verifier citation'));
""",
                ),
                (
                    "nullable",
                    rendered_nullable,
                    """
assert.equal(get('cap-meta').textContent, 'budget cap $0.00');
assert.ok(get('arm-list').innerText.includes('$0.00'));
assert.equal(get('usd-ticker').textContent, 'cost unknown');
assert.equal(get('time-elapsed').textContent, 't = unavailable');
assert.ok(get('cache-badge').textContent.includes('tokens unavailable'));
assert.ok(get('cache-bars').innerText.includes('stats unavailable'));
assert.ok(get('cache-bars').innerText.includes('0 tok'));
assert.ok(!get('cache-bars').innerText.includes('1 tok'));
assert.equal(get('ho-tokens').textContent, 'unavailable');
assert.equal(get('ho-bytes').textContent, 'unavailable');
assert.equal(get('ho-cache').textContent, 'unavailable');
""",
                ),
            ):
                data_m = re.search(
                    r'<script id="replay-data" type="application/json">(.*?)</script>',
                    doc,
                    flags=re.S,
                )
                js_m = re.search(
                    r"</script>\s*<script>\s*(.*?)\s*</script>\s*</body>",
                    doc,
                    flags=re.S,
                )
                self.assertIsNotNone(data_m, f"{label}: missing replay-data")
                self.assertIsNotNone(js_m, f"{label}: missing embedded script")
                assert data_m and js_m
                harness = r"""
const assert = require('node:assert/strict');
function makeEl(tag, id) {
  const classes = new Set();
  const children = [];
  const el = {
    tagName: (tag || 'DIV').toUpperCase(),
    id: id || '',
    className: '',
    textContent: '',
    value: '',
    max: '',
    disabled: false,
    style: {},
    attrs: {},
    children,
    classList: {
      add(c) { classes.add(c); },
      remove(c) { classes.delete(c); },
      toggle(c, force) {
        if (force === undefined) {
          if (classes.has(c)) { classes.delete(c); return false; }
          classes.add(c); return true;
        }
        if (force) classes.add(c); else classes.delete(c);
        return !!force;
      },
      contains(c) { return classes.has(c); }
    },
    setAttribute(k, v) { this.attrs[k] = String(v); },
    addEventListener() {},
    appendChild(ch) { children.push(ch); return ch; },
    get innerText() {
      return [this.textContent, ...this.children.map((c) => c.innerText)].filter(Boolean).join(' ');
    }
  };
  return el;
}
const els = new Map();
function get(id) {
  if (!els.has(id)) els.set(id, makeEl('div', id));
  return els.get(id);
}
const rawData = """ + repr(data_m.group(1)) + r""";
get('replay-data').textContent = rawData;
global.document = {
  getElementById: get,
  createElement: (tag) => makeEl(tag, ''),
  addEventListener() {},
  activeElement: null,
};
global.setInterval = () => 1;
global.clearInterval = () => {};
""" + js_m.group(1) + "\n" + check_js
                with tempfile.NamedTemporaryFile(
                    "w", suffix=".js", encoding="utf-8", delete=False
                ) as tf:
                    tf.write(harness)
                    tf_path = tf.name
                try:
                    proc = subprocess.run(
                        [node_bin, tf_path],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        check=False,
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        msg=f"{label} JS runtime check failed:\nstdout={proc.stdout}\nstderr={proc.stderr}",
                    )
                finally:
                    Path(tf_path).unlink(missing_ok=True)

    def test_opsec_and_publish_check_clean(self) -> None:
        html = render_swarm_replay_html(build_synthetic_swarm_run())
        visible = _strip_style_and_non_json_script(html)
        home_pat = (
            "(/" + "Users/|/" + "home/|[A-Za-z]:\\\\\\\\" + "Users\\\\\\\\|~"
            + "/|[A-Za-z]:\\\\" + "Users\\\\)"
        )
        forbidden = [
            ("internal route", r"(?<![\w.])/(v1|api|mcp)(/[\w./-]*)?(?![\w])"),
            ("home-folder path", home_pat),
            ("IPv4 address", r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
            ("source filename", r"\b[\w-]+\.(py|swift|mjs|cjs|ts|sh|ps1|plist|toml|conf|ini)\b"),
            ("key-like string", r"\b(sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{12,}|xox[bp]-[A-Za-z0-9-]{8,})"),
            ("env-var-like token", r"\b[A-Z][A-Z0-9]+_[A-Z0-9_]{2,}\b"),
        ]
        for label, pat in forbidden:
            self.assertIsNone(re.search(pat, visible), f"OPSEC check failed on {label}")

        # Run actual publish-check.py if present on this workstation
        checker_path = Path(r"C:\Claude\nirry-site\tools\publish-check.py")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "replay.html"
            write_swarm_replay_html(out)
            if checker_path.is_file():
                spec = importlib.util.spec_from_file_location("publish_check", checker_path)
                assert spec and spec.loader
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                rc = mod.main([str(out)])
                self.assertEqual(rc, 0, "nirry-site/tools/publish-check.py reported issues")


if __name__ == "__main__":
    unittest.main()
