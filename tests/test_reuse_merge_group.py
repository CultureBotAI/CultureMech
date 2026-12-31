"""Offline push/queue decisions and the matching workflow contract."""

import json
import runpy
import subprocess
from pathlib import Path

import pytest
import yaml

HELPER = Path(__file__).resolve().parents[1] / "scripts/reuse_merge_group.py"
REPO = "CultureBotAI/CultureMech"
HEAD, BASE, OTHER = "1" * 40, "2" * 40, "3" * 40
BRANCH = f"gh-readonly-queue/main/pr-1256-{BASE}"
RUN = {
    "id": 42,
    "run_attempt": 1,
    "event": "merge_group",
    "path": ".github/workflows/tests.yaml",
    "repository": {"full_name": REPO},
    "head_repository": {"full_name": REPO},
    "head_sha": HEAD,
    "head_branch": BRANCH,
    "status": "completed",
    "conclusion": "success",
}


@pytest.fixture
def push(monkeypatch, tmp_path):
    env = {
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_REPOSITORY": REPO,
        "GITHUB_SHA": HEAD,
        "GITHUB_EVENT_PATH": str(tmp_path / "push.json"),
        "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"),
        "GITHUB_OUTPUT": str(tmp_path / "output"),
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    calls = []

    def run(*, runs=(RUN,), response=None, git=(HEAD, BASE), **changes):
        event = {
            "before": BASE,
            "after": HEAD,
            "ref": "refs/heads/main",
            "forced": False,
            **changes,
        }
        (tmp_path / "push.json").write_text(json.dumps(event))

        def offline(command, **kwargs):
            if command[0] == "git":
                assert command == ["git", "rev-parse", "HEAD", "HEAD^1"]
                return "\n".join(git) + "\n"
            calls.append(command)
            assert command[:2] == ["gh", "api"] and 0 < kwargs["timeout"] <= 20
            if isinstance(response, Exception):
                raise response
            return json.dumps({"workflow_runs": runs}) if response is None else response

        monkeypatch.setattr(subprocess, "check_output", offline)
        runpy.run_path(str(HELPER), run_name="__main__")
        return (tmp_path / "output").exists()

    return run, calls


def test_only_verified_run_is_linked(push, tmp_path):
    run, calls = push
    assert run(runs=[dict(RUN, id=41, conclusion="failure"), RUN])
    endpoint = f"repos/{REPO}/actions/workflows/tests.yaml/runs"
    endpoint += f"?event=merge_group&status=success&head_sha={HEAD}"
    assert calls == [["gh", "api", endpoint]]
    assert (tmp_path / "output").read_text() == "reused=true\n"
    summary = (tmp_path / "summary").read_text()
    assert f"https://github.com/{REPO}/actions/runs/42" in summary
    assert HEAD in summary and BASE in summary


@pytest.mark.parametrize(
    "change",
    [
        {"event": "push"},
        {"event": "pull_request"},
        {"event": "workflow_dispatch"},
        {"event": "schedule"},
        {"head_sha": OTHER},
        {"status": "in_progress"},
        {"conclusion": "failure"},
        {"conclusion": "cancelled"},
        {"run_attempt": 2},
        {"run_attempt": True},
        {"run_attempt": 1.0},
        {"id": "42\nreused=true"},
        {"id": 0},
        {"path": ".github/workflows/main.yaml", "name": "tests"},
        {"repository": {"full_name": "other/repo"}},
        {"head_repository": {"full_name": "other/repo"}},
        {"head_branch": BRANCH.replace(BASE, OTHER)},
        {"head_branch": BRANCH.replace("main/", "other/")},
        {"head_branch": BRANCH + "-extra"},
        {"head_branch": "main"},
        {"head_branch": None},
        {"head_branch": BRANCH.replace("1256", "bogus")},
        {"head_branch": BRANCH[:-1]},
    ],
)
def test_nonmatching_run_builds(push, change):
    run, _ = push
    assert not run(runs=[dict(RUN, **change)])


@pytest.mark.parametrize(
    "options",
    [
        {"runs": []},
        {"runs": [None]},
        {"runs": [{}]},
        {"runs": None},
        {"response": "invalid JSON"},
        {"response": '{"message":"forbidden"}'},
        {"response": subprocess.CalledProcessError(1, "gh")},
        {"response": FileNotFoundError()},
        {"response": subprocess.TimeoutExpired("gh", 15)},
    ],
)
def test_missing_or_invalid_evidence_builds(push, options, tmp_path):
    run, calls = push
    assert not run(**options)
    assert len(calls) == 1
    assert not (tmp_path / "summary").exists()


@pytest.mark.parametrize(
    "env,options",
    [
        ({"GITHUB_EVENT_NAME": "pull_request"}, {}),
        ({"GITHUB_EVENT_NAME": "merge_group"}, {}),
        ({"GITHUB_EVENT_NAME": "workflow_dispatch"}, {}),
        ({"GITHUB_RUN_ATTEMPT": "2"}, {}),
        ({"GITHUB_RUN_ATTEMPT": ""}, {}),
        ({"GITHUB_REF": "refs/heads/other"}, {}),
        ({}, {"forced": True}),
        ({}, {"ref": "refs/tags/main"}),
        ({}, {"after": OTHER}),
        ({}, {"before": "0" * 40}),
        ({}, {"before": ""}),
        ({}, {"before": "invalid"}),
        ({}, {"git": (HEAD, OTHER)}),
        ({}, {"git": (OTHER, BASE)}),
        ({"GITHUB_SHA": "invalid"}, {"after": "invalid"}),
    ],
)
def test_ineligible_context_never_calls_api(push, monkeypatch, env, options):
    run, calls = push
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    assert not run(**options)
    assert not calls


