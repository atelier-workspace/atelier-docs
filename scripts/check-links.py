#!/usr/bin/env python3
"""Checks the links of Atelier's documentation.

What it checks:

1. In every Markdown file of `atelier-docs`, and in the README files of the
   sibling repositories (`../atelier-core`, `../atelier-desktop`) when they
   are cloned next to it: every relative link points to a file that exists,
   and every `#anchor` to a heading of that file (GitHub's rule: lower
   case, punctuation dropped, spaces turned into hyphens).
2. In the code of the sibling repositories: every docs path quoted in a
   comment (`architecture/sync.md`…) exists, and every "ADR NNNN" has its
   file in `adr/`.

Links to web addresses, and links inside code blocks, are skipped.
Prints each broken link and exits with 1 if there is one.

Usage, from anywhere: python3 scripts/check-links.py
"""

import fnmatch
import os
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent
SIBLINGS = [DOCS.parent / "atelier-core", DOCS.parent / "atelier-desktop"]

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
DOCS_PATH = re.compile(r"\b((?:adr|architecture|guide|product|roadmap|research)/[\w./-]+\.md)\b")
ADR_NUMBER = re.compile(r"\bADR (\d{4})\b")

# Folders that hold no source: git's own files and Cargo's build.
SKIPPED_FOLDERS = {".git", "target"}


def files_under(folder, name_pattern):
    """The files under `folder` whose name matches `name_pattern`, sorted.

    Never opens the skipped folders: a build running at the same time
    removes files from `target/`, which would stop the check halfway.
    """

    def stop(error):
        # Without this, a folder that can't be read would go unchecked.
        raise error

    found = []
    for parent, subfolders, file_names in os.walk(folder, onerror=stop):
        # Changing the list in place keeps `os.walk` out of these folders.
        subfolders[:] = [name for name in subfolders if name not in SKIPPED_FOLDERS]
        found += [Path(parent, name) for name in fnmatch.filter(file_names, name_pattern)]
    return sorted(found)


def without_code_blocks(text, keep_inline_code=False):
    """The lines of `text`, with the lines of fenced code blocks emptied
    (keeping line numbers right), and inline code too unless
    `keep_inline_code` (headings keep its text)."""
    lines, in_code = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            lines.append("")
        elif in_code:
            lines.append("")
        else:
            lines.append(line if keep_inline_code else re.sub(r"`[^`]*`", "", line))
    return lines


def anchor_of(heading):
    """The anchor GitHub gives a heading."""
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    heading = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return heading.replace(" ", "-")


def anchors_of(path, cache={}):
    if path not in cache:
        cache[path] = {
            anchor_of(match.group(1))
            for line in without_code_blocks(path.read_text(), keep_inline_code=True)
            if (match := HEADING.match(line))
        }
    return cache[path]


def check_markdown(path):
    broken = []
    for number, line in enumerate(without_code_blocks(path.read_text()), 1):
        for target in LINK.findall(line):
            if re.match(r"[a-z]+:", target):
                continue
            file_part, _, anchor = target.partition("#")
            linked = (path.parent / file_part).resolve() if file_part else path
            if not linked.exists():
                broken.append(f"{path}:{number}: no file {target}")
            elif anchor and linked.suffix == ".md" and anchor not in anchors_of(linked):
                broken.append(f"{path}:{number}: no heading for #{anchor} in {linked.name}")
    return broken


def check_code(repository):
    broken = []
    adr_numbers = {path.name[:4] for path in (DOCS / "adr").glob("[0-9]*.md")}
    for path in files_under(repository, "*.rs"):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            for docs_path in DOCS_PATH.findall(line):
                if not (DOCS / docs_path).exists():
                    broken.append(f"{path}:{number}: no docs page {docs_path}")
            for adr in ADR_NUMBER.findall(line):
                if adr not in adr_numbers:
                    broken.append(f"{path}:{number}: no ADR {adr}")
    return broken


def check_repository(repository):
    """The broken links of a sibling repository: its READMEs and its code."""
    broken = []
    for readme in files_under(repository, "README.md"):
        broken += check_markdown(readme)
    return broken + check_code(repository)


def main():
    broken = []
    for path in files_under(DOCS, "*.md"):
        broken += check_markdown(path)
    for repository in SIBLINGS:
        if repository.exists():
            broken += check_repository(repository)
    for line in broken:
        print(line)
    checked = "atelier-docs" + "".join(
        f", {repository.name}" for repository in SIBLINGS if repository.exists()
    )
    print(f"{len(broken)} broken link(s) in {checked}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
