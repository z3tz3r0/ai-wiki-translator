"""Build the merged article from a skeleton and one file per section ("Section agents").

Usage: python -X utf8 -I assemble_sections.py WORK OUT [--force]

WORK holds:
  skeleton.wikitext    headings and end sections, with <!--SECTION name--> and <!--SHARED REFS-->
  th/name.wikitext     the text of each section, citing <ref name="x" />
  th/*.refs.wikitext   the definitions, <ref name="x">...</ref>, in one file or one per section
Any problem is listed and nothing is written. An existing OUT is kept unless --force is given,
because once the owner has edited it, it is the master copy and must not be rebuilt.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTION = re.compile(r"<!--SECTION (.+?)-->")
REFS_MARK = "<!--SHARED REFS-->"
NAME = r"""<ref\s+name\s*=\s*["']?([^"'<>/]+?)["']?\s*"""
DEFINITION = re.compile(NAME + r">(.*?)</ref>", re.S | re.I)
REUSE = re.compile(NAME + r"/>", re.I)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_definitions(folder: Path, problems: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for path in sorted(folder.glob("*.refs.wikitext")):
        for name, raw in DEFINITION.findall(read(path)):
            body = re.sub(r"\s+", " ", raw).strip()
            if found.setdefault(name, body) != body:
                problems.append(f'ref "{name}" is defined differently in {path.name}')
    return found


def assemble(work: Path) -> tuple[str, list[str], list[str]]:
    """Return the article, the problems that block it, and the definitions nothing cites."""
    problems: list[str] = []

    def section(match: re.Match[str]) -> str:
        path = work / "th" / f"{match.group(1)}.wikitext"
        text = read(path) if path.is_file() else ""
        if not text:
            problems.append(f"section missing or empty: {path.name}")
        return text

    skeleton = read(work / "skeleton.wikitext")
    if skeleton.count(REFS_MARK) != 1:
        problems.append(f"skeleton needs exactly one {REFS_MARK}")
    text = SECTION.sub(section, skeleton)
    shared = load_definitions(work / "th", problems)
    inline = {name for name, _ in DEFINITION.findall(text)}
    cited = list(dict.fromkeys(REUSE.findall(text)))
    problems += [
        f'ref "{n}" is cited but never defined'
        for n in cited
        if n not in shared and n not in inline
    ]
    problems += [
        f'ref "{n}" is defined in the text and in a refs file'
        for n in sorted(inline & shared.keys())
    ]
    entries = [f'<ref name="{n}">{shared[n]}</ref>' for n in cited if n in shared]
    block = "{{รายการอ้างอิง|refs=\n" + "\n".join(entries) + "\n}}"
    unused = [n for n in shared if n not in cited]
    return text.replace(REFS_MARK, block) + "\n", problems, unused


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--force", action="store_true", help="replace an existing OUT")
    args = parser.parse_args(argv)
    if args.out.exists() and not args.force:
        print(f"{args.out} exists and may hold the owner's edits. Use --force to replace it.")
        return 1
    text, problems, unused = assemble(args.work)
    if problems:
        print("nothing written:", *problems, sep="\n  ")
        return 1
    args.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.out} · {len(text)} characters · unused refs: {unused or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
