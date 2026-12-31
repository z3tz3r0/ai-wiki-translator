"""Typer CLI · the primary user surface.

Three single-command Typer apps, each wired as its own ``[project.scripts]``
entry point:

* ``wiki-translate <title>`` · translate one Thai article on demand
* ``wiki-translate-queue [--config PATH]`` · run a TOML queue
* ``wiki-list-drafts [--since DATE]`` · list drafts on disk
"""

from __future__ import annotations

import asyncio
import datetime
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Annotated

import typer
from dotenv import load_dotenv

from app.application.dto import Draft, TranslateArticleCommand
from app.application.use_cases.run_queued import parse_queue_toml
from app.interfaces.cli import bootstrap as bootstrap

load_dotenv()


def _configure_logging() -> None:
    """Send INFO+ to stderr with a compact format.

    Set ``WIKI_TRANSLATOR_LOG_LEVEL=DEBUG`` (or any standard logging level)
    to override. Idempotent · re-running has no effect once a handler is set.
    """
    root = logging.getLogger()
    if root.handlers:
        return
    level_name = os.environ.get("WIKI_TRANSLATOR_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s · %(message)s"))
    root.addHandler(handler)
    root.setLevel(level)


_configure_logging()

_DEFAULT_QUEUE_PATH: Path = Path.home() / ".config" / "wiki-translator" / "queue.toml"

translate_app = typer.Typer(add_completion=False, no_args_is_help=True)
translate_queue_app = typer.Typer(add_completion=False)
list_drafts_app = typer.Typer(add_completion=False)
refresh_rules_app = typer.Typer(add_completion=False, no_args_is_help=True)


def _format_draft_summary(draft: Draft) -> str:
    status = "passed" if draft.validation.passed else "REJECTED"
    return (
        f"{status} · {draft.slug} · source={draft.source_lang} · "
        f"words={draft.source_score.word_count} · refs={draft.source_score.ref_count}"
    )


def _print_draft(draft: Draft) -> None:
    typer.echo(_format_draft_summary(draft))
    if not draft.validation.passed:
        for reason in draft.validation.reasons:
            typer.echo(f"  - {reason}")


