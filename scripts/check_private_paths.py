"""Check changed files for added home paths relative to a trusted Git commit.

Adapted from CultureBotAI/PathwayMech fa29962a62604bf8bf617cfaf8c02f113255116c.
See check_private_paths.LICENSE for redistribution terms.

Run from the repository root. With no --head, include nonignored untracked files.
Exit 1 for additions, 2 for Git errors. Uninspectable files produce warnings.
A future site page under home/ would need its own explicit exception.
"""

import argparse
import gzip
import io
import json
import lzma
import os
import re
import subprocess
import sys
import urllib.parse
import zipfile
import zlib
from collections import Counter
from pathlib import Path

STORED = 64 * 1024 * 1024  # accommodate large plain exports
EXPANDED = 8 * 1024 * 1024  # cumulative per compressed file
READ_ERRORS = (
    OSError,
    EOFError,
    ValueError,
    RuntimeError,
    zipfile.BadZipFile,
    zlib.error,
    lzma.LZMAError,
)
HOME = re.compile(
    r"(?:(?<![\w-])|(?<=(?i:file://localhost)))"
    r"""(?:(?P<drive>[A-Za-z]:)[\\/]+(?i:Users)[\\/]+|/(?P<root>Users|home)/)"""
    r"""(?P<account>[\w.-](?:[\w.-]|[^\x00-\x7f\s])*)"""
    r"""(?(drive)(?:[\\/][^\s"'<>,;:()\[\]{}]*)?|(?:/[^\s"'<>\\?,;:()\[\]{}]*)?)"""
)
EXAMPLES = {"user", "username", "example", "your_user", "shared", "public"}
UNSUPPORTED = re.compile(r"\.(part(-?\d+)?|z\d\d|zip\.\d+|tar|tgz|bz2|xz|zst|7z|rar|pdf)$", re.I)


def decode_escape(match):
    # Leave doubled backslashes intact. Decode adjacent escapes together for surrogate pairs.
    if match[0] == rb"\\":
        return match[0]
    return json.loads(b'"' + match[0] + b'"').encode("utf-8", "surrogatepass")


def paths(data):
    decoded = matches(data, True)
    if b"\\u" not in data and b"%" not in data:
        return decoded
    # Only Windows uses a backslash separator that can start a Unicode escape.
    # For POSIX, the raw match may be a truncated prefix of the decoded path.
    native_windows = (item for item in matches(data, False) if item[0] == "Windows")
    return (Counter(decoded) | Counter(native_windows)).elements()


def matches(data, decode):
    for _ in range(3):
        if b"%" not in data and b"\\/" not in data and b"\\u" not in data:
            break
        data = urllib.parse.unquote_to_bytes(data).replace(b"\\/", b"/")
        if decode and b"\\u" in data:
            data = re.sub(rb"\\\\|(?:\\u[\da-fA-F]{4})+", decode_escape, data)
    if b"/home/" not in data and b"users" not in data.lower():
        return
    # Omit the remote route only. Query values and neighbouring table
    # fields can carry independent local locators, even without spaces.
    data = re.sub(rb"""(?i)\b(?:https?|ftp|s3)://[^\s<>"'?,;|#()]+""", b" ", data)
    # Decode after unescaping. Surrogate escapes keep malformed bytes distinct
    # without dropping valid profiles elsewhere in the same file.
    text = data.decode("utf-8", errors="surrogateescape")
    for match in HOME.finditer(text):
        account = match["account"]
        if not account.strip(".") or account == "runner" or account.lower() in EXAMPLES:
            continue
        if match["drive"]:
            # A JSON-escaped backslash and either native separator identify the same path.
            yield "Windows", re.sub(r"[\\/]+", "/", match[0])
        else:
            yield "macOS" if match["root"] == "Users" else "Linux", match[0]


def kind(name, data):
    if UNSUPPORTED.search(name) or data[257:262] == b"ustar":
        return "unknown"
    if data.startswith(b"\x1f\x8b") or name.lower().endswith(".gz"):
        return "gzip"
    if data.startswith((b"PK\x03\x04", b"PK\x05\x06")) or name.lower().endswith(".zip"):
        return "zip"
    return "unknown" if b"\0" in data else "text"


def inspect(name, data):
    found = Counter()
    if data is None or len(data) > STORED:
        return found, True
    format_ = kind(name, data)
    try:
        if format_ == "text":
            found.update(paths(data))
            return found, False
        if format_ == "gzip":
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
                body = stream.read(EXPANDED + 1)
            if len(body) <= EXPANDED and kind("", body) == "text":
                return Counter(paths(body)), False
        if format_ == "zip":
            remaining, skipped = EXPANDED, False
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                found.update(paths(archive.comment))
                for member in archive.infolist():
                    found.update(paths(member.filename.encode()))
                    found.update(paths(member.comment))
                    if member.file_size > remaining or member.flag_bits & 1:
                        skipped = True
                        continue
                    remaining -= member.file_size
                    try:
                        body = archive.read(member)
                    except READ_ERRORS:
                        skipped = True
                        continue
                    if kind(member.filename, body) != "text":
                        skipped = True
                    else:
                        found.update(paths(body))
            return found, skipped
    except READ_ERRORS:
        pass
    return found, True


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def revision(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def changes(base, head):
    refs = [revision(base)] + ([revision(head)] if head is not None else [])
    raw = git(
        "diff", "--raw", "-z", "--no-abbrev", "--find-renames", "--diff-filter=AMTR", *refs, "--"
    )
    entries = iter(raw.split(b"\0")[:-1])
    for line in entries:
        _, _, old, new, status = line.split()
        source = os.fsdecode(next(entries))
        name = os.fsdecode(next(entries)) if status.startswith(b"R") else source
        if status != b"R100":
            yield name, source, None if status == b"A" else old, new if head is not None else None
    if head is None:
        for name in git("ls-files", "-z", "--others", "--exclude-standard").split(b"\0")[:-1]:
            yield os.fsdecode(name), "", None, None


def blob(process, oid):
    # Ask for size before requesting contents, using one Git process for large diffs.
    for command in (b"info ", b"contents "):
        process.stdin.write(command + oid + b"\n")
        process.stdin.flush()
        header = process.stdout.readline().split()
        if len(header) != 3:
            raise ValueError
        if header[1] != b"blob" or int(header[2]) > STORED:
            return None
    body = process.stdout.read(int(header[2]))
    if process.stdout.read(1) != b"\n":
        raise OSError
    return body


def working_file(name):
    path = Path(name)
    try:
        if path.is_symlink():
            return os.fsencode(os.readlink(path))
        if path.is_file() and path.stat().st_size <= STORED:
            with path.open("rb") as f:
                return f.read(STORED + 1)
    except OSError:
        pass
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head")
    args = parser.parse_args()
    failed = False
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError
    with subprocess.Popen(
        ["git", "cat-file", "--batch-command"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as process:
        for name, source, old, new in changes(args.base, args.head):
            data = working_file(name) if new is None else blob(process, new)
            after, skipped = inspect(name, data)
            before, incomplete = inspect(source, blob(process, old)) if old else (Counter(), False)
            label = json.dumps(name)
            if skipped or incomplete:
                print(label, "not inspected")
            if incomplete:  # Cannot tell which current paths were already present.
                continue
            counts = Counter()
            for (platform, _), count in (after - before).items():
                counts[platform] += count
            if counts:
                print(label, *(f"{key}={value}" for key, value in sorted(counts.items())))
                failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Check the base, head, Git version and repository root.", file=sys.stderr)
        sys.exit(2)
