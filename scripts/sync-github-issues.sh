#!/usr/bin/env bash
set -euo pipefail

# Synchronize labels, milestones, and tasks from data/project-tracker.json to a GitHub repository.
# Usage:
#   bash ./scripts/sync-github-issues.sh --dry-run
#   GH_REPO="owner/repo" bash ./scripts/sync-github-issues.sh --apply

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
TRACKER_JSON="${PROJECT_ROOT}/data/project-tracker.json"
MODE="${1:---dry-run}"
TARGET_REPO="${GH_REPO:-bubble-entro/blockchaincore-tracker}"

if [[ "${MODE}" != "--dry-run" && "${MODE}" != "--apply" ]]; then
  echo "Usage: $0 [--dry-run | --apply]" >&2
  exit 1
fi

LABELS_YAML="${PROJECT_ROOT}/.github/labels.yml"

python3 - "${TRACKER_JSON}" "${LABELS_YAML}" "${MODE}" "${TARGET_REPO}" <<'PY'
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

tracker_path = Path(sys.argv[1])
labels_path = Path(sys.argv[2])
mode = sys.argv[3]
target_repo = sys.argv[4]

payload = json.loads(tracker_path.read_text(encoding="utf-8"))


def parse_labels_yaml(yaml_file: Path) -> list[dict[str, str]]:
    text = yaml_file.read_text(encoding="utf-8")
    pattern = re.compile(
        r'-\s+name:\s+"([^"]+)"\s+color:\s+"([^"]+)"\s+description:\s+"([^"]+)"',
        re.MULTILINE,
    )
    return [
        {"name": m.group(1), "color": m.group(2), "description": m.group(3)}
        for m in pattern.finditer(text)
    ]


def resolve_github_token() -> str | None:
    env_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if env_token:
        return env_token.strip()
    try:
        proc = subprocess.run(
            ["git", "credential-osxkeychain", "get"],
            input="protocol=https\nhost=github.com\n\n",
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return None


def github_api_request(
    token: str,
    method: str,
    endpoint: str,
    body: dict[str, Any] | None = None,
) -> Any:
    url = f"https://api.github.com/repos/{target_repo}/{endpoint.lstrip('/')}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "blockchaincore-tracker-sync",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read().decode("utf-8")
        return json.loads(raw) if raw else None


if mode == "--dry-run":
    print(f"# Target GitHub Repo: {target_repo} (mode: --dry-run)")
    for milestone in payload["milestones"]:
        cmd = [
            "gh", "api", f"repos/{target_repo}/milestones",
            "-X", "POST",
            "-f", f"title={milestone['title']}",
            "-f", f"state={milestone['state']}",
            "-f", f"due_on={milestone['due_on']}T23:59:59Z",
        ]
        print(" ".join(shlex.quote(part) for part in cmd))
    milestone_titles = {m["id"]: m["title"] for m in payload["milestones"]}
    for task in payload["tasks"]:
        issue_title = f"[{task['id']}] {task['title']}"
        cmd = [
            "gh", "issue", "create",
            "--repo", target_repo,
            "--title", issue_title,
            "--milestone", milestone_titles[task["milestone"]],
        ]
        for label in task["labels"]:
            cmd.extend(["--label", label])
        print(" ".join(shlex.quote(part) for part in cmd))
    sys.exit(0)

token = resolve_github_token()
if not token:
    print("Error: No GitHub token found via GITHUB_TOKEN or git credential helper.", file=sys.stderr)
    sys.exit(1)

print(f"Syncing labels, milestones, and issues to https://github.com/{target_repo} ...")

# 1. Sync Labels
existing_labels = {
    item["name"]: item
    for item in github_api_request(token, "GET", "labels?per_page=100")
}
for label_spec in parse_labels_yaml(labels_path):
    if label_spec["name"] in existing_labels:
        encoded_name = urllib.parse.quote(label_spec["name"], safe="")
        github_api_request(token, "PATCH", f"labels/{encoded_name}", label_spec)
    else:
        github_api_request(token, "POST", "labels", label_spec)
print("Labels synced.")

# 2. Sync Milestones
existing_milestones = {
    item["title"]: item["number"]
    for item in github_api_request(token, "GET", "milestones?state=all&per_page=100")
}
milestone_numbers: dict[str, int] = {}
for milestone in payload["milestones"]:
    title = milestone["title"]
    if title in existing_milestones:
        milestone_numbers[milestone["id"]] = existing_milestones[title]
    else:
        created = github_api_request(
            token,
            "POST",
            "milestones",
            {
                "title": title,
                "state": milestone["state"],
                "due_on": f"{milestone['due_on']}T23:59:59Z",
            },
        )
        milestone_numbers[milestone["id"]] = created["number"]
print(f"Milestones synced: {len(milestone_numbers)}")

# 3. Sync Issues (idempotent by [ID] prefix)
existing_issues = {
    item["title"]: item
    for item in github_api_request(token, "GET", "issues?state=all&per_page=100")
    if "pull_request" not in item
}
for task in payload["tasks"]:
    issue_title = f"[{task['id']}] {task['title']}"
    issue_body = (
        f"**Track:** `{task['track_id']}`\n"
        f"**PDF Baseline Status:** `{task['pdf_status']}`\n"
        f"**Current Status:** `{task['status']}`\n"
        f"**Target Repositories:** {', '.join(f'`{r}`' for r in task['repositories'])}\n\n"
        f"### Summary\n{task['summary']}\n"
    )
    desired_state = "closed" if task["status"] == "Completed" else "open"
    if issue_title in existing_issues:
        issue_num = existing_issues[issue_title]["number"]
        github_api_request(
            token,
            "PATCH",
            f"issues/{issue_num}",
            {
                "body": issue_body,
                "milestone": milestone_numbers[task["milestone"]],
                "labels": task["labels"],
                "state": desired_state,
            },
        )
        print(f"Updated issue #{issue_num}: {issue_title} ({desired_state})")
    else:
        created_issue = github_api_request(
            token,
            "POST",
            "issues",
            {
                "title": issue_title,
                "body": issue_body,
                "milestone": milestone_numbers[task["milestone"]],
                "labels": task["labels"],
            },
        )
        issue_num = created_issue["number"]
        if desired_state == "closed":
            github_api_request(
                token,
                "PATCH",
                f"issues/{issue_num}",
                {"state": "closed", "state_reason": "completed"},
            )
        print(f"Created issue #{issue_num}: {issue_title} ({desired_state})")
PY
