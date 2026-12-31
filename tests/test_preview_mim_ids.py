"""CultureMech #865/#866, 2026-12-31. Offline stable ID preview and replay safeguards."""

import csv
import hashlib
import io
import json
import sys
from types import SimpleNamespace

import pytest
from adhoc import preview_mim_ids as cli
from adhoc.preview_mim_ids import PILOT, compare, old_answer, pinned, preview, transition

from culturemech.ingredients.mim_label_index import INDEX_HEADER, LabelIndexError, MIMLabelIndex

LIVE = ("Acid", "preferred_term", "CHEBI:1", "Acid", "CHEBI:1", "MAPPED", "unique", "MIM:0000001")
SYN = ("Anion", "synonym", *LIVE[2:])


def csv_bytes(*rows, header=(*INDEX_HEADER, "mim_id")):
    stream = io.StringIO(newline="")
    csv.writer(stream).writerows((header, *rows))
    return stream.getvalue().encode()


@pytest.mark.parametrize(
    ("before", "after", "result"),
    [
        ("", "", "unresolved"),
        (None, None, "unresolved"),
        (None, "CHEBI:1", "gained"),
        ("CHEBI:1", None, "lost"),
        ("CHEBI:1", "CHEBI:1", "same"),
        ("CHEBI:1", "CHEBI:2", "changed"),
    ],
)
def test_transitions(before, after, result):
    assert transition(before, after) == result


def test_preview_preserves_owner_sequence_without_refreshing_v1():
    raw = csv_bytes(LIVE, SYN)
    with pytest.raises(LabelIndexError, match="header"):
        MIMLabelIndex.from_csv_bytes(raw)
    index, owners = preview(raw)
    assert owners == [LIVE[-1], LIVE[-1]]
    assert [r.label for r in index.rows] == ["Acid", "Anion"]
    with pytest.raises(ValueError, match="header"):
        preview(csv_bytes(LIVE[:-1], header=INDEX_HEADER))


@pytest.mark.parametrize("bad_id", ["", "MIM:1", "MIM:0000000", "MIM:000000１", "CHEBI:1"])
def test_bad_ids(bad_id):
    with pytest.raises(ValueError, match="Invalid MIM"):
        preview(csv_bytes((*LIVE[:-1], bad_id)))


def test_invalid_shapes_or_owners():
    with pytest.raises(ValueError, match="field count"):
        preview(csv_bytes(LIVE[:-1]))
    with pytest.raises(ValueError, match="field count"):
        preview(csv_bytes((*LIVE, "extra")))
    with pytest.raises(ValueError, match="Conflicting"):
        preview(csv_bytes(LIVE, (*SYN[:2], "CHEBI:2", *SYN[3:])))


def test_native_checks_still_apply():
    rejected = (*LIVE[:5], "REJECTED", *LIVE[6:])
    with pytest.raises(LabelIndexError, match="tombstone"):
        preview(csv_bytes(rejected))
    with pytest.raises(LabelIndexError, match="contiguous"):
        preview(csv_bytes(LIVE, SYN, LIVE))


def test_input_changed(tmp_path):
    path = tmp_path / "trial.csv"
    path.write_bytes(csv_bytes(LIVE))
    with pytest.raises(ValueError, match="Changed"):
        pinned(path, "0" * 64)
    link = tmp_path / "link"
    link.symlink_to(path)
    with pytest.raises(ValueError, match="Bad input"):
        pinned(link, hashlib.sha256(path.read_bytes()).hexdigest())


def test_preview_refuses_resolver_drift_before_reading_trial(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "RESOLVER", "0" * 64)
    monkeypatch.setattr(
        sys, "argv", ["preview", "--candidate", str(tmp_path / "absent"), "--check"]
    )
    with pytest.raises(ValueError, match="Changed input: mim_label_index[.]py"):
        cli.main()


