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

if [[ "${MODE}" == "--apply" ]]; then
  if ! command -v gh >/dev/null 2>&1; then
    echo "Error: GitHub CLI (gh) is required for --apply mode." >&2
    exit 1
  fi
fi

python3 - "${TRACKER_JSON}" "${MODE}" "${TARGET_REPO}" <<'PY'
import json
import shlex
import subprocess
import sys
from pathlib import Path

tracker_path = Path(sys.argv[1])
mode = sys.argv[2]
target_repo = sys.argv[3]

payload = json.loads(tracker_path.read_text(encoding="utf-8"))

def run_or_print(cmd: list[str]) -> None:
    quoted = " ".join(shlex.quote(part) for part in cmd)
    if mode == "--dry-run":
        print(quoted)
    else:
        subprocess.run(cmd, check=True)

print(f"# Target GitHub Repo: {target_repo} (mode: {mode})")
for milestone in payload["milestones"]:
    run_or_print([
        "gh", "api", f"repos/{target_repo}/milestones",
        "-X", "POST",
        "-f", f"title={milestone['title']}",
        "-f", f"state={milestone['state']}",
        "-f", f"due_on={milestone['due_on']}T23:59:59Z",
    ])

milestone_titles = {m["id"]: m["title"] for m in payload["milestones"]}

for task in payload["tasks"]:
    issue_title = f"[{task['id']}] {task['title']}"
    issue_body = (
        f"**Track:** `{task['track_id']}`\n"
        f"**PDF Baseline Status:** `{task['pdf_status']}`\n"
        f"**Current Status:** `{task['status']}`\n"
        f"**Target Repositories:** {', '.join(f'`{r}`' for r in task['repositories'])}\n\n"
        f"### Summary\n{task['summary']}\n"
    )
    cmd = [
        "gh", "issue", "create",
        "--repo", target_repo,
        "--title", issue_title,
        "--body", issue_body,
        "--milestone", milestone_titles[task["milestone"]],
    ]
    for label in task["labels"]:
        cmd.extend(["--label", label])
    run_or_print(cmd)
PY
