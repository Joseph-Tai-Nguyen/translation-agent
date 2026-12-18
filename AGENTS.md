# AGENTS.md — Canonical AI Agent Guidelines for Translate Mate

This file is the **single source of truth** for all AI coding agents (Antigravity, Claude Code, and others) working in this repository (`translation-agent`).

---

## 1. Project Snapshot

- **Product**: **Translate Mate** — a cross-platform (Windows & macOS) desktop live translation and smart reply assistant inspired by Mate Translate.
- **Target Apps**: Microsoft Outlook, Microsoft Teams, Excel, Adobe Acrobat/PDF, Notepad, Apple Preview, Sublime Text, and general desktop apps.
- **Core Loop**: Highlight text in any app → non-focus-stealing floating trigger badge (or hotkey) → compact always-on-top popup showing live translation (default: English ↔ Vietnamese) + contextual reply templates.
- **AI Backend**: **Antigravity CLI (`agy`)** behind a pluggable `AIProvider` protocol (optional `google-antigravity` Python SDK adapter).
- **Stack**: Python 3.11+, PySide6 (Qt6), Pydantic v2, SQLite local cache, OS-native Accessibility APIs + clipboard-safe fallback.

### Required Reading Before Implementing Features
1. [`project_context.md`](project_context.md) — Vision, architecture, capture matrix, and roadmap.
2. [`requirements.md`](requirements.md) — Functional/non-functional specs and acceptance criteria.
3. [`docs/architecture.md`](docs/architecture.md) — Threading model, event lifecycle, and module boundaries.
4. [`docs/prompts-spec.md`](docs/prompts-spec.md) — Prompt templates and strict JSON output schemas.
5. [`.agents/memory/decisions.md`](.agents/memory/decisions.md) — Persistent decision log & known OS/app quirks.

---

## 2. Repository Map & Module Ownership

| Path | Responsibility |
| :--- | :--- |
| `src/translate_mate/config/` | Pydantic settings, YAML defaults, user config persistence. |
| `src/translate_mate/capture/` | OS selection capture (`windows.py`, `macos.py`), `clipboard_fallback.py`, and `context_detector.py`. |
| `src/translate_mate/ai/` | `AIProvider` protocol, `AgyCliProvider` subprocess adapter, prompt builders, Pydantic response schemas. |
| `src/translate_mate/services/` | `TranslationService`, `ReplyService`, `CacheService` (SQLite). |
| `src/translate_mate/ui/` | PySide6 `floating_trigger.py`, `popup_window.py`, `reply_panel.py`, `tray.py`, `styles.qss`. |
| `tests/unit/` | Fast, deterministic tests with mocked OS hooks and mocked `AIProvider`. |
| `tests/integration/` | Integration tests for `AgyCliProvider`, cache, and Qt widgets (`pytest-qt`). |

---

## 3. Non-Negotiable Engineering Rules

### Architecture & Threading
- **Never block the Qt UI thread**: All `agy` CLI subprocess calls, cache I/O, and capture fallbacks must run asynchronously (worker threads / `asyncio` bridge) and communicate with Qt widgets via signals/slots.
- **Strict OS Isolation**: Never import `win32*`, `comtypes`, `uiautomation`, `AppKit`, or `Quartz` at module top level in cross-platform files. Guard OS imports inside `capture/windows.py` and `capture/macos.py` and select adapters via `sys.platform`.
- **Clean Provider Boundary**: UI and services depend only on `AIProvider` (`src/translate_mate/ai/base.py`), never directly on `AgyCliProvider` internals.

### Safety, Privacy & UX Hygiene
- **Clipboard Preservation**: Any clipboard fallback capture (`Ctrl+C` / `Cmd+C`) MUST snapshot existing clipboard state first and restore it immediately after reading.
- **No Focus Stealing**: The floating trigger badge MUST NOT steal focus from the user's active desktop app (`Qt.WindowDoesNotAcceptFocus` / `WA_ShowWithoutActivating`).
- **No Shell Injection**: Always invoke `agy` with `asyncio.create_subprocess_exec(executable, *args)` (`shell=False`). Never interpolate user-selected text into a shell command string — pass prompts via stdin or safely separated arguments.
- **Privacy in Logs**: Never log full selected email/chat content at `INFO` or higher log levels (log character count, language pair, and latency only).
- **Skip Secure Fields**: Never capture text from password inputs or excluded apps.

### Code Style & Quality
- Python 3.11+ with full type annotations (`from __future__ import annotations`, `mypy` clean).
- Format and lint with `ruff` (`ruff check src tests` and `ruff format --check src tests`).
- Validate all external data (config YAML and AI JSON responses) with **Pydantic v2** models.
- Keep functions small, cohesive, and testable without requiring live Outlook/Teams/GUI sessions.

---

## 4. Verification Commands

Run these checks after code changes:

```bash
# Lint & format check
ruff check src tests
ruff format --check src tests

# Type check
mypy src

# Unit tests (fast, cross-platform, no live agy or OS GUI required)
pytest tests/unit

# Environment & Antigravity CLI check
python scripts/check_env.py
```

---

## 5. Persistent Memory Protocol

When you make an important architectural trade-off, discover an OS/application quirk (e.g., New Outlook WebView2 vs Classic Outlook, Excel cell editing, Adobe PDF, macOS Accessibility permissions), or resolve an open requirement:
1. Append a concise, dated entry to [`.agents/memory/decisions.md`](.agents/memory/decisions.md).
2. Update `project_context.md` (Section 5: Status & Roadmap) when a milestone or module status changes.
