"""Changed-file checks adapted from PathwayMech fa29962a6. See scripts/check_private_paths.LICENSE."""

import gzip
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

CHECK = Path(__file__).resolve().parents[1] / "scripts/check_private_paths.py"
ACCOUNT = b"fixture-1025"
MAC = b"/Users/" + ACCOUNT
LINUX = b"/home/" + ACCOUNT


def git(repo, *args):
    subprocess.run(
        ["git", "-c", "user.name=fixture", "-c", "user.email=", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def commit(repo):
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "fixture")


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "receipt").write_bytes(MAC + b"/old")
    commit(tmp_path)
    return tmp_path


def check(repo, status, base="HEAD", *args):
    result = subprocess.run(
        [sys.executable, str(CHECK), "--base", base, *args], cwd=repo, capture_output=True
    )
    output = result.stdout + result.stderr
    assert ACCOUNT not in output and str(repo).encode() not in output
    assert result.returncode == status, output
    return output


def archive(*, compression=zipfile.ZIP_DEFLATED, **files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression) as z:
        for name, data in files.items():
            z.writestr(name, data)
    return stream.getvalue()


def test_existing_changed_deleted_and_untracked(repo):
    assert not check(repo, 0)
    path = repo / "receipt"
    path.write_bytes(b"new note\n" + MAC + b"/old")
    assert not check(repo, 0)
    path.write_bytes(MAC + b"/new")
    assert b"macOS=1" in check(repo, 1)
    path.unlink()
    (repo / "checks with spaces").write_bytes(LINUX + b"/db")
    assert b"checks with spaces" in check(repo, 1)
    git(repo, "add", "-A")
    assert b"Linux=1" in check(repo, 1)


def test_explicit_commits_and_per_path_counts(repo):
    receipt = repo / "receipt"
    receipt.write_bytes(b"\n".join([MAC + b"/old"] * 2 + [LINUX + b"/x"]))
    commit(repo)
    receipt.write_bytes(b"clean")
    output = check(repo, 1, "HEAD^", "--head", "HEAD")
    assert b"receipt" in output and b"macOS=1" in output and b"Linux=1" in output
    assert not check(repo, 0)
    check(repo, 2, "missing-base")


def test_review_fields_and_encodings(repo):
    # Shapes from saved commands, proposal locators and file URIs, using a synthetic login.
    data = b"\n".join(
        [
            b"check --root=" + MAC + b"/repo",
            b'{"locator":"' + MAC.replace(b"/", rb"\/") + rb'\/inputs"}',
            LINUX.replace(b"/", rb"\u002f") + b"/file",
            b"file://" + MAC.replace(b"/", b"%2F") + b"%2fwork",
            LINUX.replace(b"/", b"%252f") + b"/cache",
        ]
    )
    (repo / "review.yaml").write_bytes(data)
    out = check(repo, 1)
    assert b"macOS=3" in out and b"Linux=2" in out


def test_public_links_ci_and_examples(repo):
    # The CI transcripts and web links use these shapes.
    (repo / "notes").write_bytes(
        b"file:///home/runner/work/project\n/Users/runner/work/project\n"
        b"/home/<account>/doc /Users/username/repo <home>/work\n"
        b"https://example.invalid" + LINUX + b"/page\n"
        b"https%3A%2F%2Fexample.invalid%2FUsers%2F" + ACCOUNT + b"/repo"
    )
    assert not check(repo, 0)


def test_compressed_deltas_and_zip_names(repo):
    path = repo / "evidence.zip"
    path.write_bytes(archive(log=MAC + b"/old"))
    commit(repo)
    path.write_bytes(archive(log=MAC + b"/old", extra=b"clean"))
    assert not check(repo, 0)
    path.write_bytes(archive(log=MAC + b"/old", **{LINUX.decode() + "/file": MAC}))
    (repo / "trace.gz").write_bytes(gzip.compress(LINUX))
    out = check(repo, 1)
    assert b"evidence.zip" in out and b"trace.gz" in out
    assert out.count(b"Linux=1") == 2 and out.count(b"macOS=1") == 1


