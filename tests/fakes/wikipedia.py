"""In-memory FakeWikipediaReader for Phase 2 contract tests."""

from __future__ import annotations

from collections.abc import Sequence

from app.domain.entities import Article


class FakeWikipediaReader:
    """Returns canned `Article` instances and langlinks dicts.

    Structurally satisfies `app.application.ports.WikipediaReader`
    without inheritance · Protocols are duck-typed.
    """

    def __init__(
        self,
        articles: dict[tuple[str, str], Article] | None = None,
        langlinks: dict[tuple[str, str], dict[str, str]] | None = None,
        link_titles: dict[str, str] | None = None,
    ) -> None:
        self._articles: dict[tuple[str, str], Article] = articles or {}
        self._langlinks: dict[tuple[str, str], dict[str, str]] = langlinks or {}
        self._link_titles: dict[str, str] = link_titles or {}
        self.link_title_calls: list[tuple[tuple[str, ...], str, str]] = []

    async def fetch_article(self, title: str, lang: str) -> Article | None:
        return self._articles.get((title, lang))

    async def fetch_langlinks(self, title: str, lang: str) -> dict[str, str]:
        return dict(self._langlinks.get((title, lang), {}))

    async def fetch_link_titles(
        self, titles: Sequence[str], source_lang: str, target_lang: str
    ) -> dict[str, str]:
        self.link_title_calls.append((tuple(titles), source_lang, target_lang))
        return {t: self._link_titles[t] for t in titles if t in self._link_titles}