@pytest.mark.parametrize("mode", ["--pilot", "--full"])
def test_cli_requires_replay_paths(tmp_path, monkeypatch, capsys, mode):
    path = tmp_path / "trial.csv"
    path.write_bytes(csv_bytes(LIVE))
    monkeypatch.setattr(cli, "CANDIDATE", hashlib.sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(sys, "argv", ["preview", "--candidate", str(path), mode])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2
    assert "Replay requires --references, --mentions and --output" in capsys.readouterr().err


def test_fallback_is_visible_even_when_identifier_does_not_change():
    old, _ = preview(csv_bytes(LIVE, SYN))
    trial, _ = preview(csv_bytes(LIVE))
    descriptor = {"preferred_term": "Anion", "term": {"id": "CHEBI:1"}}
    mention = {
        "case_id": PILOT,
        "ingredient_json": json.dumps(descriptor),
        **{k: v or "" for k, v in old_answer(old.resolve(descriptor)).items()},
    }
    rows = [{**mention, "counts_as_presence": v} for v in ("true", "false")]
    case = {
        "label": "Anion",
        "producer_target": "CHEBI:1",
        "positive_occurrences": "1",
        "context_only_mentions": "1",
    }
    answers = compare(rows, {PILOT: case}, old, trial, True)
    assert {key[1] for key in answers} == {"positive", "context"}
    assert {key[2:6] for key in answers} == {("mim_exact", "local_fallback", "CHEBI:1", "same")}
    with pytest.raises(ValueError, match="Wrong counts"):
        compare(rows[:1], {PILOT: case}, old, trial, True)
    with pytest.raises(ValueError, match="Different source case"):
        compare(rows, {PILOT: {**case, "producer_target": "CHEBI:2"}}, old, trial, True)
    rows[0]["resolved_identifier"] = "CHEBI:2"
    with pytest.raises(ValueError, match="Baseline resolved_identifier"):
        compare(rows, {PILOT: case}, old, trial, True)


def test_replay_preserves_owners_roles_and_output_guards(tmp_path, monkeypatch):
    """Exercise both modes against small synthetic observations in the frozen case scope."""
    former = (
        "Legacy",
        "preferred_term",
        "CHEBI:1",
        "Legacy",
        "CHEBI:1",
        "REJECTED",
        "unique",
        "MIM:0000002",
    )
    raw = csv_bytes(former, LIVE)
    trial, owners = preview(raw)
    assert owners == ["MIM:0000002", "MIM:0000001"]
    assert trial.resolve_label("Legacy").identifier == "CHEBI:1"
    old, _ = preview(csv_bytes(LIVE))
    descriptor = {"preferred_term": "Legacy", "term": {"id": "CHEBI:1"}}
    row = {
        "ingredient_json": json.dumps(descriptor),
        **old_answer(old.resolve(descriptor)),
    }
    case = {
        "label": "Legacy",
        "historical_decision": "WITHHOLD",
        "review_basis": "fixture",
        "producer_target": "CHEBI:1",
        "positive_occurrences": "0",
        "context_only_mentions": "0",
    }
    cases = [
        dict(case, case_id=PILOT, positive_occurrences="2"),
        dict(case, case_id="another", context_only_mentions="1"),
    ]
    cases.extend(dict(case, case_id=str(i)) for i in range(5005))
    positive = dict(row, case_id=PILOT, counts_as_presence="true")
    context = dict(row, case_id="another", counts_as_presence="false")
    with pytest.raises(ValueError, match="Missing presence"):
        compare([dict(positive, counts_as_presence="1")], {PILOT: case}, old, trial, False)

    def write_input(name, rows):
        path = tmp_path / name
        with path.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
        monkeypatch.setattr(cli, name, hashlib.sha256(path.read_bytes()).hexdigest())
        return path

    monkeypatch.setattr(cli, "CANDIDATE", hashlib.sha256(raw).hexdigest())
    args = SimpleNamespace(
        references=write_input("REFERENCES", cases),
        mentions=write_input("MENTIONS", [positive, context, positive]),
        output=tmp_path / "pilot",
        pilot=True,
    )
    cli.replay(args, old, trial, owners)
    assert json.loads((args.output / "summary.json").read_bytes())["total_compared"] == 2
    args.pilot = False
    args.output = tmp_path / "full"
    cli.replay(args, old, trial, owners)
    files = {path.name: path.read_bytes() for path in args.output.iterdir()}
    summary = json.loads(files["summary.json"])
    assert summary["mode"] == "full"
    assert summary["total_compared"] == 3
    assert summary["target_transitions"] == {"positive": {"same": 2}, "context": {"same": 1}}
    assert summary["installed"] is False and summary["source_assignment_authorized"] is False
    assert summary["output_sha256"] == {
        name: hashlib.sha256(files[name]).hexdigest() for name in ("effects.tsv", "index-rows.tsv")
    }
    assert files["index-rows.tsv"].decode().splitlines() == [
        "data_row\trecord_id\tmapping_status\tassignment_authorized",
        "1\tMIM:0000002\tREJECTED\tfalse",
        "2\tMIM:0000001\tMAPPED\tfalse",
    ]
    effects = list(csv.DictReader(io.StringIO(files["effects.tsv"].decode()), delimiter="\t"))
    assert [(r["case_id"], r["role"], r["mentions"]) for r in effects] == [
        ("another", "context", "1"),
        (PILOT, "positive", "2"),
    ]
    for effect in effects:
        assert effect["historical_decision"] == "WITHHOLD"
        assert effect["assignment_authorized"] == "false"
        assert effect["before_source"] == "local_fallback"
        assert effect["after_source"] == "mim_exact"
        assert effect["after_target"] == "CHEBI:1"
    with pytest.raises(FileExistsError):
        cli.replay(args, old, trial, owners)
    assert {path.name: path.read_bytes() for path in args.output.iterdir()} == files
