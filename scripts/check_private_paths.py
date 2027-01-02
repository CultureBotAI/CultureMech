"""Fail when a changed file gains home directory prefixes.

Compare a Git base with --head or the worktree, including nonignored new files.
Ignore only the runner/work and username/repo checkouts under home prefixes.
Same-count replacements, nested escapes and unreadable content can hide paths.
So can an exempt checkout with an escaped slash after the account (%2F, \\u002f).
Resolve dot segments in absolute file URIs. Users is case-insensitive.
Drive paths and Users or USERS also count in web links and relative references.
For other spellings and Linux, ignore web routes and paths after a dot or two
letters. This can miss multi-letter options.
Report totals by platform at head. Decode percent and JSON escapes in one pass.
Adapted from CultureBotAI/PathwayMech.
See check_private_paths.LICENSE for redistribution terms.
"""

import argparse
import io
import json
import lzma
import os
import posixpath
import re
import subprocess
import sys
import zlib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote_to_bytes
from zipfile import BadZipFile, ZipFile

STORED = 64 * 1024 * 1024
EXPANDED = 8 * 1024 * 1024
ZIP_ERRORS = (OSError, EOFError, RuntimeError, ValueError, BadZipFile, zlib.error, lzma.LZMAError)
# These two are not people. Decoding can turn the \r of a Windows \repo into a CR.
CHECKOUT = rb"(?!(?:runner[\\/]+work|username(?:[\\/]+r|\r)epo)(?![\w-]|\.\w))"
ACCOUNT = CHECKOUT + rb"(?=[.-]*[\w\x80-\xff])"
# Match the drive first so its profile cannot also count as a macOS prefix.
USERS = re.compile(
    rb"(?:(?P<Windows>(?<![A-Za-z])[A-Za-z]:[\\/]+(?i:Users))|"
    rb"(?P<macOS>[\\/](?:Users|USERS)))[\\/]+" + ACCOUNT
)
# The remaining spellings are also common web routes and documentation paths.
LOCAL = re.compile(
    rb"(?<![A-Za-z]{2})(?<!\.)"
    rb"(?:(?P<Linux>/home/)|"
    rb"(?P<macOS>[\\/](?i:users)[\\/]+))" + ACCOUNT
)
WEB = re.compile(
    rb"""(?:(?i:https?://)|(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /)[^\s"'<>?,;|#()]+"""
    rb"""|/users[/]me(?![\w./-])"""
)
FILE_URI = re.compile(rb"""(?i:\bfile:)(?://[^/\s"'<>]*)?(/[^\s"'<>?,;|#()]*)""")


def local_path(match):
    # Apply the relative-documentation rule only outside absolute file URIs.
    path = posixpath.normpath(match[1])
    if path.lower().startswith(b"/users/"):
        return b" /Users/" + path[len(b"/users/") :]
    return b" " + path if path.startswith(b"/home/") or USERS.search(path) else b" "


# Preserve a native separator before an account starting with a JSON escape letter.
ESCAPE = re.compile(
    rb"(?:%[\da-fA-F]{2})+|\\u0025([\da-fA-F]{2})|"
    rb'\\["\\/]|\\(?<![\\/](?i:Users)\\)(?:[bfnrt]|u[\da-fA-F]{4})'
)


def decode(match):
    if match[1]:
        return bytes([int(match[1], 16)])
    if match[0].startswith(b"%"):
        return unquote_to_bytes(match[0])
    return json.loads(b'"' + match[0] + b'"').encode("utf-8", "surrogatepass")


def has_users(lower):
    return b"/users" in lower or b"\\users" in lower


def counts(data):
    def prefixes(text):
        # Skip the lowercase copy for large tables without either possible root.
        if b"u" not in text and b"U" not in text and b"/home/" not in text:
            return Counter()
        lower = text.lower()
        users = has_users(lower)
        if not users and b"/home/" not in text:
            return Counter()
        if b"file:" in lower:
            text = FILE_URI.sub(local_path, text)
        found = Counter()

        def take_profile(match):
            found[match.lastgroup] += 1
            return b" "

        # Count unambiguous profiles once before masking public routes.
        if users:
            text = USERS.sub(take_profile, text)
        if b"/home/" in text or (users and has_users(text.lower())):
            found.update(m.lastgroup for m in LOCAL.finditer(WEB.sub(b" ", text)))
        return found

    raw = prefixes(data)
    if b"%" not in data and b"\\" not in data:
        return raw
    # A single pass never reinterprets its own output. Avoid counting plain text twice.
    return max(prefixes(ESCAPE.sub(decode, data)), raw, key=Counter.total)


def inspect(data):
    """Return counts by readable part. None indicates an unknown baseline."""
    if data is None or len(data) > STORED:
        return {None: None}
    if not data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return {None: None if b"\0" in data else counts(data)}

    remaining = EXPANDED
    occurrences = Counter()
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            parts = {None: counts(archive.comment)}
            for member in archive.infolist():
                parts[None] += counts(member.filename.encode()) + counts(member.comment)
                key = (member.filename, occurrences[member.filename])
                occurrences[member.filename] += 1
                parts[key] = None
                if member.file_size > remaining or member.flag_bits & 1:
                    continue
                remaining -= member.file_size
                try:
                    body = archive.read(member)
                except ZIP_ERRORS:
                    continue
                if b"\0" not in body:
                    parts[key] = counts(body)
            return parts
    except (BadZipFile, ValueError):
        return {None: None}


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def revision(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def changes(base, head):
    refs = [revision(base)] + ([revision(head)] if head is not None else [])
    if head is not None and refs[0] == refs[1]:
        print("Base and head are identical. Checked nothing.")
        return
    raw = git(
        "diff", "--raw", "-z", "--no-abbrev", "--find-renames", "--diff-filter=AMTR", *refs, "--"
    )
    entries = iter(raw.split(b"\0")[:-1])
    for line in entries:
        _, _, old, new, status = line.split()
        source = os.fsdecode(next(entries))
        name = os.fsdecode(next(entries)) if status.startswith(b"R") else source
        if status != b"R100":
            yield name, None if status == b"A" else old, new if head is not None else None
    if head is None:
        for name in git("ls-files", "-z", "--others", "--exclude-standard").split(b"\0")[:-1]:
            yield os.fsdecode(name), None, None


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
    parser.add_argument("--base")
    parser.add_argument("--head")
    args = parser.parse_args()
    if not args.base:
        print("No comparison base supplied. Checked nothing.")
        return 0
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError
    failed = False
    with subprocess.Popen(
        ["git", "cat-file", "--batch-command"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as process:
        for name, old, new in changes(args.base, args.head):
            before = inspect(blob(process, old)) if old else {}
            after = inspect(working_file(name) if new is None else blob(process, new))
            label = json.dumps(name)
            skipped = {k for parts in (before, after) for k in parts if parts[k] is None}
            if skipped:
                print(label, "not inspected in full")
            if None in skipped:  # The entire file is unreadable on one side.
                continue
            keys = (before.keys() | after.keys()) - skipped
            previous = sum(before[k].total() for k in keys if k in before)
            current = Counter()
            for key in keys & after.keys():
                current.update(after[key])
            if current.total() > previous:
                detail = " ".join(f"{p}={current[p]}" for p in ("Linux", "macOS", "Windows"))
                print(label, f"home prefixes {previous} -> {current.total()} ({detail})")
                failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Check the base, head, Git version and repository root.", file=sys.stderr)
        sys.exit(2)
