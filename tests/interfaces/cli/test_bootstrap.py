"""Tests for environment wiring in `app.interfaces.cli.bootstrap`."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.infrastructure.gemini_genai import GeminiAssistantAdapter
from app.infrastructure.self_consistent_llm import SelfConsistentLLMTranslator
from app.interfaces.cli import bootstrap


def _pool_retries(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> int:
    monkeypatch.setenv("GEMINI_API_KEYS", "fake-key-1,fake-key-2")
    use_case = bootstrap.build_translate_use_case(output_dir=tmp_path)
    assert isinstance(use_case.llm, SelfConsistentLLMTranslator)
    assert isinstance(use_case.llm.inner, GeminiAssistantAdapter)
    return use_case.llm.inner.pool.max_retries


def test_gemini_retries_default_to_one(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("WIKI_TRANSLATOR_GEMINI_RETRIES", raising=False)
    assert _pool_retries(monkeypatch, tmp_path) == 1


def test_gemini_retries_come_from_the_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("WIKI_TRANSLATOR_GEMINI_RETRIES", "6")
    assert _pool_retries(monkeypatch, tmp_path) == 6
