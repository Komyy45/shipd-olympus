"""Push ONLY the description body to the platform. Never the metadata, never the title.

Usage:
    python scripts/pipeline/push_description.py <challenge-id> <problem-dir>/meta.md
    python scripts/pipeline/push_description.py <challenge-id> <path> --check   # validate, push nothing

`olympus problems edit --description-file meta.md` uploads the file WHOLESALE. Local meta.md carries
YAML frontmatter (Title / Repository / Language / Issue / Commit) and an `# Action verb...` heading,
and every one of those belongs to a SEPARATE platform field. Pushing the raw file puts that metadata
INSIDE the problem statement an agent reads, which is both noise and a leak of authoring structure.

This script extracts the body, refuses to push anything that still looks like metadata, writes the
body to a temp file, pushes THAT, and verifies the result by reading the version back.

The description the platform stores must be the prose a solver reads and nothing else: no
frontmatter, no `---` fences, no `# Title` heading, no Repository / Language / Category / Issue /
Commit / Difficulty lines, no trailing authoring notes.
"""

from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Lines that are metadata, not description. Matched at the start of a line, case-insensitively.
METADATA_KEYS = ("title", "repository", "repo", "language", "issue", "commit", "category",
                 "difficulty", "base_commit", "tier", "shape", "author", "url", "github")
METADATA_LINE = re.compile(r"^\s*(" + "|".join(METADATA_KEYS) + r")\s*:\s*\S", re.I)


def olympus_bin():
    for name in ("olympus", "olympus.cmd", "olympus.ps1"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("olympus CLI not on PATH; npm i -g @shipd-ai/olympus-cli")


def extract_body(text):
    """Strip YAML frontmatter and a single leading markdown heading."""
    body = re.sub(r"\A---\s*\n.*?\n---\s*\n+", "", text, flags=re.S)
    body = re.sub(r"\A#[^\n]*\n+", "", body)
    return body.strip() + "\n"


def offenders(body):
    bad = []
    for number, line in enumerate(body.splitlines(), 1):
        if line.strip() in ("---", "***"):
            bad.append((number, line.strip(), "frontmatter fence"))
        elif line.lstrip().startswith("#"):
            bad.append((number, line.strip()[:60], "markdown heading"))
        elif METADATA_LINE.match(line):
            bad.append((number, line.strip()[:60], "metadata field"))
    return bad


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    challenge, path = sys.argv[1], sys.argv[2]
    check_only = "--check" in sys.argv

    text = io.open(path, encoding="utf-8").read()
    body = extract_body(text)
    stripped = len(text.strip().splitlines()) - len(body.strip().splitlines())
    print(f"{path}: {len(text.split())} words in file, {len(body.split())} words of description "
          f"({stripped} metadata/heading line(s) removed)")

    bad = offenders(body)
    if bad:
        print("\nREFUSING TO PUSH. The body still contains things that are not description:")
        for number, snippet, why in bad:
            print(f"  line {number}: [{why}] {snippet}")
        print("\nThe description field holds the prose a solver reads and nothing else. Move the")
        print("title, repo, language, commit and category into their own platform fields.")
        return 1

    if not body.strip():
        print("REFUSING TO PUSH: the description body is empty after stripping metadata.")
        return 1

    print("\nbody preview (first 2 lines):")
    for line in body.strip().splitlines()[:2]:
        print("  " + line[:100])

    if check_only:
        print("\nCHECK ONLY - nothing pushed. The body is clean.")
        return 0

    handle, tmp = tempfile.mkstemp(prefix="description-", suffix=".md")
    os.close(handle)
    io.open(tmp, "w", encoding="utf-8", newline="\n").write(body)
    try:
        run = subprocess.run([olympus_bin(), "problems", "edit", challenge, "--description-file", tmp],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (run.stdout or "") + (run.stderr or "")
        print("\n" + out.strip()[:300])
        if "Updated" not in out:
            print("PUSH DID NOT REPORT AN UPDATE - check the flag name and the challenge id.")
            return 1
    finally:
        os.unlink(tmp)

    target = tempfile.mkdtemp(prefix="descverify-")
    subprocess.run([olympus_bin(), "problems", "download", challenge, "--out", os.path.join(target, "dl")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
    remote_path = os.path.join(target, "dl", "task.md")
    if os.path.exists(remote_path):
        remote = io.open(remote_path, encoding="utf-8").read()
        remote_bad = offenders(remote)
        same = remote.strip() == body.strip()
        print(f"\nverify: remote description {'MATCHES' if same else 'DIFFERS FROM'} the pushed body"
              f" | metadata lines on the platform: {len(remote_bad)}")
        for number, snippet, why in remote_bad:
            print(f"  line {number}: [{why}] {snippet}")
        shutil.rmtree(target, ignore_errors=True)
        return 0 if same and not remote_bad else 1
    shutil.rmtree(target, ignore_errors=True)
    print("could not read the version back to verify")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
