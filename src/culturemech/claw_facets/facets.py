"""Shared display and matching of a Mech's precomputed record-content assessments."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterable, Mapping
from html import escape
from pathlib import Path

# The ASCII codes travel in a compact index. The displayed minus is a minus sign.
STATES = {
    "+": ("present", "+", "Recorded"),
    "-": ("missing", "−", "Not recorded"),
    "?": ("unassessed", "?", "Not assessed"),
    "/": ("inapplicable", "/", "Inapplicable"),
}
_CODES = {name: code for code, (name, _, _) in STATES.items()}
_KEY = re.compile(r"[a-z][a-z0-9-]*")


class Facets:
    """An ordered v1 feature profile, shared by the cards and filter controls."""

    def __init__(self, profile: Mapping):
        if type(profile.get("version")) is not int or profile["version"] != 1:
            raise ValueError("expected a version 1 record-content profile")
        features = profile.get("features")
        if not isinstance(features, list) or not features:
            raise ValueError("record-content features must be a nonempty list")
        self._features = {}
        shorts = set()
        for feature in features:
            if not isinstance(feature, Mapping):
                raise ValueError("expected a feature object")
            key, short, label = (feature.get(field) for field in ("key", "short", "label"))
            if not isinstance(key, str) or not _KEY.fullmatch(key) or key in self._features:
                raise ValueError(f"invalid or repeated record-content feature key: {key!r}")
            if not all(isinstance(value, str) and value.strip() for value in (short, label)):
                raise ValueError(f"expected a short label and full label for {key}")
            if short in shorts:
                raise ValueError(f"ambiguous record-content short label: {short!r}")
            shorts.add(short)
            self._features[key] = (escape(short), escape(label))

    def _check(self, vector: str) -> None:
        if not isinstance(vector, str) or len(vector) != len(self._features) or any(
            code not in STATES for code in vector
        ):
            raise ValueError("invalid record-content vector for this profile")

    def strip(self, vector: str) -> str:
        self._check(vector)
        cells = []
        descriptions = []
        for (key, (short, label)), code in zip(self._features.items(), vector):
            state, mark, text = STATES[code]
            description = f"{label}: {text}"
            descriptions.append(description)
            cells.append(
                f'<span data-feature="{key}" data-state="{state}" aria-hidden="true" '
                f'title="{description}"><span class="mech-content-mark">{mark}</span>{short}</span>'
            )
        return '<span class="mech-content-strip" role="img" aria-label="{}">{}</span>'.format(
            ". ".join(descriptions), "".join(cells)
        )

    def legend(self) -> str:
        features = " · ".join(f"{short} = {label}" for short, label in self._features.values())
        states = " · ".join(f"{mark} {text}" for _, mark, text in STATES.values())
        return f'<div class="mech-content-legend"><p>{features}</p><p>{states}</p></div>'

    def counts(self, vectors: Iterable[str]) -> dict[str, dict[str, int]]:
        """Tally one vector per distinct record in the complete release index."""
        counts = {key: dict.fromkeys(_CODES, 0) for key in self._features}
        for vector in vectors:
            self._check(vector)
            for key, code in zip(self._features, vector):
                counts[key][STATES[code][0]] += 1
        return counts

    def controls(self, counts: Mapping, keys: Iterable[str] | None = None) -> str:
        """Native single-selects. Known states always appear; other states appear when populated."""
        included = set(self._features if keys is None else keys)
        if included - self._features.keys():
            raise ValueError("unknown record-content control key")
        controls = []
        for key, (_, label) in self._features.items():
            if key not in included:
                continue
            options = ['<option value="">Any</option>']
            for state, _, text in STATES.values():
                count = counts[key][state]
                if type(count) is not int or count < 0:
                    raise ValueError(f"invalid record count for {key} {state}")
                if count or state in ("present", "missing"):
                    options.append(f'<option value="{state}">{text} ({count})</option>')
            controls.append(
                f'<label><span>{label}</span><select data-content-filter="{key}" '
                f'name="content-{key}">{"".join(options)}</select></label>'
            )
        return '<fieldset class="mech-content-filters"><legend>Record content</legend>{}</fieldset>'.format(
            "".join(controls)
        )

    def matching(self, selection: Mapping[str, str]):
        """Compile an AND predicate for use with the native full-index search before pagination."""
        if selection.keys() - self._features.keys():
            raise ValueError("unknown record-content filter key")
        constraints = []
        for i, key in enumerate(self._features):
            value = selection.get(key, "")
            if value != "":
                if not isinstance(value, str) or value not in _CODES:
                    raise ValueError(f"unknown filter state for {key}")
                constraints.append((i, _CODES[value]))

        def matches(vector: str) -> bool:
            self._check(vector)
            return all(vector[i] == code for i, code in constraints)

        return matches


# Paths inside the CLAW package. Consumer directories have flat filenames.
_ASSETS = {
    "facets.py": "facets.py",
    "record-facets.js": "assets/record-facets.js",
    "record-facets.css": "assets/record-facets.css",
}
_RELEASE = "assets/record-facets-release.json"


def _manifest(assets: Mapping[str, bytes]) -> dict:
    return {"version": 1, "files": {name: hashlib.sha256(data).hexdigest() for name, data in assets.items()}}


def _revision(value: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("expected a full lowercase CLAW commit SHA")
    return value


def verify(directory: Path) -> str:
    """Verify the local release hashes offline; return its pinned CLAW revision."""
    revision = _revision((directory / "REVISION").read_text(encoding="ascii").strip())
    contents = {name: (directory / name).read_bytes() for name in _ASSETS}
    if _manifest(contents) != json.loads((directory / "release.json").read_bytes()):
        raise ValueError("record-facets files differ from the pinned release")
    return revision


def refresh(claw: Path, revision: str, destination: Path) -> None:
    """Install the three verified files from an immutable local Git commit."""
    revision = _revision(revision)
    git = ["git", "-C", str(claw)]
    if subprocess.check_output([*git, "cat-file", "-t", revision]).strip() != b"commit":
        raise ValueError("record-facets revision must be a commit")

    def blob(path: str) -> bytes:
        return subprocess.check_output([*git, "show", f"{revision}:src/kg_microbe_browser/{path}"])

    assets = {name: blob(path) for name, path in _ASSETS.items()}
    manifest = blob(_RELEASE)
    if json.loads(manifest) != _manifest(assets):
        raise ValueError("canonical record-facets release has inconsistent hashes")
    destination = destination.absolute()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / "release"
        staged.mkdir()
        for name, contents in assets.items():
            (staged / name).write_bytes(contents)
        (staged / "release.json").write_bytes(manifest)
        (staged / "REVISION").write_text(revision + "\n", encoding="ascii")
        verify(staged)
        # Keep this a dedicated component directory. In particular, never
        # replace a checkout, user file, or symlink with a fresh asset bundle.
        lock = destination.with_name("." + destination.name + ".refresh-lock")
        lock.mkdir()
        # Keep the last verified generation outside the staging area: a second
        # disk error during rollback must not allow TemporaryDirectory to delete it.
        previous = Path(temporary + "-previous")
        try:
            if destination.is_symlink():
                raise ValueError("expected a dedicated record-facets directory")
            if destination.exists():
                names = {child.name for child in destination.iterdir()}
                if names:
                    if names - {*_ASSETS, "release.json", "REVISION", "__pycache__"}:
                        raise ValueError("destination contains files outside the record-facets release")
                    verify(destination)
            try:
                if destination.exists():
                    destination.rename(previous)
                staged.rename(destination)
            except BaseException:
                if previous.exists() and not destination.exists():
                    previous.rename(destination)
                raise
            if previous.exists():
                shutil.rmtree(previous)
        finally:
            lock.rmdir()


def _main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("manifest", help="print the canonical release manifest in a CLAW checkout")
    check = commands.add_parser("verify", help="verify an installed, flat vendor directory")
    check.add_argument("--dest", required=True, type=Path)
    install = commands.add_parser("refresh", help="install a verified release from a local CLAW checkout")
    install.add_argument("--claw", required=True, type=Path)
    install.add_argument("--revision", required=True)
    install.add_argument("--dest", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "manifest":
            root = Path(__file__).resolve().parent
            print(json.dumps(_manifest({name: (root / path).read_bytes() for name, path in _ASSETS.items()}),
                             indent=2))
        elif args.command == "verify":
            print(verify(args.dest))
        else:
            refresh(args.claw, args.revision, args.dest)
            print(verify(args.dest))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"record facets: {error}\n")


if __name__ == "__main__":
    _main()
