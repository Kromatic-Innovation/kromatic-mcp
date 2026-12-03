#!/usr/bin/env python3
"""Print one version's CHANGELOG.md section, for use as GitHub Release notes.

Usage:
  python3 scripts/release_notes.py VERSION [--changelog PATH] [--output PATH]

VERSION may carry a leading "v" (a tag name such as v1.0.0). The section is
everything under the "## VERSION" (or "## [VERSION]") heading up to the next
"## " heading, with the heading itself left out.

Exit status 0 with the notes written; 1 when the CHANGELOG has no section for
VERSION, or the section is empty, so a release is never created without
notes. The release workflow (.github/workflows/release.yml) runs this, and
scripts/check.py checks it against the current manifest version.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class NoSection(Exception):
    """The CHANGELOG has no usable section for the requested version."""


def section(changelog: str, version: str) -> str:
    """Return the body of VERSION's section, or raise NoSection."""
    version = version[1:] if version.startswith("v") else version
    heading = re.compile(rf"^## \[?{re.escape(version)}\]?( .*)?$")
    lines = changelog.splitlines()
    start = next((i for i, line in enumerate(lines) if heading.match(line)), None)
    if start is None:
        raise NoSection(f"CHANGELOG.md has no section for {version}")
    body: list[str] = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    text = "\n".join(body).strip()
    if not text:
        raise NoSection(f"CHANGELOG.md section for {version} is empty")
    return text + "\n"


def main(argv: list[str]) -> int:
    args = list(argv)
    changelog = ROOT / "CHANGELOG.md"
    output: Path | None = None
    for flag in ("--changelog", "--output"):
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                print(f"{flag} needs a path", file=sys.stderr)
                return 2
            value = Path(args.pop(i + 1))
            args.pop(i)
            if flag == "--changelog":
                changelog = value
            else:
                output = value
    if len(args) != 1:
        print("usage: release_notes.py VERSION [--changelog PATH] [--output PATH]", file=sys.stderr)
        return 2
    try:
        notes = section(changelog.read_text(encoding="utf-8"), args[0])
    except NoSection as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if output is None:
        sys.stdout.write(notes)
    else:
        output.write_text(notes, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
