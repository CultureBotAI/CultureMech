"""Two-commit checks for CultureMech #876–880 and the follow-up review.

Adapted from CultureBotAI/PathwayMech. See scripts/check_private_paths.LICENSE.
"""

import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote

import pytest
import yaml
from check_private_paths import counts

CHECK = Path(__file__).resolve().parents[1] / "scripts/check_private_paths.py"
ACCOUNT = "x" * 8
LINUX = "/home/" + ACCOUNT
MAC = "/Users/" + ACCOUNT
WIN = "Q:\\Users\\" + ACCOUNT
MIXED = MAC.replace("Users", "uSeRS")
ROOTS = (LINUX, MAC, WIN)


def git(repo, *args):
    command = ["git", "-c", "user.name=fixture", "-c", "user.email=", *args]
    subprocess.run(command, cwd=repo, check=True, capture_output=True)


def commit(repo, name, data):
    (repo / name).write_bytes(data.encode() if isinstance(data, str) else data)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "fixture")


def check(repo, status, *args):
    run = subprocess.run([sys.executable, str(CHECK), *args], cwd=repo, capture_output=True)
    output = run.stdout + run.stderr
    assert ACCOUNT.encode() not in output and str(repo).encode() not in output
    assert run.returncode == status, output
    return output


def compare(repo, base, head, status):
    return check(repo, status, "--base", base, "--head", head)


