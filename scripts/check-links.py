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

import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent
SIBLINGS = [DOCS.parent / "atelier-core", DOCS.parent / "atelier-desktop"]

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
DOCS_PATH = re.compile(r"\b((?:adr|architecture|guide|product|roadmap|research)/[\w./-]+\.md)\b")
ADR_NUMBER = re.compile(r"\bADR (\d{4})\b")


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
    for path in sorted(repository.rglob("*.rs")):
        if "target" in path.parts:
            continue
        for number, line in enumerate(path.read_text().splitlines(), 1):
            for docs_path in DOCS_PATH.findall(line):
                if not (DOCS / docs_path).exists():
                    broken.append(f"{path}:{number}: no docs page {docs_path}")
            for adr in ADR_NUMBER.findall(line):
                if adr not in adr_numbers:
                    broken.append(f"{path}:{number}: no ADR {adr}")
    return broken


def main():
    markdown_files = [p for p in DOCS.rglob("*.md") if ".git" not in p.parts]
    broken = []
    for path in sorted(markdown_files):
        broken += check_markdown(path)
    for repository in SIBLINGS:
        if repository.exists():
            for readme in sorted(repository.glob("**/README.md")):
                if "target" not in readme.parts and ".git" not in readme.parts:
                    broken += check_markdown(readme)
            broken += check_code(repository)
    for line in broken:
        print(line)
    checked = "atelier-docs" + "".join(
        f", {repository.name}" for repository in SIBLINGS if repository.exists()
    )
    print(f"{len(broken)} broken link(s) in {checked}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
