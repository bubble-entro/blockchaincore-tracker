#!/usr/bin/env python3
"""Unit tests for generate-report.py covering happy path, edge cases, and null/empty inputs."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "generate-report.py"
SPEC = importlib.util.spec_from_file_location("generate_report", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
generate_report = importlib.util.module_from_spec(SPEC)
sys.modules["generate_report"] = generate_report
SPEC.loader.exec_module(generate_report)


class GenerateReportTests(unittest.TestCase):
    """Test suite for project tracker validation and formatting functions."""

    def setUp(self) -> None:
        self.project_root = SCRIPT_PATH.parent.parent
        self.tracker_file = self.project_root / generate_report.TRACKER_RELATIVE_PATH

    def test_load_and_validate_live_tracker_payload(self) -> None:
        payload = generate_report.load_tracker_payload(self.tracker_file)
        validation_errors = generate_report.validate_tracker_payload(
            project_root=self.project_root,
            payload=payload,
            check_sibling_paths=True,
        )
        self.assertEqual(validation_errors, [])

    def test_validate_tracker_payload_none_input(self) -> None:
        validation_errors = generate_report.validate_tracker_payload(
            project_root=self.project_root,
            payload=None,
            check_sibling_paths=False,
        )
        self.assertEqual(validation_errors, ["Tracker payload cannot be None."])

    def test_validate_progress_bounds_boundary_values(self) -> None:
        self.assertEqual(generate_report.validate_progress_bounds("TRK-01", 0), [])
        self.assertEqual(generate_report.validate_progress_bounds("TRK-01", 100), [])
        self.assertEqual(
            len(generate_report.validate_progress_bounds("TRK-01", -1)),
            1,
        )
        self.assertEqual(
            len(generate_report.validate_progress_bounds("TRK-01", 101)),
            1,
        )

    def test_validate_tracks_empty_or_none(self) -> None:
        self.assertEqual(
            generate_report.validate_tracks(self.project_root, None),
            ["Tracker payload must contain at least one track."],
        )
        self.assertEqual(
            generate_report.validate_tracks(self.project_root, []),
            ["Tracker payload must contain at least one track."],
        )

    def test_validate_tasks_empty_or_invalid_references(self) -> None:
        self.assertEqual(
            generate_report.validate_tasks(None, {"TRK-01"}, {"besu-26.10"}),
            ["Tracker payload must contain at least one task."],
        )
        invalid_task: generate_report.TaskEntry = {
            "id": "CB-99",
            "track_id": "UNKNOWN-TRACK",
            "title": "Invalid task",
            "pdf_status": "Unknown",
            "status": "InvalidStatus",
            "milestone": "M1",
            "repositories": ["unknown-repo"],
            "labels": [],
            "summary": "Summary",
        }
        errors = generate_report.validate_tasks([invalid_task], {"TRK-01"}, {"besu-26.10"})
        self.assertEqual(len(errors), 3)

    def test_format_status_counts_null_and_populated(self) -> None:
        self.assertEqual(
            generate_report.format_status_counts(None),
            "Completed: 0 | In progress: 0 | Not started: 0 (Total: 0)",
        )
        payload = generate_report.load_tracker_payload(self.tracker_file)
        summary_text = generate_report.format_status_counts(payload["tasks"])
        self.assertIn("Total: 16", summary_text)


if __name__ == "__main__":
    unittest.main()