def pack(**files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in files.items():
            z.writestr(name, body)
    return buf.getvalue()


def examples():
    # The last two fields are counts, never full-path identities.
    for platform, root in zip(("linux", "mac", "win"), ROOTS, strict=True):
        sep = "\\" if root == WIN else "/"
        for label, control in (("newline", "\n"), ("tab", "\t")):
            start = "start" + control
            before = json.dumps({"log": start})
            after = json.dumps({"log": start + root + sep + "trace"})
            yield f"876-{platform}-{label}", "report.json", before, after, 0, 1
        for label, space in (("space", " "), ("encoded", "%20"), ("plain", "")):
            folder = root + sep + "My" + space + "Files" + sep
            old = json.dumps({"path": folder + "old.txt"})
            new = json.dumps({"path": folder + "new.txt"})
            yield f"877-{platform}-{label}", "record.json", old, new, 1, 1
        for flag in ("-I", "-L", "-isystem"):
            loc = root + sep + "include"
            joined = "cc " + flag + loc + " -c file.c"
            spaced = joined.replace(flag, flag + " ")
            # The Linux word exclusion also covers multi-letter attached options.
            count = int(root != LINUX or len(flag) == 2)
            yield f"880-{platform}{flag}", "build.log", "cc -c file.c", joined, 0, count
            yield f"880-{platform}{flag}-spacing", "build.log", joined, spaced, count, 1

    log = json.dumps({"log": "start\n" + LINUX + "/trace"})
    yield "876-newline-encoding", "report.json", log, log.replace(r"\n", r"\u000a"), 1, 1
    yield "876-literal", "report.json", "{}", log.replace(r"\n", r"\\n"), 0, 1
    record = json.dumps({"path": LINUX + "/My Files/old.txt"})
    yield "877-equivalent", "record.json", record, record.replace("My ", "My%20"), 1, 1

    loc = LINUX + "/log"
    table = "|Path|State|\n|---|---|\n|" + loc + "|pending|\n"
    query = "https://example.invalid/?file=" + loc + "&state=pending"
    tab, spaced = table.replace("|", "\t"), table.replace("|", " | ")
    for tag, source in (("cell", table), ("query", query), ("tab", tab), ("space", spaced)):
        yield "878-" + tag, "notes.md", source, source.replace("pending", ""), 1, 1
        yield "878-path-" + tag, "notes.md", source, source.replace("log", "other"), 1, 1

    image = {"image.bin": b"\x00\x01"}
    trace = {"log.txt": LINUX + "/trace"}
    mixed = pack(**image, **trace)
    yield "879-sibling", "evidence.zip", pack(**image), mixed, 0, 1
    yield "879-drop", "evidence.zip", mixed, pack(**trace), 1, 1
    yield "879-text", "evidence.zip", pack(img="ok"), pack(img="ok", **trace), 0, 1
    yield "879-edit", "evidence.zip", mixed, pack(**image, **{"log.txt": loc}), 1, 1
    yield "879-move", "evidence.zip", mixed, pack(**image, renamed=loc), 1, 1
    yield "879-extra", "evidence.zip", mixed, pack(**image, **trace, other=loc), 1, 2

    # Only these two account/first-directory pairs are exempt. Replacing one
    # with another path for the same account must increase the count.
    for account, folder in (("runner", "work"), ("username", "repo")):
        for platform, root in zip(("linux", "mac", "win"), ROOTS, strict=True):
            sep = "\\" if root == WIN else "/"
            home = root.replace(ACCOUNT, account) + sep
            checkout = home + folder
            tag = f"exempt-{account}-{platform}"
            yield tag, "log", checkout + sep + "file", home + "notes", 0, 1
            yield tag + "-near", "log", checkout, checkout + "-private", 0, 1
            quoted = json.dumps(checkout)
            yield tag + "-json", "log", quoted, json.dumps(home + "docs"), 0, 1
        home = LINUX.replace(ACCOUNT, account)
        example = home + "/" + folder
        other = "repo" if folder == "work" else "work"
        yield f"exempt-{account}-swapped", "log", example, home + " " + home + "/" + other, 0, 2
        encoded = example.replace("/", "%2F")
        yield f"exempt-{account}-encoded", "log", encoded, example + ".bak", 0, 1
        yield f"exempt-{account}-mixed", "log", example, example + " " + MAC, 0, 1

    yield "relative", "links.md", "", f"[docs](.{LINUX}) [doc](..{LINUX}) src{LINUX}", 0, 0
    yield "remote", "links.md", "", f"https://example.invalid{MAC} -Ihttps://site{LINUX}", 0, 1
    yield "flags", "build.log", "", f"cc prefix-I{LINUX} src/-L{MAC} -Irel{LINUX}", 0, 2
    yield "file-uri", "log", "", "file://" + MAC + " file://localhost" + LINUX, 0, 2
    yield "cleanup", "log", loc + " " + MAC, loc + ".new", 2, 1
    yield "account", "log", loc, MAC.replace(ACCOUNT, "other"), 1, 1
    yield "repeat", "log", loc, loc + " " + loc, 1, 2
    yield "escaped", "log", loc, loc.replace("/", r"\/"), 1, 1
    yield "unicode", "log", loc, loc.replace("/", r"\u002f"), 1, 1
    yield "percent", "log", loc, loc.replace("/", "%2F"), 1, 1
    yield "one-layer", "log", "", loc.replace("/", "%252F"), 0, 0
    yield "mixed", "log", loc, loc + "\n" + MAC.replace("/", "%2F") + "\n" + log, 1, 3
    native = WIN.replace(ACCOUNT, "name")
    yield "mixed-win", "log", native, native + " " + loc.replace("/", "%2F"), 1, 2


def formats(path):
    return {
        "report.tsv": "path\t" + path + "\tpending\n",
        "record.yaml": "path: " + path,
        "notes.md": "read `" + path + "`",
        "report.json": json.dumps({"log": "read " + path}),
        "build.log": "read " + path,
        "script.py": 'print("read ' + path + '")',
    }


def review_cases():
    # Round 19, finding 1. Cleaning a log or editing an option can change a suffix.
    first = LINUX + "/run\n"
    both = json.dumps({"log": first + MAC + "/run\n"})
    yield "r1-remove", "report.json", both, json.dumps({"log": first}), 2, 1
    for platform, root in zip(("linux", "mac", "win"), ROOTS, strict=True):
        log = json.dumps({"log": root + "/run\npending"})
        yield "r1-status-" + platform, "report.json", log, log.replace("pending", "done"), 1, 1
    for ext in ("py", "yaml"):
        cmd = ('cmd = "' if ext == "py" else 'cmd: "') + LINUX + '/tool -a"'
        yield "r1-option-" + ext, "cmd." + ext, cmd, cmd.replace("-a", "-b"), 1, 1

    # Findings 2 and 3. A leaf change is neutral. Introducing a mounted prefix is not.
    for file, old in formats(MAC + "/My Files/old.tsv").items():
        yield "r2-" + file, file, old, old.replace("old.tsv", "new.tsv"), 1, 1
    for label, mount in (("wsl", "/mnt/c"), ("msys", "/c"), ("data", "/System/Volumes/Data")):
        for file, value in formats(mount + MAC + "/My Files/new.tsv").items():
            yield "r3-" + label + "-" + file, file, formats("relative")[file], value, 0, 1
    yield "r3-output", "build.log", "cc", "cc -o" + LINUX + "/build/result", 0, 1

    # Finding 4. Neither the markup nor a relative link adds a home prefix.
    yield "r4-code", "notes.md", MAC + "/run", "`" + MAC + "/run`", 1, 1
    yield "r4-link", "notes.md", "", "[docs](." + "/home/" + "docs/guide.md)", 0, 0

    # Round 20. Vary what immediately precedes a prefix.
    for tag, root in (("linux", LINUX), ("mac", MAC), ("wsl", "/mnt/c" + MAC)):
        default = "${DATA_DIR:-" + root + "/data}"
        yield "r20-shell-" + tag, "run.sh", "", 'data="' + default + '"', 0, 1
        yield "r20-compose-" + tag, "compose.yaml", "", '"' + default + ':/data:ro"', 0, 1
        plain = root + "/data"
        yield "r20-italic-" + tag, "notes.md", "", "_" + plain + "_", 0, 1
        yield "r20-strip-" + tag, "notes.md", "_" + plain + "_", plain, 1, 1
    for prefix, tail in (
        ("make -C", "/build all"),
        ("cmake -S", "/project -Bbuild"),
        ("pip install -r", "/requirements.txt"),
    ):
        joined = prefix + LINUX + tail
        yield "r20-add-" + prefix[-1], "build.log", "", joined, 0, 1
        yield "r20-space-" + prefix[-1], "build.log", joined, prefix + " " + LINUX + tail, 1, 1
    yield "r20-route", "client.py", "", 'client.get("/users/me")', 0, 0
    yield "r20-backslash", "run.log", "", "prefix" + WIN[2:], 0, 1
    yield "r20-web", "site.md", "", "https://127.0.0.1" + LINUX, 0, 0
    yield "r20-word", "log", "", "ab" + LINUX, 0, 0


CASES = [*examples(), *review_cases()]


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_both_directions(tmp_path, case):
    tag, name, before, after, old, new = case
    git(tmp_path, "init", "-q")
    git(tmp_path, "commit", "--allow-empty", "-qm", "empty")
    commit(tmp_path, name, before)
    commit(tmp_path, name, after)
    forward = compare(tmp_path, "HEAD^", "HEAD", int(new > old))
    reverse = compare(tmp_path, "HEAD", "HEAD^", int(old > new))
    if new != old:
        assert f"home prefixes {min(old, new)} -> {max(old, new)}".encode() in forward + reverse
    else:
        # Both examples must also give the expected result against an empty base.
        compare(tmp_path, "HEAD^^", "HEAD^", int(old > 0))
        compare(tmp_path, "HEAD^^", "HEAD", int(new > 0))
    if tag.startswith("879-") and tag != "879-text":
        assert b"not inspected" in forward and b"not inspected" in reverse


@pytest.mark.parametrize("edit", ["same", "leaf", "extra"])
def test_renames(tmp_path, edit):
    git(tmp_path, "init", "-q")
    body = "unchanged\n" * 20 + MAC + "/old"
    commit(tmp_path, "receipt", body)
    git(tmp_path, "mv", "receipt", "moved")
    if edit == "leaf":
        body = body.replace("old", "new")
    if edit == "extra":
        body += "\n" + MAC
    commit(tmp_path, "moved", body)
    compare(tmp_path, "HEAD^", "HEAD", int(edit == "extra"))
    compare(tmp_path, "HEAD", "HEAD^", 0)


def test_unreadable_zip_baseline(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "evidence.zip", pack(log=b"\0"))
    commit(tmp_path, "evidence.zip", pack(log=MAC))
    for base, head in (("HEAD^", "HEAD"), ("HEAD", "HEAD^")):
        assert b"not inspected" in compare(tmp_path, base, head, 0)


def test_worktree_and_per_file_counts(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "a", LINUX)
    commit(tmp_path, "b", "clean")
    (tmp_path / "a").write_text("clean")
    (tmp_path / "b").write_text(MAC)
    (tmp_path / "new").write_text(WIN)
    out = check(tmp_path, 1, "--base", "HEAD")
    assert b'"a"' not in out and b'"b"' in out and b'"new"' in out
    check(tmp_path, 2, "--base", "missing")


def test_manual_run_and_workflow(tmp_path):
    workflow = CHECK.parents[1] / ".github/workflows/tests.yaml"
    document = yaml.safe_load(workflow.read_text())
    base = document["env"]["RECORD_REVIEW_BASE"]
    assert "github.event.pull_request.base.sha" in base
    assert "github.event.merge_group.base_sha" in base
    assert "github.event.before" in base and "workflow_dispatch" in base
    steps = document["jobs"]["changed-python-quality"]["steps"]
    command = 'check_private_paths.py --base "$RECORD_REVIEW_BASE" --head HEAD'
    assert any(command in step.get("run", "") for step in steps)
    git(tmp_path, "init", "-q")
    commit(tmp_path, "receipt", MAC)
    assert b"checked nothing" in check(tmp_path, 0).lower()
    assert b"checked nothing" in compare(tmp_path, "HEAD", "HEAD", 0).lower()


def increase(name, before=0, after=1, *, linux=0, windows=0):
    platforms = f"Linux={linux} macOS={after - linux - windows} Windows={windows}"
    return f'"{name}" home prefixes {before} -> {after} ({platforms})\n'.encode()


def check_addition(repo, body, expected):
    git(repo, "init", "-q")
    git(repo, "commit", "--allow-empty", "-qm", "empty")
    (repo / "trace").write_text(body)
    assert check(repo, int(bool(expected)), "--base", "HEAD") == expected
    commit(repo, "trace", body)
    assert compare(repo, "HEAD^", "HEAD", int(bool(expected))) == expected


@pytest.mark.parametrize("style", ["native", "escaped", "encoded", "forward", "case", "ordinary"])
def test_windows_profile_forms(tmp_path, style):
    native = WIN + r"\work\check"
    data = {
        "native": native,
        "escaped": json.dumps({"path": native}),
        "encoded": native.replace("\\", "%5C").replace(":", "%3A"),
        "forward": native.replace("\\", "/"),
        "case": native.replace("Users", "uSeRs"),
        "ordinary": native.replace("Users", "Programs"),
    }
    expected = b"" if style == "ordinary" else increase("trace", windows=1)
    check_addition(tmp_path, data[style], expected)


@pytest.mark.parametrize("root", ["Users", "USERS", "users", "uSeRs"])
@pytest.mark.parametrize("sep", ["/", "\\", "\\\\"])
def test_drive_selects_windows_once(root, sep):
    path = "q:" + sep.join(["", root, ACCOUNT, "trace"])
    encoded = quote(path, safe="")
    for form in (path, json.dumps(path), encoded, json.dumps(encoded).replace("%", r"\u0025")):
        assert counts(form.encode()) == {"Windows": 1}
    assert counts((path + "\n" + MAC).encode()) == {"Windows": 1, "macOS": 1}


def test_windows_serialization_change_is_not_a_new_locator(tmp_path):
    git(tmp_path, "init", "-q")
    value = "Q:" + MAC + "/old"
    commit(tmp_path, "trace", value)
    for sep in ("\\\\", "\\"):
        (tmp_path / "trace").write_text(value.replace("/", sep).replace("old", "new"))
        assert not check(tmp_path, 0, "--base", "HEAD")


def test_platform_totals_in_zip(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "trace.zip", pack(old=MAC))
    commit(tmp_path, "trace.zip", pack(old=MAC, windows=WIN, linux=LINUX))
    assert compare(tmp_path, "HEAD^", "HEAD", 1) == increase("trace.zip", 1, 3, linux=1, windows=1)


@pytest.mark.parametrize("root,total", [("home", 4), ("Users", 7)])
def test_local_links_are_independent_of_site_files(tmp_path, root, total):
    folder = tmp_path / root / ACCOUNT
    folder.mkdir(parents=True)
    (folder / "index.html").write_text("page")
    route = "/" + root + "/" + ACCOUNT + "/"
    body = "\n".join(
        [
            f"[page]({route})",
            f'<a href="{route}index.html">file</a>',
            "." + route,
            ".." + route,
            "../../.." + route,
            f"[local](file:///var/..{route}file)",
            f'<a href="file:///var/%2e%2e{route}file">file</a>',
        ]
    )
    # Absolute links count with or without a matching page. Only Users counts in relative links.
    check_addition(
        tmp_path, body, increase("trace", 0, total, linux=total if root == "home" else 0)
    )


@pytest.mark.parametrize("authority", ["file:", "file://", "file://localhost"])
def test_local_uri_prefix_boundaries(authority):
    for prefix in ("", "/var/..", "/var/%2e%2e"):
        assert counts((authority + prefix + LINUX).encode()) == {"Linux": 1}
    for prefix in ("/var/sub/..", "/var/sub/%2e%2e"):
        assert not counts((authority + prefix + LINUX).encode())
    assert counts((authority + MAC).encode()) == {"macOS": 1}
    assert counts((authority + MIXED).encode()) == {"macOS": 1}


def test_localhost_file_authority_matches_empty_authority(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "trace", "file://" + MAC + "/old")
    (tmp_path / "trace").write_text("file://localhost" + MAC + "/old")
    assert not check(tmp_path, 0, "--base", "HEAD")
    (tmp_path / "trace").write_text("file://localhost" + MAC + "/new\nfile://localhost" + LINUX)
    assert check(tmp_path, 1, "--base", "HEAD") == increase("trace", 1, 2, linux=1)


@pytest.mark.parametrize(
    "link",
    [
        f"[log](file:///var/..{LINUX}/local.log)",
        f'<a href="file:///var/..{LINUX}/local.log">log</a>',
        f"[log](file:///var/%2e%2e{LINUX}/local.log)",
        f'<a href="file:///var/%2e%2e{LINUX}/local.log">log</a>',
    ],
)
def test_absolute_file_link(tmp_path, link):
    check_addition(tmp_path, link, increase("trace", linux=1))


@pytest.mark.parametrize(
    "value",
    [
        MAC.lower(),
        MAC.upper(),
        MIXED + "/Documents/report",
        json.dumps({"location": MIXED + "/file"}),
        "file://" + MIXED,
        "file://localhost" + MIXED,
        "https://example.invalid/page?location=" + MIXED,
        "-I" + MIXED + "/include",
        "/".join(["", "users", str(7 * 10007), "Documents", "run.txt"]),
    ],
)
def test_macos_local_roots(value):
    assert counts(value.encode()) == {"macOS": 1}


@pytest.mark.parametrize(
    "value",
    [
        "https://example.invalid" + MIXED + "/route",
        "GET " + MAC.lower() + " HTTP/1.1",
        "https://example.invalid" + MAC.lower() + "/profile",
        "/" + "users/me",
        "../docs" + MAC.lower() + "/readme.md",
    ],
)
def test_public_routes_and_documentation(value):
    assert not counts(value.encode())


def test_users_case_variants_count_once_in_both_modes(tmp_path):
    check_addition(tmp_path, MIXED + "/Data\n" + MAC.lower() + "/Data", increase("trace", 0, 2))
    (tmp_path / "trace").write_text(MAC.upper() + "/Data\n" + MAC + "/data")
    assert not check(tmp_path, 0, "--base", "HEAD")


def test_macos_root_spelling_decides_even_inside_web_requests():
    lower = MAC.lower()
    upper = MAC.upper()
    public = "https://example.invalid" + lower
    assert counts(("file://" + lower).encode()) == {"macOS": 1}
    assert counts((public + "," + upper).encode()) == {"macOS": 1}
    assert counts((public + "?path=" + upper.replace("/", "%2F")).encode()) == {"macOS": 1}
    assert counts(("https://example.invalid" + upper).encode()) == {"macOS": 1}
    assert counts(" ".join([lower, MAC, MIXED, upper]).encode()) == {"macOS": 4}