def test_unreadable_inputs_warn_and_other_members_still_count(repo):
    (repo / "partial.zip.part-001").write_bytes(b"PK")
    (repo / "other.xz").write_bytes(b"invalid")
    (repo / "broken.gz").write_bytes(b"invalid")
    (repo / "large.gz").write_bytes(gzip.compress(b"x" * (8 * 1024 * 1024 + 1)))
    (repo / "nested.zip").write_bytes(archive(log=gzip.compress(MAC)))
    assert check(repo, 0).count(b"not inspected") == 5
    (repo / "nested.zip").write_bytes(archive(log=gzip.compress(MAC), plain=LINUX))
    out = check(repo, 1)
    assert out.count(b"not inspected") == 5 and b"Linux=1" in out


def test_unchanged_move_and_unknown_baseline(repo):
    git(repo, "mv", "receipt", "renamed")
    assert not check(repo, 0)
    path = repo / "legacy.gz"
    path.write_bytes(gzip.compress(MAC + b"/old\n" + b"x" * (8 * 1024 * 1024)))
    commit(repo)
    path.write_bytes(gzip.compress(MAC + b"/old"))
    assert b"not inspected" in check(repo, 0)


def test_large_text_and_oversize_input(repo):
    # Actual exported tables can exceed the archive expansion budget.
    table = repo / "edges.tsv"
    table.write_bytes(b"x\n" * (4 * 1024 * 1024) + MAC)
    assert b"macOS=1" in check(repo, 1)
    with table.open("wb") as stream:
        stream.truncate(64 * 1024 * 1024 + 1)
    assert b"not inspected" in check(repo, 0)


def test_move_with_unrelated_edit_and_new_zip_comment(repo):
    path = repo / "receipt"
    path.write_bytes(MAC + b"/old\n" + b"evidence line\n" * 10)
    commit(repo)
    git(repo, "mv", "receipt", "summary")
    with (repo / "summary").open("ab") as stream:
        stream.write(b"new note\n")
    assert not check(repo, 0)
    with zipfile.ZipFile(repo / "bundle.zip", "w") as z:
        member = zipfile.ZipInfo("note")
        member.comment = LINUX + b"/cache"
        z.writestr(member, b"clean")
    assert b"Linux=1" in check(repo, 1)


@pytest.mark.parametrize("row", ["csv", "quoted", "query", "public"])
def test_remote_route_and_local_fields(repo, row):
    public = b"https://example.invalid" + LINUX + b"/guide"
    data = {
        "csv": public + b"," + LINUX + b"/log," + MAC + b"/db",
        "quoted": b'"' + public + b'","' + MAC + b'/log"',
        "query": public + b"?locator=" + MAC.replace(b"/", b"%2F") + b"%2Fdb",
        "public": public + b"?lang=en",
    }
    (repo / "fields.csv").write_bytes(data[row])
    commit(repo)
    output = check(repo, 0 if row == "public" else 1, "HEAD^", "--head", "HEAD")
    expected = {
        "csv": b'"fields.csv" Linux=1 macOS=1\n',
        "quoted": b'"fields.csv" macOS=1\n',
        "query": b'"fields.csv" macOS=1\n',
        "public": b"",
    }
    assert output == expected[row]


@pytest.mark.parametrize("style", ["native", "escaped", "encoded", "forward", "case", "ordinary"])
def test_windows_profile_forms(repo, style):
    native = b"Q:\\Users\\" + ACCOUNT + b"\\work\\check"
    data = {
        "native": native,
        "escaped": b'{"path":"' + native.replace(b"\\", b"\\\\") + b'"}',
        "encoded": native.replace(b"\\", b"%5C").replace(b":", b"%3A"),
        "forward": native.replace(b"\\", b"/"),
        "case": native.replace(b"Users", b"uSeRs"),
        "ordinary": native.replace(b"Users", b"Programs"),
    }
    (repo / "trace").write_bytes(data[style])
    commit(repo)
    expected = b"" if style == "ordinary" else b'"trace" Windows=1\n'
    assert check(repo, int(bool(expected)), "HEAD^", "--head", "HEAD") == expected


def test_windows_serialization_change_is_not_a_new_locator(repo):
    value = b"Q:/Users/" + ACCOUNT + b"/old"
    path = repo / "trace"
    path.write_bytes(value)
    commit(repo)
    path.write_bytes(value.replace(b"/", b"\\\\"))
    assert not check(repo, 0)
    path.write_bytes(value.replace(b"/", b"\\").replace(b"old", b"new"))
    assert check(repo, 1) == b'"trace" Windows=1\n'


