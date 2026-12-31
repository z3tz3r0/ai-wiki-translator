"""Tests for thwiki-translate/scripts/assemble_new.py."""

from __future__ import annotations

from types import ModuleType

DRAFT = "\n".join(
    [
        "{{Short description|คำอธิบาย}}",
        "ข้อความ{{cn|date=July 2025}} และ{{Clarify|reason=x|date=September 2010}}",
        "{{Main|WYSIWYS}}",
        "การลงนามด้วยกุญแจ<ref>Signed paper ลงนาม</ref>",
        "{{Cryptography navbox | public-key}}",
        "[[Category:Digital signatures| ]]",
        "[[Category:Cryptographic primitives]]",
    ]
)


def test_categories_are_replaced_with_thai_ones(assembler: ModuleType) -> None:
    out = assembler.set_categories(DRAFT, ["วิทยาการเข้ารหัสลับ"])
    assert "[[Category:" not in out
    assert out.endswith("[[หมวดหมู่:วิทยาการเข้ารหัสลับ]]\n")


def test_named_templates_are_dropped_with_their_line(assembler: ModuleType) -> None:
    out = assembler.drop_templates(DRAFT, ["Main", "cryptography navbox"])
    assert "{{Main" not in out
    assert "navbox" not in out
    assert "{{Short description|คำอธิบาย}}" in out


def test_maintenance_tag_dates_become_the_given_month(assembler: ModuleType) -> None:
    out = assembler.set_tag_dates(DRAFT, "พฤศจิกายน 2026")
    assert "{{cn|date=พฤศจิกายน 2026}}" in out
    assert "{{Clarify|reason=x|date=พฤศจิกายน 2026}}" in out


def test_replacements_skip_citations(assembler: ModuleType) -> None:
    out = assembler.replace_outside_refs(DRAFT, [("ลงนาม", "ลงลายมือชื่อ")])
    assert "การลงลายมือชื่อด้วยกุญแจ" in out
    assert "<ref>Signed paper ลงนาม</ref>" in out
