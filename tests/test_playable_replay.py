"""Unit tests for playable_replay HTML generator and strict OPSEC compliance."""

from __future__ import annotations

import importlib.util
import re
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