def test_site_link_and_adjacent_locators_all_count(repo):
    folder = repo / "home" / ACCOUNT.decode()
    folder.mkdir(parents=True)
    (folder / "help").write_text("page")
    commit(repo)
    (repo / "links").write_bytes(
        b'<a href="' + LINUX + b"/help?locator=" + MAC + b'/db">help</a>\n'
        b'<img src="file://' + LINUX + b'/avatar">'
    )
    assert check(repo, 1) == b'"links" Linux=2 macOS=1\n'


@pytest.mark.parametrize(
    "prefix,platform",
    [
        (b"/Users/", b"macOS"),
        (b"/home/", b"Linux"),
        (b"Q:\\Users\\", b"Windows"),
    ],
)
def test_unicode_profile_and_malformed_neighbor(repo, prefix, platform):
    login = "試験".encode()
    (repo / "trace").write_bytes(b"\xff\n" + prefix + login + b"/work\n\x80")
    commit(repo)
    expected = b'"trace" ' + platform + b"=1\n"
    assert check(repo, 1, "HEAD^", "--head", "HEAD") == expected


def test_distinct_unicode_account_tails_are_not_collapsed(repo):
    trace = repo / "trace"
    prefix = b"/home/" + ACCOUNT
    trace.write_bytes(prefix + "試験".encode() + b"/work")
    commit(repo)
    trace.write_bytes(prefix + "試作".encode() + b"/work")
    assert check(repo, 1) == b'"trace" Linux=1\n'
    trace.write_bytes(b"unrelated \xff bytes")
    assert not check(repo, 0)


@pytest.mark.parametrize("root,platform", [("home", b"Linux"), ("Users", b"macOS")])
def test_local_links_are_independent_of_site_files(repo, root, platform):
    folder = repo / root / ACCOUNT.decode()
    folder.mkdir(parents=True)
    (folder / "index.html").write_text("page")
    route = b"/" + root.encode() + b"/" + ACCOUNT + b"/"
    (repo / "report.md").write_bytes(
        b"\n".join(
            [
                b"[page](" + route + b")",
                b'<a href="' + route + b'index.html">file</a>',
                b"." + route,
                b".." + route,
                b"../../.." + route,
                b"[local](file:///var/.." + route + b"file)",
                b'<a href="file:///var/%2e%2e' + route + b'file">file</a>',
            ]
        )
    )
    expected = b'"report.md" ' + platform + b"=7\n"
    git(repo, "add", root)
    assert check(repo, 1) == expected
    commit(repo)
    assert check(repo, 1, "HEAD^", "--head", "HEAD") == expected


def test_localhost_file_authority_matches_empty_authority(repo):
    trace = repo / "trace"
    trace.write_bytes(b"file://" + MAC + b"/old")
    commit(repo)
    trace.write_bytes(b"file://localhost" + MAC + b"/old")
    assert not check(repo, 0)
    trace.write_bytes(b"file://localhost" + MAC + b"/new\nfile://localhost" + LINUX)
    assert check(repo, 1) == b'"trace" Linux=1 macOS=1\n'


@pytest.mark.parametrize("root,platform", [("home", b"Linux"), ("Users", b"macOS")])
@pytest.mark.parametrize(
    "account,leaf,changed",
    [
        (ACCOUNT.decode(), "測", "試"),
        ("試験", "測", "試"),
        (ACCOUNT.decode(), "𐐀", "𐐁"),
    ],
)
def test_json_unicode_escapes_compare_complete_paths(repo, root, platform, account, leaf, changed):
    path = repo / "trace"
    value = {"where": "/".join(("", root, account, f"report-{leaf}.txt"))}
    path.write_text(json.dumps(value))
    commit(repo)
    assert check(repo, 1, "HEAD^", "--head", "HEAD") == b'"trace" ' + platform + b"=1\n"
    value["where"] = value["where"].replace(leaf, changed)
    path.write_text(json.dumps(value))
    commit(repo)
    assert check(repo, 1, "HEAD^", "--head", "HEAD") == b'"trace" ' + platform + b"=1\n"
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    assert not check(repo, 0)


@pytest.mark.parametrize("style", ["native", "json", "changed"])
def test_windows_numeric_u_account(repo, style):
    native = "Q:\\Users\\" + "u123456" + r"\Documents\notes.txt"
    trace = repo / "trace"
    trace.write_text(native)
    if style == "native":
        assert check(repo, 1) == b'"trace" Windows=1\n'
    else:
        commit(repo)
        trace.write_text(json.dumps(native if style == "json" else native + ".new"))
        expected = b"" if style == "json" else b'"trace" Windows=1\n'
        assert check(repo, int(bool(expected))) == expected


