"""Confirm the platform holds the SAME bytes as the local problem folder.

Usage:
    python scripts/pipeline/parity.py <challenge-id> <problem-dir>

Run this BEFORE spending a single check. A readiness row that says only "stale" can be hiding a
version gap: the platform can be holding an older revision than local, and nothing in the UI says
so. Exit code 1 means the artifacts differ and any check you run would validate the wrong bundle.

`task.md` on the platform is the description WITHOUT the `# Title` heading (the title lives in its
own field), and local meta.md carries YAML frontmatter, so both are stripped before comparing.
"""

from __future__ import annotations

import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile


def olympus_bin():
    for name in ("olympus", "olympus.cmd", "olympus.ps1"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("olympus CLI not on PATH; npm i -g @shipd-ai/olympus-cli")


def norm(path, strip_meta=False):
    if not os.path.exists(path):
        return None
    data = io.open(path, "rb").read().replace(b"\r\n", b"\n")
    if strip_meta:
        text = data.decode("utf-8", "replace")
        text = re.sub(r"^---.*?---\n+", "", text, flags=re.S)
        text = re.sub(r"^#[^\n]*\n+", "", text)
        data = text.strip().encode()
    return data


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    challenge, folder = sys.argv[1], sys.argv[2]
    out = tempfile.mkdtemp(prefix="parity-")
    target = os.path.join(out, "dl")
    run = subprocess.run([olympus_bin(), "problems", "download", challenge, "--out", target],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not os.path.isdir(target):
        print((run.stdout or "") + (run.stderr or ""))
        return 2
    # The platform's description must be the BODY only - no frontmatter, no title, no metadata
    # fields. Anything here means a raw meta.md was pushed with --description-file.
    metadata_keys = ("title", "repository", "repo", "language", "issue", "commit", "category",
                     "difficulty", "base_commit", "tier", "shape", "author", "url", "github")
    metadata_line = re.compile(r"^[ \t]*(" + "|".join(metadata_keys) + r")[ \t]*:[ \t]*[^ \t]", re.I)
    remote_desc = os.path.join(target, "task.md")
    if os.path.exists(remote_desc):
        text = io.open(remote_desc, encoding="utf-8", errors="replace").read()
        dirty = []
        for number, line in enumerate(text.splitlines(), 1):
            if line.strip() in ("---", "***"):
                dirty.append((number, "frontmatter fence", line.strip()))
            elif line.lstrip().startswith("#"):
                dirty.append((number, "markdown heading", line.strip()[:60]))
            elif metadata_line.match(line):
                dirty.append((number, "metadata field", line.strip()[:60]))
        if dirty:
            print("  DESCRIPTION CONTAINS METADATA - a raw meta.md was pushed:")
            for number, why, snippet in dirty:
                print(f"    line {number}: [{why}] {snippet}")
            print("    Re-push with scripts/pipeline/push_description.py, which strips and refuses.")

    pairs = [("test.patch", "test.patch", False), ("solution.patch", "solution.patch", False),
             ("Dockerfile", "Dockerfile", False), ("meta.md", "task.md", True)]
    bad = 0
    for local_name, remote_name, strip in pairs:
        local = norm(os.path.join(folder, local_name), strip)
        remote = norm(os.path.join(target, remote_name), strip)
        if local is None or remote is None:
            print(f"  {local_name:16} MISSING {'locally' if local is None else 'on the platform'}")
            bad += 1
            continue
        same = local == remote
        bad += 0 if same else 1
        print(f"  {local_name:16} local {hashlib.md5(local).hexdigest()[:8]} "
              f"remote {hashlib.md5(remote).hexdigest()[:8]}  {'IDENTICAL' if same else 'DIFFERS'}")
    shutil.rmtree(out, ignore_errors=True)
    print()
    if bad:
        print(f"PARITY BROKEN in {bad} artifact(s). Push the local version, or pull the platform's,")
        print("before running any check - otherwise you validate the wrong bundle.")
        return 1
    print("PARITY OK - the platform holds exactly what is local.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
