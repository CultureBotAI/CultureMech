"""Keep source binding coverage separate from release approval (#687)."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import report_integration_handoff as report


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def handoff(tmp_path):
    bundle, intake, reviewed = (tmp_path / name for name in ("bundle", "intake", "reviewed"))
    for path in (bundle, intake, reviewed):
        path.mkdir()
    # A supported identity with context-only use must never become positive presence.
    records = [
        {
            "case_id": "positive",
            "disposition": "SUPPORTED",
            "positive_occurrences": "2",
            "context_only_mentions": "0",
            "held_source_mentions": "0",
            "change_action": "ADD",
        },
        {
            "case_id": "context",
            "disposition": "SUPPORTED",
            "positive_occurrences": "0",
            "context_only_mentions": "1",
            "held_source_mentions": "0",
            "change_action": "REMOVE",
        },
        {
            "case_id": "held",
            "disposition": "WITHHOLD",
            "positive_occurrences": "0",
            "context_only_mentions": "0",
            "held_source_mentions": "1",
            "change_action": "",
        },
    ]
    products = {}
    for name, subset in [
        ("binding-dispositions.tsv", records),
        ("supported-bindings.tsv", records[:2]),
        ("withheld-bindings.tsv", records[2:]),
    ]:
        with (reviewed / name).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(subset)
        products[name] = report.fingerprint(reviewed / name)
    source = {
        "contract": "culturemech-direct-ingredients-v3",
        "integrated_release": False,
        "git": {"commit": "a" * 40},
        "products": {},
        "counts": {
            "occurrences": 2,
            "variant_context_only_mentions": 1,
            "variant_held_mentions": 1,
        },
    }
    pins = {"source": write_json(bundle / "manifest.json", source)}
    prepared = {
        "source_manifest_sha256": pins["source"],
        "source_contract": source["contract"],
        "source_producer_commit": source["git"]["commit"],
        "counts": {"cases": 3},
        "canonical_sssom": {"status": "historical_snapshot"},
    }
    pins["intake"] = write_json(intake / "intake.json", prepared)
    accepted = {
        "status": "REVIEWED_SOURCE_INTAKE",
        "source_manifest_sha256": pins["source"],
        "source_contract": source["contract"],
        "intake_sha256": pins["intake"],
        "files": products,
        "counts": {"SUPPORTED": 2, "WITHHOLD": 1},
        "canonical_sssom": prepared["canonical_sssom"],
    }
    pins["reviewed"] = write_json(reviewed / "reviewed-intake.json", accepted)
    return bundle, intake, reviewed, pins


def test_supported_context_never_becomes_positive_or_release_approval(handoff):
    result = report.audit(*handoff)
    assert result["integrated_release_ready"] is False
    assert result["binding_coverage"]["supported"]["positive_occurrences"] == 2
    assert result["binding_coverage"]["supported"]["context_only_mentions"] == 1
    assert result["binding_coverage"]["withheld"]["held_source_mentions"] == 1


def test_independent_manifest_pin_required(handoff):
    bundle, intake, reviewed, pins = handoff
    with pytest.raises(report.HandoffError, match="pin mismatch"):
        report.audit(bundle, intake, reviewed, {**pins, "source": "0" * 64})


@pytest.mark.parametrize(
    "name", ["binding-dispositions.tsv", "supported-bindings.tsv", "withheld-bindings.tsv"]
)
def test_unlisted_table_rejected_even_with_matching_manifest_pin(handoff, name):
    bundle, intake, reviewed, pins = handoff
    path = reviewed / "reviewed-intake.json"
    data = json.loads(path.read_text())
    del data["files"][name]
    pins["reviewed"] = write_json(path, data)
    with pytest.raises(report.HandoffError, match=name):
        report.audit(bundle, intake, reviewed, pins)


@pytest.mark.parametrize("search_path", ["bin", ""])
@pytest.mark.parametrize("child_name", ["child", f"child{os.pathsep}one"])
def test_receipt_fingerprints_program_in_child_working_directory(tmp_path, search_path, child_name):
    runner = Path(__file__).resolve().parents[1] / "scripts" / "integration_handoff_run.py"
    for directory, label in (("parent", "parent"), (child_name, "child")):
        program = tmp_path / directory / search_path / "marker"
        program.parent.mkdir(parents=True)
        program.write_text(f"#!/bin/sh\necho {label}\n")
        program.chmod(0o755)

    output = tmp_path / "runs"
    child = tmp_path / child_name
    subprocess.run(
        [
            sys.executable,
            str(runner),
            "--output-dir",
            str(output),
            "--label",
            "relative",
            "--cwd",
            str(child),
            "--env",
            f"PATH={search_path}",
            "--",
            "marker",
        ],
        cwd=tmp_path / "parent",
        check=True,
        capture_output=True,
    )
    (run,) = output.iterdir()
    assert (run / "stdout.log").read_bytes() == b"child\n"
    expected = child / search_path / "marker"
    for name in ("request.json", "receipt.json"):
        data = json.loads((run / name).read_text())
        assert data["argv"] == ["marker"]
        assert data["executable"] == {
            "path": str(expected.resolve()),
            **report.fingerprint(expected),
        }


@pytest.mark.parametrize("absolute", [False, True], ids=["relative", "absolute"])
def test_unstartable_first_match_never_runs_a_later_program(tmp_path, absolute):
    runner = Path(__file__).resolve().parents[1] / "scripts" / "integration_handoff_run.py"
    first, second = (tmp_path / folder / "marker" for folder in ("first", "second"))
    for program in (first, second):
        program.parent.mkdir()
    first.write_text(f"#!{tmp_path}/absent-interpreter\necho invalid\n")
    second.write_text("#!/bin/sh\necho ran > launched\necho valid\n")
    for program in (first, second):
        program.chmod(0o755)

    for label, order, code in (("broken", (first, second), 127), ("working", (second, first), 0)):
        output = tmp_path / label
        search = os.pathsep.join(str(p.parent) if absolute else p.parent.name for p in order)
        result = subprocess.run(
            [
                sys.executable,
                str(runner),
                "--output-dir",
                str(output),
                "--label",
                label,
                "--cwd",
                ".",
                "--env",
                f"PATH={search}",
                "--",
                "marker",
            ],
            cwd=tmp_path,
            capture_output=True,
        )
        (run,) = output.iterdir()
        assert (tmp_path / "launched").exists() == (code == 0)
        assert result.returncode == code
        assert (run / "stdout.log").read_bytes() == (b"valid\n" if code == 0 else b"")
        for name in ("request.json", "receipt.json"):
            data = json.loads((run / name).read_text())
            assert data["argv"] == ["marker"]
            assert data["executable"] == {
                "path": str(order[0].resolve()),
                **report.fingerprint(order[0]),
            }
        receipt = json.loads((run / "receipt.json").read_text())
        assert receipt["returncode"] == code
        assert bool(receipt["launch_error"]) == (code == 127)


def run_marker(tmp_path, command, update=""):
    runner = Path(__file__).resolve().parents[1] / "scripts" / "integration_handoff_run.py"
    # Confine the audit hook to the runner process. Observe the actual launch argument.
    hook = """
