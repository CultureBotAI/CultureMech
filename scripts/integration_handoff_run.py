#!/usr/bin/env python3
"""Capture an explicitly selected integration-handoff command (2026-11-19).

Purpose: retain actual command evidence for CultureMech issue #687.
Inputs: an argv vector, working directory, optional environment overrides and
read-only file pins. The caller remains responsible for command authorization.
Outputs: a new exclusive run directory with request/receipt JSON and unchanged
stdout/stderr bytes. Never invokes a shell or installs dependencies itself.
This runner records execution evidence; it does not attest scientific approval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def fingerprint(path: Path) -> dict:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
            size += len(block)
    return {"path": str(path.resolve()), "sha256": digest.hexdigest(), "bytes": size}


def executable_snapshot(path: Path | None) -> tuple[dict | None, dict | None]:
    """Keep the selected directory entry separate from its resolved target."""
    if path is None:
        return None, None
    entry = path.lstat()
    resolved = path.resolve(strict=True)
    target = resolved.stat()
    if not stat.S_ISREG(target.st_mode):
        raise OSError("executable target is not a regular file")
    return fingerprint(resolved), {
        "path": str(path),
        "entry": [entry.st_dev, entry.st_ino],
        "target": [target.st_dev, target.st_ino],
    }


def write_json(path: Path, value: dict) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--cwd", required=True, type=Path)
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--pin", action="append", default=[], type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("provide an executable and arguments after --")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.label):
        parser.error("label must contain only letters, digits, underscore, dot or dash")
    cwd = args.cwd.resolve(strict=True)
    if not cwd.is_dir():
        parser.error("cwd must be a directory")
    overrides = {}
    for item in args.env:
        name, separator, value = item.partition("=")
        if not separator or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            parser.error("environment overrides must be NAME=VALUE")
        overrides[name] = value
    environment = os.environ.copy()
    environment.update(overrides)
    pins = [fingerprint(path.resolve(strict=True)) for path in args.pin]
    root = args.output_dir.resolve()
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_dir = root / f"{stamp}-{args.label}"
    run_dir.mkdir()  # Exclusive reservation: an existing attempt is never overwritten.
    executable = command[0]
    explicit = os.sep in executable
    # Joining an empty name or "." can turn a PATH entry itself into the command.
    # Check the original spelling before joining either kind of path.
    if os.path.basename(executable) in ("", ".", ".."):
        executable_path = None
    elif explicit:
        executable_path = cwd / executable
    else:
        # Keep resolved directories intact even when cwd contains the PATH separator.
        executable_path = None
        for entry in os.get_exec_path(environment):
            located = shutil.which(str(cwd / entry / executable))
            if located is not None:
                executable_path = Path(located)
                break
    requested, identity = executable_snapshot(executable_path)
    request = {
        "schema_version": 1,
        "context": "CultureBotAI/CultureMech#687",
        "argv": command,
        "cwd": str(cwd),
        "environment_overrides": overrides,
        "environment_scope": "Only explicit overrides are recorded; inherited values are omitted.",
        "runner": fingerprint(Path(__file__).resolve()),
        "executable": requested,
        "executable_identity": identity,
        "input_pins_before": pins,
        "prepared_at": utc_now(),
    }
    write_json(run_dir / "request.json", request)
    stdout_path = run_dir / "stdout.log"
    stderr_path = run_dir / "stderr.log"
    started = utc_now()
    tick = time.monotonic()
    child_returncode = None
    launch_error = None
    interrupted = False
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        try:
            if executable_path is None:
                if explicit:
                    raise NotADirectoryError("directory-only executable spelling")
                raise FileNotFoundError(f"executable not found on PATH: {executable}")
            # Keep argv and the selected symlink spelling. A second PATH search
            # could skip this file when its interpreter is missing.
            result = subprocess.run(
                command,
                executable=executable if explicit else executable_path,
                cwd=cwd,
                env=environment,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )
            child_returncode = returncode = result.returncode
        except OSError as exc:
            launch_error = f"{type(exc).__name__}: {exc}"
            returncode = 127
        except KeyboardInterrupt:
            interrupted = True
            returncode = 130
    after = identity_after = verification_error = None
    try:
        after, identity_after = executable_snapshot(executable_path)
        if (after, identity_after) != (requested, identity):
            verification_error = "selected executable changed between checks"
    except (OSError, RuntimeError) as exc:
        verification_error = f"executable recheck failed: {exc}"
    if verification_error and returncode == 0:
        returncode = 1
    receipt = {
        **request,
        "started_at": started,
        "finished_at": utc_now(),
        "elapsed_seconds": time.monotonic() - tick,
        "returncode": returncode,
        "child_returncode": child_returncode,
        "executable_after": after,
        "executable_identity_after": identity_after,
        "verification_error": verification_error,
        "launch_error": launch_error,
        "interrupted": interrupted,
        "request": fingerprint(run_dir / "request.json"),
        "stdout": fingerprint(stdout_path),
        "stderr": fingerprint(stderr_path),
    }
    receipt_path = run_dir / "receipt.json"
    write_json(receipt_path, receipt)
    print(json.dumps({"receipt": fingerprint(receipt_path), "returncode": returncode}))
    return returncode if returncode >= 0 else 128 - returncode


if __name__ == "__main__":
    raise SystemExit(main())
