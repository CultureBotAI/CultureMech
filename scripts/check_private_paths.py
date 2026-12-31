"""Fail when a changed file gains home directory prefixes.

Compare a Git base with --head or the worktree, including nonignored new files.
Count occurrences, irrespective of account, filename or enclosing syntax.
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
import zipfile
import zlib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote_to_bytes

STORED = 64 * 1024 * 1024
EXPANDED = 8 * 1024 * 1024
# A token boundary excludes dot-relative links and ordinary relative subdirectories.
# Stop as soon as we see the start of an account. No suffix is part of the key.
PREFIX = re.compile(
    rb"""(?<![\w./\\-])(?:-[ILFBo]|-isystem|-iquote|-idirafter|-include|-imacros|/I)?"""
    rb"(?i:file://(?:localhost)?)?"
    rb"(?:(?:[A-Za-z]:|/(?:mnt/)?[A-Za-z]|/System/Volumes/Data)?[\\/]+(?i:Users)[\\/]+|/home/)"
    rb"(?=[.-]*[\w\x80-\xff])"
)
# A native separator before an account such as "name" is not a JSON newline.
ESCAPE = re.compile(
    rb'(?:%[\da-fA-F]{2})+|\\["\\/]|(?<!(?i:[\\/]users))\\(?:[bfnrt]|u[\da-fA-F]{4})'
)


def decode(match):
    if match[0].startswith(b"%"):
        return unquote_to_bytes(match[0])
    return json.loads(b'"' + match[0] + b'"').encode("utf-8", "surrogatepass")


def count(data):
    def prefixes(text):
        if b"/home/" not in text and b"users" not in text.lower():
            return 0
        return sum(1 for _ in PREFIX.finditer(text))

    raw = prefixes(data)
    if b"%" not in data and b"\\" not in data:
        return raw
    # A single pass never reinterprets its own output. Avoid counting plain text twice.
    return max(raw, prefixes(ESCAPE.sub(decode, data)))


def inspect(data):
    """Return counts by readable part. None indicates an unknown baseline."""
    if data is None or len(data) > STORED:
        return {None: None}
    if not data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return {None: None if b"\0" in data else count(data)}

    remaining = EXPANDED
    occurrences = Counter()
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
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
                except (
                    OSError,
                    EOFError,
                    RuntimeError,
                    ValueError,
                    zipfile.BadZipFile,
                    zlib.error,
                    lzma.LZMAError,
                ):
                    continue
                if b"\0" not in body:
                    parts[key] = count(body)
            return parts
    except (zipfile.BadZipFile, ValueError):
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
            if None in before.values() or None in after.values():
                print(label, "not inspected in full")
            if before.get(None, 0) is None or after.get(None, 0) is None:
                continue
            # Only compare readable entries with known baselines, then sum per file.
            keys = {
                k
                for k in before.keys() | after.keys()
                if before.get(k, 0) is not None and after.get(k, 0) is not None
            }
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
