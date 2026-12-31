"""Turn a translated draft into a new th.wiki article: Thai categories, tag dates, cleanup.

Usage:
  python -X utf8 -I assemble_new.py <draft.wikitext> <out.wikitext>
      --category <Thai category> [--category ...] [--drop <template name> ...]
      [--replace <old>=<new> ...] [--tag-month "<Thai month> <CE year>"]

- English categories are removed and the Thai ones appended (`หมวดหมู่:`).
- `--drop` removes every `{{Name ...}}` with that name (case-insensitive), with its line when
  the template stood alone: templates th.wiki lacks, or a hatnote whose target does not exist.
- Maintenance tags get `date=` set to the month the tag reaches th.wiki, Thai month plus
  common-era year (thwiki-rules references/style.md). Default: the current month.
- `--replace` applies owner-approved term swaps everywhere except inside `<ref>` citations.
Stdlib only.
"""

from __future__ import annotations

import argparse
import re
from datetime import UTC, datetime
from pathlib import Path

THAI_MONTHS = (
    "มกราคม",
    "กุมภาพันธ์",
    "มีนาคม",
    "เมษายน",
    "พฤษภาคม",
    "มิถุนายน",
    "กรกฎาคม",
    "สิงหาคม",
    "กันยายน",
    "ตุลาคม",
    "พฤศจิกายน",
    "ธันวาคม",
)
MAINTENANCE = {
    "cn",
    "citation needed",
    "fact",
    "clarify",
    "failed verification",
    "more citations needed",
    "refimprove",
    "unreferenced section",
    "unreferenced",
    "dubious",
    "when",
    "who",
    "update",
    "ต้องการอ้างอิง",
    "ต้องการอ้างอิงเฉพาะส่วน",
    "ชี้แจง",
}
CATEGORY_LINE = re.compile(r"^\[\[(?:Category|หมวดหมู่):[^\]]*\]\]\s*\n?", re.MULTILINE)
REF = re.compile(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", re.DOTALL)
TEMPLATE = re.compile(r"\{\{\s*([^|{}]+?)\s*(\|[^{}]*)?\}\}")


def set_categories(text: str, categories: list[str]) -> str:
    body = CATEGORY_LINE.sub("", text).rstrip("\n")
    return body + "\n\n" + "".join(f"[[หมวดหมู่:{c}]]\n" for c in categories)


def drop_templates(text: str, names: list[str]) -> str:
    wanted = {n.strip().lower() for n in names}

    def _drop(match: re.Match[str]) -> str:
        return "" if match.group(1).strip().lower() in wanted else match.group(0)

    lines = []
    for line in text.split("\n"):
        cleaned = TEMPLATE.sub(_drop, line)
        if cleaned.strip() or not line.strip():
            lines.append(cleaned)
    return "\n".join(lines)


def set_tag_dates(text: str, month: str) -> str:
    def _date(match: re.Match[str]) -> str:
        name, params = match.group(1), match.group(2) or ""
        if name.strip().lower() not in MAINTENANCE or "date=" not in params:
            return match.group(0)
        params = re.sub(r"(\|\s*date\s*=)[^|]*", lambda m: m.group(1) + month, params)
        return "{{" + name + params + "}}"

    return TEMPLATE.sub(_date, text)


def replace_outside_refs(text: str, pairs: list[tuple[str, str]]) -> str:
    parts, last = [], 0
    for match in REF.finditer(text):
        parts.append(_swap(text[last : match.start()], pairs))
        parts.append(match.group(0))
        last = match.end()
    parts.append(_swap(text[last:], pairs))
    return "".join(parts)


def _swap(chunk: str, pairs: list[tuple[str, str]]) -> str:
    for old, new in pairs:
        chunk = chunk.replace(old, new)
    return chunk


def current_month() -> str:
    now = datetime.now(UTC)
    return f"{THAI_MONTHS[now.month - 1]} {now.year}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("draft", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--category", action="append", required=True)
    parser.add_argument("--drop", action="append", default=[])
    parser.add_argument("--replace", action="append", default=[])
    parser.add_argument("--tag-month", default=current_month())
    args = parser.parse_args()
    pairs = [tuple(r.split("=", 1)) for r in args.replace]
    text = args.draft.read_text(encoding="utf-8")
    text = drop_templates(text, args.drop)
    text = set_tag_dates(text, args.tag_month)
    text = replace_outside_refs(text, pairs)  # type: ignore[arg-type]
    text = set_categories(text, args.category)
    args.out.write_text(text, encoding="utf-8")
    print(
        f"wrote {args.out} · categories {args.category} · dropped {args.drop or 'none'} · "
        f"tag month {args.tag_month} · replacements {len(pairs)}"
    )


if __name__ == "__main__":
    main()
