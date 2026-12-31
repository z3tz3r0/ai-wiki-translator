"""Wikitext transformation + glossary parsing tests."""

from __future__ import annotations

from app.domain.text_transforms import (
    find_glossary_terms,
    markdown_bold_to_wikitext,
    parse_glossary_lines,
    replace_bullet_point,
    replace_image_description,
    replace_quote,
    replace_with_dictionary,
)


def _identity(text: str) -> str:
    return text


def test_parse_glossary_lines_basic() -> None:
    assert parse_glossary_lines(["foo:bar", "baz:qux"]) == {"foo": "bar", "baz": "qux"}


def test_parse_glossary_lines_skip_no_colon() -> None:
    assert parse_glossary_lines(["no colon line", "a:b"]) == {"a": "b"}


def test_replace_with_dictionary_known_link() -> None:
    out = replace_with_dictionary("[[Python]]", {"Python": "ไพธอน"}, _identity)
    assert out == "[[ไพธอน]]"


def test_replace_image_description() -> None:
    out = replace_image_description("[[File:X.jpg|thumb|A dog]]\n", {}, _identity)
    assert "ไฟล์:" in out


def test_replace_quote_content() -> None:
    out = replace_quote("{{quote|Hello world}}", {}, str.upper)
    assert out == "{{quote|HELLO WORLD}}"


def test_replace_bullet_point() -> None:
    out = replace_bullet_point("* Some text", {}, str.upper)
    assert out == "* SOME TEXT"


def test_replace_with_dictionary_pipe_display_translates_display() -> None:
    out = replace_with_dictionary("[[Python|Pythonic]]", {"Python": "ไพธอน"}, str.upper)
    assert out == "[[ไพธอน|PYTHONIC]]"


def test_replace_with_dictionary_link_not_in_dictionary_uses_translator() -> None:
    out = replace_with_dictionary("[[Foo]]", {}, str.upper)
    assert out == "[[FOO]]"


def test_replace_image_description_no_match_passthrough() -> None:
    assert replace_image_description("nothing here", {}, _identity) == "nothing here"


def test_replace_quote_no_match_passthrough() -> None:
    assert replace_quote("nothing here", {}, _identity) == "nothing here"


def test_replace_bullet_point_no_match_passthrough() -> None:
    assert replace_bullet_point("nothing here", {}, _identity) == "nothing here"


def test_replace_with_dictionary_prefix_collision() -> None:
    """Regression for legacy bug: `str.replace` corrupted prefix-overlapping links."""
    out = replace_with_dictionary(
        "[[Alpha]] [[AlphaGo]]",
        {"Alpha": "X", "AlphaGo": "Y"},
        str.upper,
    )
    assert out == "[[X]] [[Y]]"


def test_replace_with_dictionary_pipe_display_equals_link() -> None:
    """When display duplicates the link, both sides translate together."""
    out = replace_with_dictionary("[[Python|Python]]", {"Python": "ไพธอน"}, str.upper)
    assert out == "[[ไพธอน|ไพธอน]]"


def test_parse_glossary_lines_skips_empty_term() -> None:
    """`:value` and `   :value` should not produce an empty-string key."""
    assert parse_glossary_lines([":value", "   :value", "real:term"]) == {"real": "term"}


def test_replace_blockquote_variant() -> None:
    """`{{blockquote|...}}` is supported alongside `{{quote|...}}`."""
    out = replace_quote("{{blockquote|Hello world}}", {}, str.upper)
    assert out == "{{blockquote|HELLO WORLD}}"


def test_replace_image_does_not_corrupt_duplicate_text() -> None:
    """Regression for `str.replace` bug: only the matched span should change.

    The caption text "dog" appears both inside and outside the image block;
    the legacy `text.replace(description, translated)` would replace both.
    """
    text = "dog [[File:X.jpg|thumb|dog]]\nA dog runs."
    out = replace_image_description(text, {}, str.upper)
    assert out == "dog [[ไฟล์:X.jpg|thumb|DOG]]\nA dog runs."


def test_replace_with_dictionary_leaves_reference_markers_alone() -> None:
    """A `[[REF_n]]` marker looks like a wikilink but must survive untouched."""
    from app.domain.text_transforms import replace_with_dictionary

    out = replace_with_dictionary(
        "claim[[REF_3]] and [[Ego]]", {"REF_3": "อ้างอิง_3", "Ego": "อีโก้"}, lambda s: f"t:{s}"
    )
    assert out == "claim[[REF_3]] and [[อีโก้]]"


def test_normalize_sara_am_joins_nikhahit_and_sara_aa() -> None:
    from app.domain.text_transforms import normalize_sara_am

    split = "สํานักงาน คำ"
    assert normalize_sara_am(split) == "สำนักงาน คำ"


def test_find_glossary_terms_matches_case_insensitively_with_plurals() -> None:
    glossary = {"public key": "กุญแจสาธารณะ", "private key": "กุญแจส่วนตัว", "hash": "ค่าแฮช"}
    text = "A Public Key pairs with private keys."
    assert find_glossary_terms(text, glossary) == [
        ("public key", "กุญแจสาธารณะ"),
        ("private key", "กุญแจส่วนตัว"),
    ]


def test_find_glossary_terms_needs_whole_words() -> None:
    glossary = {"hash": "ค่าแฮช", "key": "กุญแจ"}
    assert find_glossary_terms("The hashtag and keypad.", glossary) == []


def test_find_glossary_terms_keeps_acronyms_case_sensitive() -> None:
    glossary = {"PIN": "รหัสพิน"}
    assert find_glossary_terms("Enter the PIN.", glossary) == [("PIN", "รหัสพิน")]
    assert find_glossary_terms("A pin holds it.", glossary) == []


def test_markdown_bold_becomes_wikitext_bold_including_at_line_start() -> None:
    text = "**ลายมือชื่อดิจิทัล** คือ **แบบแผน** หนึ่ง"
    assert markdown_bold_to_wikitext(text) == "'''ลายมือชื่อดิจิทัล''' คือ '''แบบแผน''' หนึ่ง"


def test_nested_bullets_and_wikitext_bold_are_left_alone() -> None:
    text = "\n".join(["* หนึ่ง", "** สอง", "*** สาม '''ตัวหนา'''"])
    assert markdown_bold_to_wikitext(text) == text


def test_bold_inside_a_nested_bullet_is_converted() -> None:
    assert markdown_bold_to_wikitext("** รายการ **คำ**") == "** รายการ '''คำ'''"