def test_json_escaped_backslash_is_not_a_unicode_escape(repo):
    prefix = "Q:\\Users\\" + ACCOUNT.decode()
    path = repo / "trace"
    path.write_text(json.dumps(prefix + r"\u0061"))
    commit(repo)
    path.write_text(json.dumps(prefix + r"\a"))
    assert check(repo, 1) == b'"trace" Windows=1\n'


@pytest.mark.parametrize(
    "compression",
    [
        zipfile.ZIP_STORED,
        zipfile.ZIP_DEFLATED,
        zipfile.ZIP_BZIP2,
        zipfile.ZIP_LZMA,
    ],
)
def test_bad_zip_member_warns_and_later_member_is_checked(repo, compression):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression) as z:
        z.writestr("broken", b"first member")
        z.writestr("readable", LINUX + b"/work")
    data = bytearray(stream.getvalue())
    # Damage the first member's data, past the four-byte ZIP LZMA prefix if present.
    start = data.index(b"broken") + len(b"broken")
    data[start + (4 if compression == zipfile.ZIP_LZMA else 0)] = 0xFF
    (repo / "partial.zip").write_bytes(data)
    assert check(repo, 1) == b'"partial.zip" not inspected\n"partial.zip" Linux=1\n'


def test_changed_path_check_uses_the_event_base():
    import yaml

    workflow = CHECK.parents[1] / ".github/workflows/tests.yaml"
    document = yaml.safe_load(workflow.read_text())
    steps = document["jobs"]["changed-python-quality"]["steps"]
    assert "github.event.pull_request.base.sha" in document["env"]["RECORD_REVIEW_BASE"]
    assert "github.event.merge_group.base_sha" in document["env"]["RECORD_REVIEW_BASE"]
    assert any(
        'scripts/check_private_paths.py --base "$RECORD_REVIEW_BASE" --head HEAD'
        in step.get("run", "")
        for step in steps
    )


def test_archived_recipe_path_removal_and_reintroduction(repo):
    archive = repo / "reports/archive"
    archive.mkdir(parents=True)
    path = archive / "validation.json"
    suffix = "data/normalized_yaml/category/recipé.yaml"
    original = json.dumps([{"path": MAC.decode() + "/project/" + suffix}])
    path.write_text(original)
    commit(repo)
    path.write_text(json.dumps([{"path": suffix}]))
    commit(repo)
    assert not check(repo, 0, "HEAD^", "--head", "HEAD")
    path.write_text(original)
    commit(repo)
    assert check(repo, 1, "HEAD^", "--head", "HEAD") == (
        b'"reports/archive/validation.json" macOS=1\n'
    )


def delta(repo, filename, before, after, status):
    """Compare two commits, including the original reproducers from #876–880."""
    for value in (before, after):
        (repo / filename).write_bytes(value.encode() if isinstance(value, str) else value)
        commit(repo)
    output = check(repo, status, "HEAD^", "--head", "HEAD")
    assert b"x" * 8 not in output
    return output


PROFILE = "/home/" + "x" * 8
PROFILES = [
    ("Linux", PROFILE),
    ("macOS", "/Users/" + "x" * 8),
    ("Windows", "Q:\\Users\\" + "x" * 8),
]


@pytest.mark.parametrize("platform,root", PROFILES, ids=["linux", "mac", "windows"])
@pytest.mark.parametrize("separator", ["\n", "\t"], ids=["newline", "tab"])
def test_876_json_log_boundary(repo, separator, platform, root):
    start = "start" + separator
    before = json.dumps({"log": start})
    after = json.dumps({"log": start + root + ("\\trace" if platform == "Windows" else "/trace")})
    assert delta(repo, "report.json", before, after, 1) == f'"report.json" {platform}=1\n'.encode()


@pytest.mark.parametrize("literal", [False, True])
def test_876_equivalent_controls_and_literal_backslashes(repo, literal):
    log = "start" + (r"\n" if literal else "\n") + PROFILE + "/trace"
    before = json.dumps({"log": log})
    after = before.replace(r"\n", r"\u000a") if not literal else before
    assert not delta(repo, "report.json", "{}" if literal else before, after, 0)


