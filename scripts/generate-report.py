#!/usr/bin/env python3
"""Validate project-tracker.json and print a summary report of tracks, repos, and tasks."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import TypedDict

LOGGER = logging.getLogger("blockchain_tracker")

TRACKER_RELATIVE_PATH = Path("data/project-tracker.json")
REQUIRED_DOC_PATHS = (
    Path("README.md"),
    Path("ARCHITECTURE.md"),
    Path("ROADMAP.md"),
    Path("BACKLOG.md"),
    Path("repos/component-map.md"),
    Path(".github/labels.yml"),
    Path(".github/PULL_REQUEST_TEMPLATE.md"),
)
VALID_TASK_STATUSES = frozenset({"Completed", "In progress", "Not started"})
EXPECTED_CHAIN_ID = 235
MIN_PROGRESS_PERCENT = 0
MAX_PROGRESS_PERCENT = 100
EXIT_SUCCESS = 0
EXIT_FAILURE = 1


class RepositoryEntry(TypedDict):
    id: str
    name: str
    relative_path: str
    role: str
    git_remote: str | None
    branch: str
    track_id: str


class TrackEntry(TypedDict):
    id: str
    name: str
    pdf_description: str
    extended_scope: str
    pdf_progress: int
    current_progress: int
    doc_path: str


class MilestoneEntry(TypedDict):
    id: str
    title: str
    state: str
    due_on: str


class TaskEntry(TypedDict):
    id: str
    track_id: str
    title: str
    pdf_status: str
    status: str
    milestone: str
    repositories: list[str]
    labels: list[str]
    summary: str


class ProjectTrackerPayload(TypedDict):
    project_name: str
    tracker_repository: str
    chain_id: int
    consensus: str
    baseline_source: str
    last_updated: str
    repositories: list[RepositoryEntry]
    tracks: list[TrackEntry]
    milestones: list[MilestoneEntry]
    tasks: list[TaskEntry]


def load_tracker_payload(tracker_file: Path) -> ProjectTrackerPayload:
    """Read and parse the JSON tracker file from disk."""
    if not tracker_file.is_file():
        raise FileNotFoundError(f"Tracker file not found: {tracker_file}")
    raw_text = tracker_file.read_text(encoding="utf-8")
    parsed_payload: ProjectTrackerPayload = json.loads(raw_text)
    return parsed_payload


def validate_progress_bounds(track_id: str, progress_value: int) -> list[str]:
    """Validate that a track progress integer stays within 0..100."""
    if MIN_PROGRESS_PERCENT <= progress_value <= MAX_PROGRESS_PERCENT:
        return []
    return [f"Track {track_id} has out-of-range progress: {progress_value}"]


def validate_tracks(
    project_root: Path,
    tracks: list[TrackEntry] | None,
) -> list[str]:
    """Validate track entries and ensure each referenced track markdown file exists."""
    if not tracks:
        return ["Tracker payload must contain at least one track."]
    validation_errors: list[str] = []
    for track in tracks:
        track_id = track["id"]
        validation_errors.extend(validate_progress_bounds(track_id, track["pdf_progress"]))
        validation_errors.extend(validate_progress_bounds(track_id, track["current_progress"]))
        track_doc = project_root / track["doc_path"]
        if not track_doc.is_file():
            validation_errors.append(f"Missing track document for {track_id}: {track['doc_path']}")
    return validation_errors


def validate_tasks(
    tasks: list[TaskEntry] | None,
    valid_track_ids: set[str],
    valid_repo_ids: set[str],
) -> list[str]:
    """Validate task statuses, track references, and repository references."""
    if not tasks:
        return ["Tracker payload must contain at least one task."]
    validation_errors: list[str] = []
    for task in tasks:
        task_id = task["id"]
        if task["status"] not in VALID_TASK_STATUSES:
            validation_errors.append(f"Task {task_id} has invalid status: {task['status']}")
        if task["track_id"] not in valid_track_ids:
            validation_errors.append(f"Task {task_id} references unknown track: {task['track_id']}")
        for repo_id in task["repositories"]:
            if repo_id not in valid_repo_ids:
                validation_errors.append(f"Task {task_id} references unknown repo: {repo_id}")
    return validation_errors


def validate_workspace_paths(
    project_root: Path,
    repositories: list[RepositoryEntry],
    check_sibling_paths: bool,
) -> list[str]:
    """Verify required local docs and optionally sibling workspace paths."""
    validation_errors: list[str] = []
    for required_doc in REQUIRED_DOC_PATHS:
        if not (project_root / required_doc).is_file():
            validation_errors.append(f"Missing required file: {required_doc}")
    if not check_sibling_paths:
        return validation_errors
    for repo in repositories:
        resolved_path = (project_root / repo["relative_path"]).resolve()
        if not resolved_path.exists():
            validation_errors.append(
                f"Workspace path for {repo['id']} does not exist: {repo['relative_path']}"
            )
    return validation_errors


def validate_tracker_payload(
    project_root: Path,
    payload: ProjectTrackerPayload | None,
    check_sibling_paths: bool = True,
) -> list[str]:
    """Run all structural and filesystem checks on the tracker payload."""
    if payload is None:
        return ["Tracker payload cannot be None."]
    validation_errors: list[str] = []
    if payload.get("chain_id") != EXPECTED_CHAIN_ID:
        validation_errors.append(
            f"Expected chain_id {EXPECTED_CHAIN_ID}, found {payload.get('chain_id')}"
        )
    tracks = payload.get("tracks", [])
    repositories = payload.get("repositories", [])
    tasks = payload.get("tasks", [])
    validation_errors.extend(validate_tracks(project_root, tracks))
    valid_track_ids = {track["id"] for track in tracks}
    valid_repo_ids = {repo["id"] for repo in repositories}
    validation_errors.extend(validate_tasks(tasks, valid_track_ids, valid_repo_ids))
    validation_errors.extend(
        validate_workspace_paths(project_root, repositories, check_sibling_paths)
    )
    return validation_errors


def format_status_counts(tasks: list[TaskEntry] | None) -> str:
    """Summarize task counts by status."""
    if not tasks:
        return "Completed: 0 | In progress: 0 | Not started: 0 (Total: 0)"
    completed_count = sum(1 for task in tasks if task["status"] == "Completed")
    in_progress_count = sum(1 for task in tasks if task["status"] == "In progress")
    not_started_count = sum(1 for task in tasks if task["status"] == "Not started")
    return (
        f"Completed: {completed_count} | "
        f"In progress: {in_progress_count} | "
        f"Not started: {not_started_count} "
        f"(Total: {len(tasks)})"
    )


def format_tracker_report(payload: ProjectTrackerPayload) -> str:
    """Build a human-readable summary of all tracks, repositories, and tasks."""
    lines: list[str] = [
        f"=== {payload['project_name']} (Chain ID: {payload['chain_id']}) ===",
        f"Consensus : {payload['consensus']}",
        f"Updated   : {payload['last_updated']}",
        f"Task Tally: {format_status_counts(payload['tasks'])}",
        "",
        "--- Tracks ---",
    ]
    for track in payload["tracks"]:
        lines.append(
            f"[{track['id']}] {track['name']}: "
            f"PDF={track['pdf_progress']}% -> Current={track['current_progress']}% "
            f"({track['doc_path']})"
        )
    lines.append("")
    lines.append("--- Tracked Workspace Components ---")
    for repo in payload["repositories"]:
        lines.append(f"- {repo['id']} ({repo['relative_path']}): {repo['role']}")
    return "\n".join(lines)


def parse_cli_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for the report generator."""
    parser = argparse.ArgumentParser(
        description="Validate and summarize the Loaffinity / NXN blockchain project tracker."
    )
    parser.add_argument(
        "--ci-check",
        action="store_true",
        help="Validate internal tracker files without requiring parent sibling directories.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point for CLI validation and report printing."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = parse_cli_arguments(argv)
    project_root = Path(__file__).resolve().parent.parent
    tracker_file = project_root / TRACKER_RELATIVE_PATH
    try:
        payload = load_tracker_payload(tracker_file)
    except (OSError, json.JSONDecodeError) as exc:
        LOGGER.error("Failed to load tracker payload: %s", exc)
        return EXIT_FAILURE

    validation_errors = validate_tracker_payload(
        project_root=project_root,
        payload=payload,
        check_sibling_paths=not args.ci_check,
    )
    if validation_errors:
        for error_message in validation_errors:
            LOGGER.error("Validation error: %s", error_message)
        return EXIT_FAILURE

    print(format_tracker_report(payload))
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