import os, runpy, sys
from pathlib import Path
update, sys.argv = sys.argv[1], sys.argv[2:]
def on_launch(event, args):
    if event == "subprocess.Popen":
        Path("attempt").write_text(os.fsdecode(args[0]))
        if update == "bytes":
            Path("A").write_bytes(Path("B").read_bytes())
        elif update:
            os.replace("next", update)
sys.addaudithook(on_launch)
runpy.run_path(sys.argv[0], run_name="__main__")
"""
    args = [str(runner), "--output-dir", "logs", "--label", "marker", "--cwd", ".", "--", command]
    result = subprocess.run(
        [sys.executable, "-B", "-c", hook, update, *args],
        cwd=tmp_path,
        capture_output=True,
    )
    (run,) = (tmp_path / "logs").iterdir()
    request = json.loads((run / "request.json").read_text())
    receipt = json.loads((run / "receipt.json").read_text())
    assert request["argv"] == receipt["argv"] == [command]
    assert result.returncode == receipt["returncode"] == json.loads(result.stdout)["returncode"]
    return request, receipt, (run / "stdout.log").read_bytes()


@pytest.mark.parametrize("command", ["", ".", "..", "marker"])
def test_bare_command_cannot_select_a_path_entry_itself(tmp_path, monkeypatch, command):
    marker = tmp_path / "marker"
    marker.write_text("#!/bin/sh\necho ran > launched\necho marker\n")
    marker.chmod(0o755)
    monkeypatch.setenv("PATH", os.pathsep.join(("marker", ".")))

    request, receipt, stdout = run_marker(tmp_path, command)
    launched = command == "marker"
    assert (tmp_path / "attempt").exists() == launched
    assert (tmp_path / "launched").exists() == launched
    assert receipt["returncode"] == (0 if launched else 127)
    assert receipt["child_returncode"] == (0 if launched else None)
    assert bool(receipt["launch_error"]) == (not launched)
    assert stdout == (b"marker\n" if launched else b"")
    expected = {"path": str(marker.resolve()), **report.fingerprint(marker)} if launched else None
    assert request["executable"] == receipt["executable"] == receipt["executable_after"] == expected


def test_executable_missing_after_success(tmp_path):
    marker = tmp_path / "marker"
    marker.write_text("#!/bin/sh\nmv marker moved\n")
    marker.chmod(0o755)
    _, receipt, _ = run_marker(tmp_path, "./marker")
    assert receipt["returncode"] != 0 and receipt["child_returncode"] == 0
    assert receipt["verification_error"] and receipt["executable_after"] is None


@pytest.mark.parametrize("update", ["marker", "relink", "A", "bytes", ""])
def test_executable_recheck(tmp_path, update):
    a, b = tmp_path / "A", tmp_path / "B"
    for program in (a, b):
        program.write_text(f"#!/bin/sh\necho {program.name}\n")
        program.chmod(0o755)
    (tmp_path / "marker").symlink_to("A")
    if update == "A":  # Replace the target with identical bytes at the same pathname.
        (tmp_path / "next").write_bytes(a.read_bytes())
        (tmp_path / "next").chmod(0o755)
    else:
        (tmp_path / "next").symlink_to("A" if update == "relink" else "B")
    expected = {"path": str(a.resolve()), **report.fingerprint(a)}
    destination = "marker" if update == "relink" else update
    request, receipt, stdout = run_marker(tmp_path, "./marker", destination)
    assert stdout == (b"B\n" if update in ("marker", "bytes") else b"A\n")
    assert request["executable"] == receipt["executable"] == expected
    assert request["executable_identity"] == receipt["executable_identity"]
    assert (receipt["executable_identity_after"] != request["executable_identity"]) == (
        update in ("marker", "relink", "A")
    )
    assert bool(receipt["returncode"]) == bool(update)
    assert receipt["child_returncode"] == 0 and receipt["launch_error"] is None
    assert bool(receipt["verification_error"]) == bool(update)
    target = b if update == "marker" else a
    assert receipt["executable_after"] == {
        "path": str(target.resolve()),
        **report.fingerprint(target),
    }


@pytest.mark.parametrize("absolute", [False, True])
@pytest.mark.parametrize("suffix", ["/", "/.", ""])
def test_explicit_command_spelling(tmp_path, absolute, suffix):
    marker = tmp_path / "marker"
    marker.write_text("#!/bin/sh\necho ran > launched\necho marker\n")
    marker.chmod(0o755)
    command = (str(marker) if absolute else "marker" if suffix else "./marker") + suffix
    _, receipt, stdout = run_marker(tmp_path, command)
    if suffix:
        assert not (tmp_path / "launched").exists()
        assert not (tmp_path / "attempt").exists()
        assert receipt["returncode"] == 127 and receipt["launch_error"]
        assert not stdout
    else:
        assert (tmp_path / "attempt").read_text() == command
        assert receipt["returncode"] == 0 and stdout == b"marker\n"


def test_modified_supported_product_rejected(handoff):
    bundle, intake, reviewed, pins = handoff
    path = reviewed / "supported-bindings.tsv"
    path.write_text(path.read_text() + "\n")
    with pytest.raises(report.HandoffError, match="Product mismatch"):
        report.audit(bundle, intake, reviewed, pins)


def test_cross_intake_relationship_rejected_even_with_matching_manifest_pin(handoff):
    bundle, intake, reviewed, pins = handoff
    path = reviewed / "reviewed-intake.json"
    data = json.loads(path.read_text())
    data["intake_sha256"] = "0" * 64
    pins["reviewed"] = write_json(path, data)
    with pytest.raises(report.HandoffError, match="Prepared intake relationship"):
        report.audit(bundle, intake, reviewed, pins)


def test_duplicate_binding_cases_are_rejected():
    with pytest.raises(report.HandoffError, match="Duplicate"):
        report.keyed([{"case_id": "same"}, {"case_id": "same"}])


@pytest.mark.parametrize("count", ["-1", "1.5", "1e2", ""])
def test_counts_cannot_mask_excluded_or_negative_occurrences(count):
    with pytest.raises(report.HandoffError, match="Invalid count"):
        report.summarize([{"positive_occurrences": count}])
