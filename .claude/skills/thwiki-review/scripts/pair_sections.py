"""Pair English and Thai sections for the independent reviewer, in size-limited batches.

Usage:
  python -X utf8 -I pair_sections.py <english.wikitext> <thai.wikitext> <outdir> [--max-chars N]

For a new article or a full translation, the Thai draft follows the English section order, so
section N pairs with section N. A pair is the lead or one level-2 section with its subsections.
The two heading outlines (levels in order) must match, otherwise nothing is written.
Writes <outdir>/<batch>.en.wikitext, <batch>.th.wikitext and index.tsv (batch, English headings).
Stdlib only.
"""

from __future__ import annotations

import argparse
import re
import sys
from itertools import pairwise
from pathlib import Path

HEADING_RE = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)
DEFAULT_MAX_CHARS = 9000


def _levels(text: str) -> list[int]:
    return [len(m.group(1)) for m in HEADING_RE.finditer(text)]


def split_top(text: str) -> list[str]:
    """The lead, then each level-2 section with everything under it."""
    starts = [m.start() for m in HEADING_RE.finditer(text) if len(m.group(1)) == 2]
    bounds = [0, *starts, len(text)]
    return [text[a:b] for a, b in pairwise(bounds)]


def pair(en_text: str, th_text: str) -> list[tuple[str, str]]:
    """Pair sections by position. Raises ValueError when the outlines differ."""
    en_levels, th_levels = _levels(en_text), _levels(th_text)
    if en_levels != th_levels:
        first = next(
            (i for i, (a, b) in enumerate(zip(en_levels, th_levels, strict=False)) if a != b),
            min(len(en_levels), len(th_levels)),
        )
        raise ValueError(
            f"heading outline differs at heading {first + 1} "
            f"(English {len(en_levels)} headings, Thai {len(th_levels)})"
        )
    return list(zip(split_top(en_text), split_top(th_text), strict=True))


def batch(pairs: list[tuple[str, str]], max_chars: int) -> list[list[tuple[str, str]]]:
    """Group consecutive pairs while the English side stays within max_chars."""
    batches: list[list[tuple[str, str]]] = []
    size = 0
    for item in pairs:
        if batches and size + len(item[0]) <= max_chars:
            batches[-1].append(item)
            size += len(item[0])
        else:
            batches.append([item])
            size = len(item[0])
    return batches


def _first_heading(text: str) -> str:
    m = HEADING_RE.search(text)
    return m.group(2) if m and text.lstrip().startswith("==") else "(lead)"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("english", type=Path)
    parser.add_argument("thai", type=Path)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    args = parser.parse_args()
    en_text = args.english.read_text(encoding="utf-8")
    th_text = args.thai.read_text(encoding="utf-8")
    try:
        pairs = pair(en_text, th_text)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    args.outdir.mkdir(parents=True, exist_ok=True)
    index = ["batch\tenglish_headings"]
    for n, group in enumerate(batch(pairs, args.max_chars), start=1):
        en_part = "".join(en for en, _ in group)
        th_part = "".join(th for _, th in group)
        (args.outdir / f"{n}.en.wikitext").write_text(en_part, encoding="utf-8")
        (args.outdir / f"{n}.th.wikitext").write_text(th_part, encoding="utf-8")
        headings = ", ".join(_first_heading(en) for en, _ in group)
        index.append(f"{n}\t{headings}")
        print(f"{n}: en {len(en_part):>6} · th {len(th_part):>6} chars · {headings}")
    (args.outdir / "index.tsv").write_text("\n".join(index) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
