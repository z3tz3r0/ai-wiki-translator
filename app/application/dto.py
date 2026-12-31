"""Application-layer DTOs and value objects."""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class SourceScore:
    """Result of source-language picking · which lang won and why."""

    lang: str
    word_count: int
    ref_count: int
    locale_match: bool
    winning_signal: Literal["locale", "fallback_en", "first_langlink", "override", "error"]


@dataclass(frozen=True)
class ValidationResult:
    """Quality-gate verdict + reasons (frozen, tuple for immutability)."""

    passed: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class ReviewNotes:
    """Body of the `<slug>.review.md` file the user reads before pasting."""

    source_lang: str
    source_score: SourceScore
    validation: ValidationResult
    diff_summary: str  # markdown block · `(new article)`, `(no changes)`, or fenced unified diff


@dataclass(frozen=True)
class DraftMetadata:
    """A draft on disk · slug + the date dir it lives under."""

    slug: str
    when: datetime.date  # date, not datetime, to match the <YYYY-MM-DD>/ dir layout
    dir: Path


@dataclass(frozen=True)
class Draft:
    """The full proposal returned by TranslateArticleUseCase."""

    slug: str
    source_lang: str
    source_score: SourceScore
    validation: ValidationResult
    wikitext: str
    review_md: str


@dataclass(frozen=True)
class TranslateArticleCommand:
    """Input to TranslateArticleUseCase."""

    title: str
    source_lang_override: str | None = None
    glossary_path: str | None = None
    output_dir: Path | None = None
    # Names the source article directly instead of following the target title's
    # langlinks · needed for a new article, which has no langlinks yet.
    source_title: str | None = None

    def __post_init__(self) -> None:
        if self.source_title and not self.source_lang_override:
            raise ValueError("source_title requires source_lang_override (--source-lang)")


@dataclass(frozen=True)
class RuleEntry:
    """One grapheme · its Thai transliteration · optional notes.

    Source-language graphemes (English digraphs, French liaisons, etc.)
    paired with the Thai script the th.wiki rule prescribes. ``notes`` is
    free-form Thai prose (context, examples, exceptions) lifted from the
    rule-page table cell when present.
    """

    grapheme: str
    thai: str
    notes: str = ""


@dataclass(frozen=True)
class LanguageRuleSet:
    """Cached th.wiki transliteration rules for one source language.

    Phase 1 writes one of these to ``~/.cache/wiki-translator/rules/<lang>.json``
    after scraping. Phase 2's validator reads it back at translation time.
    The ``excerpt`` is a markdown rendering of the rule page suitable for
    pasting into an LLM-judge prompt; ``entries`` is the structured form
    for direct lookup. ``scraped_at`` is naive UTC, matching the
    ``_utcnow_naive`` convention used elsewhere in the codebase.
    """

    lang: str
    title: str
    url: str
    scraped_at: datetime.datetime
    entries: tuple[RuleEntry, ...]
    excerpt: str


@dataclass(frozen=True)
class TransliterationCandidate:
    """One Thai-script transliteration candidate identified by the detector.

    The detector emits these from the proposed wikitext. ``thai`` is the
    contiguous Thai-script span (whitespace allowed); ``context`` is a
    short surrounding wikitext snippet used by the LLM judge to
    disambiguate (e.g. distinguish a place name from a person's name).
    ``latin_hint`` is the Latin-script source name when the detector can
    extract it (e.g. from a wikilink target or a parenthetical disclosure).
    """

    thai: str
    context: str
    latin_hint: str | None = None


@dataclass(frozen=True)
class TransliterationVerdict:
    """Per-candidate verdict from a `TransliterationValidator`.

    ``status`` is one of ``approved`` (matches th.wiki rules),
    ``flagged`` (clear rule violation, ``suggested`` should be set to
    the corrected Thai), or ``uncertain`` (validator could not decide,
    e.g. the LLM judge returned malformed JSON or no rule covers this
    grapheme).
    """

    candidate: TransliterationCandidate
    status: Literal["approved", "flagged", "uncertain"]
    rule_citation: str = ""
    suggested: str = ""
    reason: str = ""


@dataclass(frozen=True)
class TransliterationReport:
    """Aggregate report from one `evaluate_transliterations` run.

    ``status`` distinguishes a successful gate run (``ok``, even with
    zero candidates) from a soft-degrade (``skipped``, e.g. rules cache
    missing). When ``skipped``, ``skipped_reason`` carries the loud
    banner the user sees in review.md (Phase 3).
    """

    source_lang: str
    candidates_found: int
    verdicts: tuple[TransliterationVerdict, ...]
    status: Literal["ok", "skipped"]
    skipped_reason: str = ""
