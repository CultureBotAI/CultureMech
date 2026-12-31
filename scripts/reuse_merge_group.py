"""Reuse queue QC only for a push of the exact main range that the queue tested.

A direct push of the same commit on the same base also reuses that result. The
event does not say who moved main, but nothing untested is skipped.
"""

import json
import os
import re
import subprocess
from pathlib import Path


def queue_run():
    env = os.environ
    if (
        env.get("GITHUB_EVENT_NAME") != "push"
        or env.get("GITHUB_REF") != "refs/heads/main"
        or env.get("GITHUB_RUN_ATTEMPT") != "1"
    ):
        return None

    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    repo, sha, base = env["GITHUB_REPOSITORY"], env["GITHUB_SHA"], event["before"]
    if (
        event["ref"] != "refs/heads/main"
        or event["forced"] is not False
        or event["after"] != sha
        or any(not re.fullmatch("[0-9a-f]{40}", s) or s == "0" * 40 for s in (sha, base))
    ):
        return None
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD", "HEAD^1"], text=True)
    if checkout.splitlines() != [sha, base]:
        return None

    endpoint = f"repos/{repo}/actions/workflows/tests.yaml/runs?event=merge_group&status=success&head_sha={sha}"
    response = subprocess.check_output(["gh", "api", endpoint], text=True, timeout=15)
    # Run listings omit merge_group.base_sha. Require the full queue ref suffix
    # as well as the checked-out first parent. Unknown ref formats build normally.
    for run in json.loads(response)["workflow_runs"]:
        if (
            run["path"] == ".github/workflows/tests.yaml"
            and run["event"] == "merge_group"
            and run["repository"]["full_name"] == run["head_repository"]["full_name"] == repo
            and run["head_sha"] == sha
            and type(run["run_attempt"]) is int
            and run["run_attempt"] == 1
            and run["status"] == "completed"
            and run["conclusion"] == "success"
            and re.fullmatch(rf"gh-readonly-queue/main/pr-[1-9][0-9]*-{base}", run["head_branch"])
            and type(run["id"]) is int
            and run["id"] > 0
        ):
            return run["id"], repo, sha, base
    return None


def main():
    try:
        match = queue_run()
        if match:
            run_id, repo, sha, base = match
            url = f"https://github.com/{repo}/actions/runs/{run_id}"
            with (
                open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary,
                open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output,
            ):
                message = f"Reused [merge group run {run_id}]({url}) for `{sha}` on base `{base}`."
                print(message, file=summary, flush=True)
                print("reused=true", file=output)
    except (KeyError, OSError, ValueError, TypeError, subprocess.SubprocessError):
        print("Could not confirm a successful merge group run. Running full QC.")


if __name__ == "__main__":
    main()
