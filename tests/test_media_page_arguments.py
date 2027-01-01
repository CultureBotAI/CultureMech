"""Exercise the real recipe with a stand-in for the renderer launcher."""

import os
import subprocess
from pathlib import Path


def test_media_page_paths_with_spaces_reach_the_renderer_intact(tmp_path):
    uv = tmp_path / "uv"
    uv.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >> "$ARGV_LOG"\n')
    uv.chmod(0o755)
    log = tmp_path / "args.txt"
    options = ["--out-dir", "output folder/pages", "--index-dir", "output folder/index"]
    subprocess.run(
        ["just", "gen-media-pages", *options],
        cwd=Path(__file__).resolve().parents[1],
        env={
            **os.environ,
            "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
            "ARGV_LOG": str(log),
        },
        check=True,
    )
    assert log.read_text().splitlines() == [
        "run",
        "python",
        "src/culturemech/render_media_pages.py",
        *options,
    ]