@pytest.mark.parametrize("platform,root", PROFILES, ids=["linux", "mac", "windows"])
@pytest.mark.parametrize("space", [" ", "%20"], ids=["raw", "percent"])
def test_877_changed_leaf_in_quoted_field(repo, platform, root, space):
    sep = "\\" if platform == "Windows" else "/"
    prefix = root + sep + "My" + space + "Files" + sep
    before = json.dumps({"path": prefix + "old.txt"})
    after = json.dumps({"path": prefix + "new.txt"})
    assert delta(repo, "record.json", before, after, 1) == f'"record.json" {platform}=1\n'.encode()


def test_877_equivalent_space_spelling(repo):
    original = json.dumps({"path": PROFILE + "/My Files/old.txt"})
    assert not delta(repo, "record.json", original, original.replace("My ", "My%20"), 0)


@pytest.mark.parametrize("change", ["cell", "path", "query", "query_path"])
def test_878_independent_fields(repo, change):
    loc = PROFILE + "/log"
    before = "|Path|State|\n|---|---|\n|" + loc + "|pending|\n"
    if change.startswith("query"):
        before = "https://example.invalid/?file=" + loc + "&state=pending"
    moved = change.endswith("path")
    after = before.replace("log", "new") if moved else before.replace("pending", "")
    output = delta(repo, "notes.md", before, after, int(moved))
    assert output == (b'"notes.md" Linux=1\n' if moved else b"")


@pytest.mark.parametrize("case", ["new", "edited", "remove", "unknown"])
def test_879_partial_zip_baselines(repo, case):
    image = b"\x00\x01"
    log = (PROFILE + "/trace").encode()
    before = {"image.bin": image}
    after = {"image.bin": image, "log.txt": log}
    if case == "edited":
        before["log.txt"] = log + b".old"
    if case == "remove":
        before["log.txt"] = log
        del after["image.bin"]
    if case == "unknown":
        before["log.txt"] = image
    added = case in ("new", "edited")
    output = delta(
        repo,
        "evidence.zip",
        archive(compression=zipfile.ZIP_STORED, **before),
        archive(compression=zipfile.ZIP_STORED, **after),
        int(added),
    )
    assert b"not inspected" in output
    assert (b"Linux=1" in output) == added


@pytest.mark.parametrize("flag", ["-I", "-L", "-isystem"])
@pytest.mark.parametrize("platform,root", PROFILES, ids=["linux", "mac", "windows"])
def test_880_attached_compiler_paths(repo, flag, platform, root):
    loc = root + ("\\include" if platform == "Windows" else "/include")
    before, after = "cc -c file.c", "cc " + flag + loc + " -c file.c"
    assert delta(repo, "build.log", before, after, 1) == f'"build.log" {platform}=1\n'.encode()
    (repo / "build.log").write_text(after.replace(flag, flag + " "))
    commit(repo)
    assert not check(repo, 0, "HEAD^", "--head", "HEAD")


def test_880_relative_and_remote_arguments(repo):
    loc = PROFILE + "/include"
    after = f"cc prefix-I{loc} src/-L{loc} -Ihttps://example.invalid{loc} -Irelative{loc}"
    assert not delta(repo, "build.log", "cc", after, 0)


def test_876_distinct_native_windows_directories(repo):
    root = PROFILES[-1][1]
    before, after = root + r"\n\notes.txt", root + r"\n\other.txt"
    assert delta(repo, "build.log", before, after, 1) == b'"build.log" Windows=1\n'


@pytest.mark.parametrize("opener", ["'", '"', '"file://', '"-I'])
def test_877_quoted_argument_boundary(repo, opener):
    before = opener + PROFILE + "/My Files/old.txt" + opener[0] + " pending"
    after = before.replace("old.txt", "new.txt")
    assert delta(repo, "log", before, after, 1) == b'"log" Linux=1\n'
    (repo / "log").write_text(after.replace("pending", "done"))
    commit(repo)
    assert not check(repo, 0, "HEAD^", "--head", "HEAD")


def test_879_repeated_member_names(repo):
    def pack(second):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("log.txt", b"\x00\x01")
            with pytest.warns(UserWarning, match="Duplicate name"):
                z.writestr("log.txt", second)
        return stream.getvalue()

    out = delta(repo, "evidence.zip", pack("clean"), pack(PROFILE + "/log"), 1)
    assert out == b'"evidence.zip" not inspected\n"evidence.zip" Linux=1\n'
