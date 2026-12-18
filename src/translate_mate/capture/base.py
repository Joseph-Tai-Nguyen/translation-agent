"""Core selection-capture data structures and OS backend protocol."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class ContextType(StrEnum):
    """Detected source application/message category for translation & replies."""

    EMAIL = "email"
    CHAT = "chat"
    SPREADSHEET_NOTE = "spreadsheet_note"
    DOCUMENT = "document"
    CODE_OR_NOTE = "code_or_note"
    UNKNOWN = "unknown"


class CaptureMethod(StrEnum):
    """Mechanism used to extract the selected text."""

    ACCESSIBILITY = "accessibility"
    CLIPBOARD_FALLBACK = "clipboard_fallback"
    MANUAL = "manual"


@dataclass(frozen=True, slots=True)
class CapturedSelection:
    """Immutable snapshot of text selected by the user in any desktop app."""

    text: str
    cursor_x: int
    cursor_y: int
    app_name: str = ""
    window_title: str = ""
    context_type: ContextType = ContextType.UNKNOWN
    capture_method: CaptureMethod = CaptureMethod.ACCESSIBILITY


class SelectionCaptureBackend(Protocol):
    """OS-specific selection capture interface (Windows UIA / macOS AXUIElement)."""

    def capture_current_selection(self) -> CapturedSelection | None:
        """Capture currently selected text from the active foreground window."""
        ...

    def is_secure_input_focused(self) -> bool:
        """Return True if the active control is a password or secure input field."""
        ...
