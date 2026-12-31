"""Tests for thwiki-review/scripts/pair_sections.py."""

from __future__ import annotations

from types import ModuleType

import pytest

EN = "Lead text.\n\n== History ==\nOld.\n=== Early ===\nEarly.\n\n== Method ==\nSteps.\n"
TH = "นำ\n\n== ประวัติ ==\nเก่า\n=== ยุคแรก ===\nแรก\n\n== วิธีการ ==\nขั้นตอน\n"


def test_pairs_top_level_sections_by_position_with_lead_first(pairer: ModuleType) -> None:
    pairs = pairer.pair(EN, TH)
    assert len(pairs) == 3
    assert pairs[0] == ("Lead text.\n\n", "นำ\n\n")
    assert pairs[1][0].startswith("== History ==") and "=== Early ===" in pairs[1][0]
    assert pairs[1][1].startswith("== ประวัติ ==") and "=== ยุคแรก ===" in pairs[1][1]
    assert pairs[2][1].startswith("== วิธีการ ==")


def test_mismatched_outlines_are_refused(pairer: ModuleType) -> None:
    th_missing_sub = TH.replace("=== ยุคแรก ===\nแรก\n", "")
    with pytest.raises(ValueError, match="outline"):
        pairer.pair(EN, th_missing_sub)


def test_batches_stay_under_the_limit_and_keep_an_oversized_pair_alone(
    pairer: ModuleType,
) -> None:
    pairs = [("a" * 40, "x"), ("b" * 40, "y"), ("c" * 200, "z"), ("d" * 10, "w")]
    batches = pairer.batch(pairs, max_chars=100)
    assert [len(b) for b in batches] == [2, 1, 1]
