"""WikipediaHttpReader · MediaWiki API client via httpx.

Hits ``https://<lang>.wikipedia.org/w/api.php`` with ``action=parse``.
Tests inject an ``httpx.MockTransport`` to short-circuit the network.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import httpx

from app.domain.entities import Article
from app.domain.references import is_ref_marker, remove_comments, strip_references
from app.domain.values import ArticleTitle

logger = logging.getLogger(__name__)

_WIKILINK_RE = re.compile(r"\[\[(?!File:|Category:)([^#|\]]+)(?:#[^|\]]*)?(?:\|[^\]]+)?\]\]")

DEFAULT_USER_AGENT = "ai-wiki-translator/0.1 (https://github.com/z3tz3r0/ai-wiki-translator)"

# MediaWiki accepts at most 50 titles per query from clients without bot rights.
_TITLES_PER_QUERY = 50


@dataclass(frozen=True)
class WikipediaHttpReader:
    """`WikipediaReader` Protocol implementation backed by the live MediaWiki API."""

    transport: httpx.AsyncBaseTransport | None = None
    user_agent: str = DEFAULT_USER_AGENT
    timeout: float = 30.0

    async def fetch_article(self, title: str, lang: str) -> Article | None:
        data = await self._get_parse(title, lang, prop="wikitext")
        if data is None:
            return None
        wikitext = data.get("wikitext", "")
        if not isinstance(wikitext, str):
            return None
        stripped = remove_comments(wikitext)
        wikitext_no_ref, ref_map = strip_references(stripped)
        wikilinks = _extract_wikilinks(wikitext_no_ref)
        return Article(
            title=ArticleTitle(title),
            wikitext=wikitext,
            wikitext_no_ref=wikitext_no_ref,
            ref_map=ref_map,
            wikilinks=wikilinks,
            dictionary={},
        )

    async def fetch_langlinks(self, title: str, lang: str) -> dict[str, str]:
        data = await self._get_parse(title, lang, prop="langlinks")
        if data is None:
            return {}
        raw_links = data.get("langlinks", [])
        if not isinstance(raw_links, list):
            return {}
        result: dict[str, str] = {}
        for entry in raw_links:
            if not isinstance(entry, dict):
                continue
            ll_lang = entry.get("lang")
            ll_title = entry.get("title")
            if isinstance(ll_lang, str) and isinstance(ll_title, str):
                result[ll_lang] = ll_title
        return result

    async def fetch_link_titles(
        self, titles: Sequence[str], source_lang: str, target_lang: str
    ) -> dict[str, str]:
        """Map each title to its ``target_lang`` article title through langlinks.

        Follows MediaWiki title normalization (``latvia`` -> ``Latvia``) and
        redirects. Titles without a ``target_lang`` article are left out. A
        failed batch is logged and skipped: its links fall back to machine
        translation instead of aborting a long translation run.
        """
        result: dict[str, str] = {}
        if not titles:
            return result
        async with self._client(source_lang) as client:
            for start in range(0, len(titles), _TITLES_PER_QUERY):
                batch = list(titles[start : start + _TITLES_PER_QUERY])
                try:
                    response = await client.get(
                        "/w/api.php", params=_langlink_query(batch, target_lang)
                    )
                    response.raise_for_status()
                    payload = response.json()
                except (httpx.HTTPError, ValueError) as exc:
                    logger.warning(
                        "link title lookup failed for titles %d-%d · %s",
                        start + 1,
                        start + len(batch),
                        exc,
                    )
                    continue
                result.update(_map_link_titles(batch, payload))
        return result

    async def _get_parse(self, title: str, lang: str, *, prop: str) -> dict[str, Any] | None:
        """Run ``action=parse&page=<title>&prop=<prop>``; return the ``parse`` dict.

        Returns ``None`` when MediaWiki responds with a top-level ``error``
        (typically ``missingtitle``).
        """
        async with self._client(lang) as client:
            response = await client.get(
                "/w/api.php",
                params={
                    "action": "parse",
                    "page": title,
                    "prop": prop,
                    "format": "json",
                    "formatversion": "2",
                    "redirects": "1",
                },
            )
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        if "error" in payload:
            return None
        parse = payload.get("parse")
        if not isinstance(parse, dict):
            return None
        return parse

    def _client(self, lang: str) -> httpx.AsyncClient:
        kwargs: dict[str, Any] = {
            "base_url": f"https://{lang}.wikipedia.org",
            "headers": {"User-Agent": self.user_agent},
            "timeout": self.timeout,
        }
        if self.transport is not None:
            kwargs["transport"] = self.transport
        return httpx.AsyncClient(**kwargs)


def _extract_wikilinks(wikitext: str) -> tuple[str, ...]:
    """Return wikilink targets in source order, deduplicated.

    Skips ``File:`` and ``Category:`` prefixes. Display text after ``|`` is
    discarded; section anchors after ``#`` are discarded.
    """
    seen: set[str] = set()
    out: list[str] = []
    for match in _WIKILINK_RE.finditer(wikitext):
        target = match.group(1).strip()
        if not target or target in seen or is_ref_marker(target):
            continue
        seen.add(target)
        out.append(target)
    return tuple(out)


def _langlink_query(titles: list[str], target_lang: str) -> dict[str, str]:
    return {
        "action": "query",
        "prop": "langlinks",
        "lllang": target_lang,
        "lllimit": "max",
        "titles": "|".join(titles),
        "redirects": "1",
        "format": "json",
        "formatversion": "2",
    }


def _from_to(raw: Any) -> dict[str, str]:
    """``[{"from": a, "to": b}, ...]`` (normalized, redirects) as a dict."""
    if not isinstance(raw, list):
        return {}
    return {
        entry["from"]: entry["to"]
        for entry in raw
        if isinstance(entry, dict)
        and isinstance(entry.get("from"), str)
        and isinstance(entry.get("to"), str)
    }


def _page_langlink(page: Any) -> tuple[str, str] | None:
    """``(page title, linked title)`` for a page that has a langlink."""
    if not isinstance(page, dict):
        return None
    title, links = page.get("title"), page.get("langlinks")
    if not isinstance(title, str) or not isinstance(links, list) or not links:
        return None
    first = links[0]
    linked = first.get("title") if isinstance(first, dict) else None
    return (title, linked) if isinstance(linked, str) and linked else None


def _map_link_titles(batch: list[str], payload: Any) -> dict[str, str]:
    """Map each title in ``batch`` to its linked title, following normalization and redirects."""
    query = payload.get("query") if isinstance(payload, dict) else None
    if not isinstance(query, dict):
        return {}
    normalized = _from_to(query.get("normalized"))
    redirects = _from_to(query.get("redirects"))
    pages = query.get("pages")
    linked = dict(
        pair for pair in map(_page_langlink, pages if isinstance(pages, list) else []) if pair
    )
    out: dict[str, str] = {}
    for original in batch:
        final = normalized.get(original, original)
        final = redirects.get(final, final)
        if final in linked:
            out[original] = linked[final]
    return out
