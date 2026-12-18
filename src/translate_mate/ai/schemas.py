"""Pydantic v2 request and response schemas for AI translation and reply suggestions."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from translate_mate.capture.base import ContextType

TranslationMode = Literal["word", "text"]
ReplyTone = Literal["professional", "friendly", "concise", "polite_decline", "clarify"]


class WordExample(BaseModel):
    """Bilingual usage example for word/phrase mode."""

    source: str
    translated: str


class WordDetails(BaseModel):
    """Dictionary-style breakdown returned when translating a word or short phrase."""

    phonetic: str | None = None
    part_of_speech: str | None = None
    definitions: list[str] = Field(default_factory=list)
    examples: list[WordExample] = Field(default_factory=list)


class TranslationRequest(BaseModel):
    """Normalized request payload passed to an AIProvider."""

    text: str = Field(min_length=1)
    source_lang: str = "auto"
    target_lang: str = "vi"
    mode: TranslationMode = "text"
    context_type: ContextType = ContextType.UNKNOWN


class TranslationResult(BaseModel):
    """Structured translation output rendered in the Translate Mate popup."""

    detected_source_lang: str
    target_lang: str
    mode: TranslationMode
    translated_text: str
    nuance_note: str | None = None
    word_details: WordDetails | None = None
    from_cache: bool = False


class ReplyRequest(BaseModel):
    """Input payload for generating contextual email/chat reply templates."""

    source_text: str = Field(min_length=1)
    context_type: ContextType = ContextType.EMAIL
    reply_lang: str = "en"
    explanation_lang: str = "vi"
    preferred_tone: ReplyTone | None = None
    user_intent: str | None = None
    max_suggestions: int = Field(default=3, ge=1, le=5)


class ReplySuggestion(BaseModel):
    """Single actionable reply template with a native-language explanation."""

    id: str
    tone: ReplyTone
    label: str
    subject: str | None = None
    body: str
    native_explanation: str


class ReplySuggestionSet(BaseModel):
    """Collection of suggested replies for an email, chat, or note."""

    context_type: ContextType
    reply_lang: str
    explanation_lang: str
    suggestions: list[ReplySuggestion] = Field(default_factory=list)


class ProviderHealth(BaseModel):
    """Diagnostic status returned by AIProvider.health_check()."""

    ok: bool
    provider_name: str
    detail: str
