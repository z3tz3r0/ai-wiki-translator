"""assemble_sections.py · a broken or owner-edited article must never be written over."""

from __future__ import annotations

from pathlib import Path
from types import ModuleType


def test_writes_complete_article_and_protects_existing_file(
    section_assembler: ModuleType, tmp_path: Path
) -> None:
    (tmp_path / "th").mkdir()
    skeleton = "<!--SECTION a-->\n\n== อ้างอิง ==\n<!--SHARED REFS-->"
    (tmp_path / "skeleton.wikitext").write_text(skeleton, encoding="utf-8")
    section = tmp_path / "th" / "a.wikitext"
    section.write_text('เนื้อหา<ref name="x" /><ref name="lost" />', encoding="utf-8")
    refs = tmp_path / "th" / "a.refs.wikitext"
    refs.write_text('<ref name="x">แหล่ง</ref>', encoding="utf-8")
    out = tmp_path / "out.wikitext"

    assert section_assembler.main([str(tmp_path), str(out)]) == 1  # "lost" has no definition
    assert not out.exists()

    section.write_text('เนื้อหา<ref name="x" />', encoding="utf-8")
    assert section_assembler.main([str(tmp_path), str(out)]) == 0
    assert '{{รายการอ้างอิง|refs=\n<ref name="x">แหล่ง</ref>\n}}' in out.read_text(encoding="utf-8")

    out.write_text("owner's edit", encoding="utf-8")
    assert section_assembler.main([str(tmp_path), str(out)]) == 1
    assert out.read_text(encoding="utf-8") == "owner's edit"
