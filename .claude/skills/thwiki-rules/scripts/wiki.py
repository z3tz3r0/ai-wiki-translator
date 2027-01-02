"""Read-only Wikipedia lookups for every th.wiki skill: one request at a time, cached, never saves.

Usage (repo root): python -X utf8 -I .claude/skills/thwiki-rules/scripts/wiki.py [--fresh] <command>
  th-title "English title" ...   Thai article linked from an English one
  exists "Thai title" ...        does the th.wiki page exist, and its redirect target
  hits "phrase" ...              exact-phrase result count on th.wiki, top titles
  text th|en "title"             current wikitext
  render FILE "Thai title" [OUT.html]
                                 preview a local file: errors, red links, missing templates

All sessions share one lock and one cache in ~/.cache/thwiki, so parallel agents do not trigger
HTTP 429. Lookups are kept for 6 hours. Use --fresh for the last check before staging an edit.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

try:
    import fcntl
except ImportError:  # Windows: no lock between sessions, requests are still spaced out
    fcntl = None  # type: ignore[assignment]

UA = "wiki-lookup-script/1.0"
MAINTENANCE = "ข้อความบำรุงรักษา"  # hidden CS1 notices, one per citation with a translated date
CACHE = Path.home() / ".cache" / "thwiki"
MAX_AGE = 6 * 3600
SPACING = 1.5  # seconds before each request, inside the lock
TRIES = 6
BATCH = 50  # API limit for titles per query
ERROR_TAG = re.compile(
    r'<(span|strong)[^>]*class="[^"]*error[^"]*"[^>]*>.*?</\1>',
    re.S,
)


def request(lang: str, body: bytes) -> dict[str, Any]:
    url = f"https://{lang}.wikipedia.org/w/api.php"
    req = urllib.request.Request(url, data=body, headers={"User-Agent": UA})  # noqa: S310 · fixed https URL
    for _ in range(TRIES):
        time.sleep(SPACING)
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:  # noqa: S310 · fixed https URL
                data: dict[str, Any] = json.load(resp)
        except urllib.error.HTTPError as err:
            if err.code != 429:
                raise
            time.sleep(min(int(err.headers.get("Retry-After") or 20), 60))
            continue
        if "error" in data:
            raise SystemExit(f"API error: {data['error'].get('info', data['error'])}")
        return data
    raise SystemExit("rate limited, try again later")


def api(lang: str, fresh: bool = False, **params: Any) -> dict[str, Any]:
    query = {**params, "format": "json", "formatversion": 2}
    body = urllib.parse.urlencode(sorted(query.items())).encode()
    path = CACHE / (hashlib.sha256(lang.encode() + b"?" + body).hexdigest() + ".json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / "lock").open("w") as lock:
        if fcntl:
            fcntl.flock(lock, fcntl.LOCK_EX)
        if not fresh and path.exists() and time.time() - path.stat().st_mtime < MAX_AGE:
            cached: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
            return cached
        data = request(lang, body)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data


def print_pages(lang: str, titles: list[str], fresh: bool) -> None:
    """Thai link of each English title, or whether each Thai title exists."""
    extra = {"prop": "langlinks", "lllang": "th", "lllimit": 500} if lang == "en" else {}
    for start in range(0, len(titles), BATCH):
        batch = "|".join(titles[start : start + BATCH])
        result = api(lang, fresh, action="query", titles=batch, redirects=1, **extra)["query"]
        for hop in result.get("redirects", []):
            print("redirect", hop["from"], "->", hop["to"])
        for page in result["pages"]:
            if lang == "th":
                print(page["title"], "MISSING" if page.get("missing") else "exists")
            elif page.get("missing"):
                print(page["title"], "=> NO SUCH ENGLISH PAGE")
            else:
                links = page.get("langlinks")
                print(page["title"], "=>", links[0]["title"] if links else "NO THAI ARTICLE")


def print_hits(phrases: list[str], fresh: bool) -> None:
    for phrase in phrases:
        result = api(
            "th",
            fresh,
            action="query",
            list="search",
            srsearch=f'"{phrase}"',
            srlimit=5,
            srinfo="totalhits",
            srprop="",
        )["query"]
        print(
            phrase, "=", result["searchinfo"]["totalhits"], [r["title"] for r in result["search"]]
        )


def print_text(lang: str, title: str, fresh: bool) -> None:
    page = api(
        lang,
        fresh,
        action="query",
        titles=title,
        redirects=1,
        prop="revisions",
        rvprop="content",
        rvslots="main",
    )["query"]["pages"][0]
    if page.get("missing"):
        raise SystemExit(f"{lang}:{title} does not exist")
    print(page["revisions"][0]["slots"]["main"]["content"])


def plain(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def render(path: str, title: str, out: str | None) -> None:
    page = api(
        "th",
        True,
        action="parse",
        title=title,
        text=Path(path).read_text(encoding="utf-8"),
        contentmodel="wikitext",
        prop="text|links|templates|categories|parsewarnings",
        disablelimitreport=1,
    )["parse"]
    if out:
        Path(out).write_text(page["text"], encoding="utf-8")
    warnings = [plain(w) for w in page.get("parsewarnings") or []]
    shown = [w for w in warnings if MAINTENANCE not in w]
    print("warnings:", shown, f"· {len(warnings) - len(shown)} hidden citation maintenance notices")
    print("errors:", [plain(m.group(0))[:200] for m in ERROR_TAG.finditer(page["text"])])
    print("missing links:", [x["title"] for x in page["links"] if not x.get("exists")])
    print("missing templates:", [x["title"] for x in page["templates"] if not x.get("exists")])
    print("categories:", [c["category"] for c in page["categories"]])


def main(argv: list[str]) -> None:
    fresh = "--fresh" in argv
    match [a for a in argv if a != "--fresh"]:
        case ["th-title", *titles] if titles:
            print_pages("en", titles, fresh)
        case ["exists", *titles] if titles:
            print_pages("th", titles, fresh)
        case ["hits", *phrases] if phrases:
            print_hits(phrases, fresh)
        case ["text", ("th" | "en") as lang, title]:
            print_text(lang, title, fresh)
        case ["render", path, title]:
            render(path, title, None)
        case ["render", path, title, out]:
            render(path, title, out)
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
