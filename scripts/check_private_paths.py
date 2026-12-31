"""Fail when a changed file gains home directory prefixes.

Compare a Git base with --head or the worktree, including nonignored new files.
Ignore only the runner/work and username/repo checkouts under home prefixes.
Same-count replacements, nested escapes and unreadable content can hide paths.
A dot or two letters before /home also hide it, including multi-letter options.
Users is case-sensitive and can count inside relative paths or web addresses.
Adapted from CultureBotAI/PathwayMech fa29962a6 and 8ba586d69.
See check_private_paths.LICENSE for redistribution terms.
"""

import argparse
import io
import json
import lzma
import os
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
ACCOUNT = rb"(?=[.-]*[\w\x80-\xff])"
USERS = re.compile(rb"[\\/]Users[\\/]+" + ACCOUNT)
HOME = re.compile(rb"(?<![A-Za-z]{2})(?<!\.)/home/" + ACCOUNT)
WEB = re.compile(rb"""(?i:https?://)[^\s"'<>?,;|#()]+""")
# A partly escaped separator must also exempt the raw prefix. A Unicode escape
# for a suffix (for example, a dot) does not start a new directory.
SEP = rb"(?:/|\\(?!u[\da-fA-F]{4})|(?:%|\\u00)(?:2[fF]|5[cC]))"
CHECKOUT = re.compile(
    rb"""(?P<opening>["'](?:[A-Za-z]:\\?|file://)?)?"""
    rb"(?:/home/|[\\/]Users[\\/]+)"
    rb"(?:runner" + SEP + rb"+work|username" + SEP + rb"+repo)"
    rb"""(?=$|["'?\x00]|""" + SEP + rb"""|(?P<delimiter>[\s<>,;:|()\[\]{}]))"""
)
# Preserve a native separator before an account starting with a JSON escape letter.
ESCAPE = re.compile(rb'(?:%[\da-fA-F]{2})+|\\["\\/]|(?<![\\/]Users)\\(?:[bfnrt]|u[\da-fA-F]{4})')


def decode(match):
    if match[0].startswith(b"%"):
        return unquote_to_bytes(match[0])
    return json.loads(b'"' + match[0] + b'"').encode("utf-8", "surrogatepass")


def without_checkouts(data):
    if b"runner" not in data and b"username" not in data:
        return data

    def mask(match):
        # In a quoted path, a space or comma can belong to the directory name.
        if match["opening"] and match["delimiter"]:
            return match[0]
        return (match["opening"] or b"") + b"checkout"

    return CHECKOUT.sub(mask, data)


def count(data):
    def prefixes(text):
        total = sum(1 for _ in USERS.finditer(text)) if b"Users" in text else 0
        if b"/home/" in text:
            total += sum(1 for _ in HOME.finditer(WEB.sub(b" ", text)))
        return total

    # Mask native paths before JSON decoding can turn the Windows \repo into a CR.
    data = without_checkouts(data)
    raw = prefixes(data)
    if b"%" not in data and b"\\" not in data:
        return raw
    # A single pass never reinterprets its own output. Avoid counting plain text twice.
    return max(raw, prefixes(without_checkouts(ESCAPE.sub(decode, data))))


def inspect(data):
    """Return counts by readable part. None indicates an unknown baseline."""
    if data is None or len(data) > STORED:
        return {None: None}
    if not data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return {None: None if b"\0" in data else count(data)}

    remaining = EXPANDED
    occurrences = Counter()
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            parts = {None: count(archive.comment)}
            for member in archive.infolist():
                parts[None] += count(member.filename.encode()) + count(member.comment)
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
                    parts[key] = count(body)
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
            previous = sum(before.get(k, 0) for k in keys)
            current = sum(after.get(k, 0) for k in keys)
            if current > previous:
                print(label, f"home prefixes {previous} -> {current}")
                failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Check the base, head, Git version and repository root.", file=sys.stderr)
        sys.exit(2)
