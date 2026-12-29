"""Unit tests for NBS-v1 JSON Schema Draft 2020-12 files."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"


class SchemaTests(unittest.TestCase):
    def _load(self, name: str) -> dict:
        path = SCHEMAS_DIR / name
        self.assertTrue(path.is_file(), f"Missing schema file: {path}")
        return json.loads(path.read_text(encoding="utf-8"))

    def test_leaderboard_schema_valid_draft_2020_12(self) -> None:
        schema = self._load("leaderboard.schema.json")
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["type"], "object")
        self.assertFalse(schema["additionalProperties"])
        for req in ("schema_version", "standard", "suite_id", "split", "metrics", "run_provenance", "disclosure"):
            self.assertIn(req, schema["required"])
        suites = schema["properties"]["suite_id"]["enum"]
        self.assertEqual(set(suites), {"nirry-collab", "fourfold-bench", "longhorizon-world"})
        self.assertTrue(schema["properties"]["disclosure"]["properties"]["negative_results_included"]["const"])

    def test_fourfold_belief_probe_schema_valid_draft_2020_12(self) -> None:
        schema = self._load("fourfold_belief_probe.schema.json")
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["type"], "object")
        self.assertFalse(schema["additionalProperties"])
        for req in ("probe_id", "match_id", "round_index", "turn_index", "seat_id", "action_committed_hash", "beliefs", "intended_action", "confidence_overall"):
            self.assertIn(req, schema["required"])
        self.assertEqual(
            schema["properties"]["schema_version"]["const"],
            "fourfold.belief_probe.v2",
        )


if __name__ == "__main__":
    unittest.main()
