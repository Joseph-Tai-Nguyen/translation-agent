"""Pluggable AI provider protocol for Translate Mate."""

from __future__ import annotations

from typing import Protocol

from translate_mate.ai.schemas import (
    ProviderHealth,
    ReplyRequest,
    ReplySuggestionSet,
    TranslationRequest,
    TranslationResult,
)


class AIProvider(Protocol):
    """Abstract async interface implemented by AgyCliProvider and test doubles."""

    async def translate(self, request: TranslationRequest) -> TranslationResult:
        """Translate a selected word, sentence, or paragraph."""
        ...

    async def suggest_replies(self, request: ReplyRequest) -> ReplySuggestionSet:
        """Generate contextual reply templates for an email, chat, or note."""
        ...

    async def health_check(self) -> ProviderHealth:
        """Verify that the underlying AI backend (e.g., agy CLI) is ready."""
        ...