def _notify_completion(title: str, body: str) -> None:
    """Fire a desktop notification at end of run · best effort, never raises.

    Uses ``notify-send`` (libnotify-bin) on Linux desktops. No-ops silently
    when the binary isn't on PATH or when the spawn fails for any reason
    (e.g. headless server, missing DBus session). Disable with
    ``WIKI_TRANSLATOR_NO_NOTIFY=1``.
    """
    if os.environ.get("WIKI_TRANSLATOR_NO_NOTIFY"):
        return
    if not shutil.which("notify-send"):
        return
    try:
        subprocess.Popen(  # noqa: S603 — fixed argv, no shell
            [
                "notify-send",
                "--app-name=wiki-translator",
                "--icon=dialog-information",
                title,
                body,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


@translate_app.command()
def translate(
    title: Annotated[
        str,
        typer.Argument(help="Thai-Wikipedia article title to translate."),
    ],
    source_lang: Annotated[
        str | None,
        typer.Option(
            "--source-lang",
            help="Force a source language (skips auto picker).",
        ),
    ] = None,
    glossary: Annotated[
        Path | None,
        typer.Option(
            "--glossary",
            help="Path to a `term:translation` glossary file.",
            exists=True,
            dir_okay=False,
            readable=True,
        ),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option(
            "--output-dir",
            help="Override base directory for draft output.",
            file_okay=False,
        ),
    ] = None,
    source_title: Annotated[
        str | None,
        typer.Option(
            "--source-title",
            help="Source article title, for a new Thai article with no langlinks. "
            "Needs --source-lang.",
        ),
    ] = None,
) -> None:
    """Translate one article and write a review-ready draft to disk."""
    try:
        cmd = TranslateArticleCommand(
            title=title,
            source_lang_override=source_lang,
            glossary_path=str(glossary) if glossary is not None else None,
            source_title=source_title,
        )
        use_case = bootstrap.build_translate_use_case(output_dir=output_dir)
        draft = asyncio.run(use_case.execute(cmd))
    except Exception as exc:
        typer.echo(f"error: {exc}", err=True)
        _notify_completion("wiki-translate failed", str(exc))
        raise typer.Exit(code=1) from exc
    _print_draft(draft)
    _notify_completion("wiki-translate done", _format_draft_summary(draft))


@translate_queue_app.command()
def translate_queue(
    config: Annotated[
        Path | None,
        typer.Option(
            "--config",
            help="Path to queue TOML. Defaults to ~/.config/wiki-translator/queue.toml.",
        ),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option(
            "--output-dir",
            help="Override base directory for draft output.",
            file_okay=False,
        ),
    ] = None,
) -> None:
    """Run translations for every entry in a TOML queue."""
    queue_path = config if config is not None else _DEFAULT_QUEUE_PATH
    if not queue_path.is_file():
        typer.echo(f"queue file not found: {queue_path}", err=True)
        raise typer.Exit(code=2)
    text = queue_path.read_text(encoding="utf-8")
    try:
        commands = parse_queue_toml(text)
    except (ValueError, KeyError, TypeError) as exc:
        typer.echo(f"queue parse error: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    if not commands:
        typer.echo("(queue is empty)")
        return
    try:
        use_case = bootstrap.build_translate_use_case(output_dir=output_dir)
    except Exception as exc:
        typer.echo(f"error: {exc}", err=True)
        _notify_completion("wiki-translate-queue failed", str(exc))
        raise typer.Exit(code=1) from exc
    passed = 0
    rejected = 0
    errored = 0
    for cmd in commands:
        try:
            draft = asyncio.run(use_case.execute(cmd))
        except Exception as exc:
            typer.echo(f"error processing {cmd.title!r}: {exc}", err=True)
            errored += 1
            continue
        if draft.validation.passed:
            passed += 1
        else:
            rejected += 1
        _print_draft(draft)
    body = (
        f"{len(commands)} entries · {passed} passed · {rejected} rejected · {errored} errored"
    )
    _notify_completion("wiki-translate-queue done", body)


@list_drafts_app.command()
def list_drafts(
    since: Annotated[
        str | None,
        typer.Option(
            "--since",
            help="Only show drafts on or after YYYY-MM-DD.",
        ),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option(
            "--output-dir",
            help="Override base directory to scan for drafts.",
            file_okay=False,
        ),
    ] = None,
) -> None:
    """List recent drafts on disk · newest first."""
    cutoff: datetime.datetime | None
    if since is None:
        cutoff = None
    else:
        try:
            d = datetime.date.fromisoformat(since)
        except ValueError as exc:
            typer.echo(f"invalid --since {since!r} · expected YYYY-MM-DD")
            raise typer.Exit(code=2) from exc
        cutoff = datetime.datetime(d.year, d.month, d.day)
    try:
        use_case = bootstrap.build_list_drafts_use_case(output_dir=output_dir)
        drafts = asyncio.run(use_case.execute(since=cutoff))
    except Exception as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    if not drafts:
        typer.echo("(no drafts)")
        return
    for draft in drafts:
        typer.echo(f"{draft.when.isoformat()}  {draft.slug}  {draft.dir}")


@refresh_rules_app.command()
def refresh_rules(
    lang: Annotated[
        str | None,
        typer.Option("--lang", help="ISO code of one language to refresh (e.g. 'en')."),
    ] = None,
    all_langs: Annotated[
        bool,
        typer.Option("--all", help="Refresh every supported language."),
    ] = False,
    rules_dir: Annotated[
        Path | None,
        typer.Option(
            "--rules-dir",
            help="Override cache directory (default: ~/.cache/wiki-translator/rules).",
            file_okay=False,
        ),
    ] = None,
) -> None:
    """Scrape th.wiki transliteration rule pages and write per-lang JSON cache."""
    from app.infrastructure.transliteration_rules import LANG_TO_TITLE

    if lang is not None and all_langs:
        typer.echo("error: --lang and --all are mutually exclusive", err=True)
        raise typer.Exit(code=2)
    if all_langs:
        langs: list[str] = sorted(LANG_TO_TITLE)
    elif lang is not None:
        langs = [lang]
    else:
        typer.echo("error: pass --lang <code> or --all", err=True)
        raise typer.Exit(code=2)

    try:
        use_case = bootstrap.build_refresh_rules_use_case(rules_dir=rules_dir)
        results = asyncio.run(use_case.execute(langs))
    except Exception as exc:
        typer.echo(f"error: {exc}", err=True)
        _notify_completion("wiki-refresh-rules failed", str(exc))
        raise typer.Exit(code=1) from exc

    ok = sum(1 for r in results if r.ok)
    bad = len(results) - ok
    for r in results:
        status = "ok" if r.ok else "FAIL"
        target = str(r.path) if r.path else r.error or "?"
        typer.echo(f"{status} · {r.lang} · {target}")
    summary = f"{ok} ok · {bad} failed"
    typer.echo(f"done · {summary}")
    _notify_completion("wiki-refresh-rules done", summary)