def test_no_summary_no_skip(push, monkeypatch, tmp_path):
    run, _ = push
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path))
    assert not run()


def test_unwritable_output_does_not_claim_reuse(push, monkeypatch, tmp_path):
    run, _ = push
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path))
    assert not run()
    assert not (tmp_path / "summary").read_text()


VALIDATIONS = {
    "changed-python-quality": [
        "Check changed files for new home directory paths",
        "Ruff and Black on changed Python",
        "Validate Claude skills",
        "Verify generated README statistics",
        "Type-check renderer boundary",
        "Build and install wheel",
        "Smoke test installed CLI and renderer",
    ],
    "fast": ["Run fast tier"],
    "corpus-and-integration": [
        "Verify recipe ID lifecycle catalog",
        "Run full suite with coverage floor",
    ],
}


@pytest.mark.parametrize("job_id", VALIDATIONS)
def test_only_confirmed_main_repeat_skips_validation(job_id):
    workflow = yaml.safe_load((HELPER.parents[1] / RUN["path"]).read_text())
    assert workflow.get("on", workflow.get(True)) == {
        "push": {"branches": ["main"]},
        "pull_request": None,
        "merge_group": {"types": ["checks_requested"]},
        "workflow_dispatch": None,
    }
    assert workflow["permissions"] == {"contents": "read", "actions": "read"}
    assert set(workflow["jobs"]) == set(VALIDATIONS)
    job = workflow["jobs"][job_id]
    assert "if" not in job and "needs" not in job
    checkout, probe, python, uv, just, sync, *checks = job["steps"]
    assert checkout["uses"].startswith("actions/checkout@")
    assert checkout["with"] == {"fetch-depth": 0, "persist-credentials": False}
    assert probe["id"] == "reuse" and probe["continue-on-error"] is True
    assert probe["if"] == (
        "github.event_name == 'push' && github.ref == 'refs/heads/main' && github.run_attempt == '1'"
    )
    assert probe["env"] == {"GH_TOKEN": "${{ github.token }}"}
    assert probe["run"] == "python3 -I scripts/reuse_merge_group.py"
    for step in (checkout, python, uv, just, sync):
        assert "if" not in step and not step.get("continue-on-error")
    assert python["uses"].startswith("actions/setup-python@")
    assert uv["uses"].startswith("astral-sh/setup-uv@")
    assert just["uses"].startswith("extractions/setup-just@")
    expected = "uv sync --frozen --extra dev"
    if job_id == "corpus-and-integration":
        assert uv["with"]["enable-cache"] is True
        expected += " --extra koza"
    assert sync["run"] == expected
    assert [step["name"] for step in checks] == VALIDATIONS[job_id]
    for step in checks:
        assert (
            step["if"] == "steps.reuse.outcome != 'success' || steps.reuse.outputs.reused != 'true'"
        )
        assert not step.get("continue-on-error")


def test_review_contract_runs_once_in_the_unfiltered_full_suite():
    workflow = yaml.safe_load((HELPER.parents[1] / RUN["path"]).read_text())
    assert workflow["env"]["RECORD_REVIEW_BASE"] == (
        "${{ github.event.pull_request.base.sha || github.event.merge_group.base_sha || "
        "github.event.before || (github.event_name == 'workflow_dispatch' && 'HEAD') || "
        "'INVALID-REVIEW-BASE' }}"
    )
    assert "PYTEST_ADDOPTS" not in workflow["env"]
    jobs = workflow["jobs"]
    for job in jobs.values():
        assert not {"RECORD_REVIEW_BASE", "PYTEST_ADDOPTS"}.intersection(job.get("env", {}))
        for step in job["steps"]:
            assert "test-record-reviews" not in step.get("run", "")
    fast = jobs["fast"]["steps"][-1]
    full = jobs["corpus-and-integration"]["steps"][-1]
    assert fast["run"] == "just test-fast 4"
    for args, workers in [([], "0"), (["4"], "4")]:
        recipe = subprocess.run(
            ["just", "--dry-run", "test-fast", *args],
            cwd=HELPER.parents[1],
            capture_output=True,
            text=True,
            check=True,
        )
        assert (recipe.stdout + recipe.stderr).strip() == (
            f'uv run --extra dev pytest tests/ -m fast --no-cov -q -n "{workers}" '
            "--dist=loadfile --max-worker-restart=0"
        )
    assert fast["env"] == {"PYTEST_ADDOPTS": "--ignore=tests/test_record_review_contract.py"}
    assert full["run"] == "just test 4" and "env" not in full
    assert (HELPER.parents[1] / "tests/test_record_review_contract.py").is_file()
