# System Architecture — Translate Mate

This document describes the component boundaries, threading model, and runtime data flows of **Translate Mate**.

---

## 1. End-to-End Runtime Sequence

```mermaid
sequenceDiagram
    actor User
    participant App as Active Desktop App (Outlook/Teams/PDF/etc.)
    participant Hook as Capture Listener (OS Thread)
    participant Trigger as FloatingTrigger (Qt UI)
    participant Popup as PopupWindow (Qt UI)
    participant Service as Translation & Reply Services (Async Worker)
    participant Cache as SQLite Cache
    participant Agy as Antigravity CLI (agy subprocess)

    User->>App: Selects word / sentence / paragraph
    Hook->>App: Read selection (UIA / AXUIElement -> Clipboard fallback)
    Hook->>Trigger: Emit SelectionEvent(text, cursor_pos, app_context)
    Trigger-->>User: Show non-focus-stealing badge near cursor

    User->>Trigger: Clicks badge (or presses global hotkey)
    Trigger->>Popup: Open compact popup anchored near selection
    Popup->>Service: request_translation(SelectionEvent, target_lang)

    Service->>Cache: Lookup (hash(text), target_lang, mode)
    alt Cache Hit
        Cache-->>Service: Cached TranslationResult
        Service-->>Popup: Render immediately (< 50ms)
    else Cache Miss
        Service->>Agy: Spawn async subprocess (stdin = structured prompt)
        Agy-->>Service: Structured JSON output
        Service->>Cache: Store TranslationResult
        Service-->>Popup: Render translation + nuance notes
    end

    opt User views Reply Suggestions (or auto-enabled for email/chat)
        Popup->>Service: request_replies(text, context, tone, custom_intent)
        Service->>Agy: Spawn async subprocess (reply prompt)
        Agy-->>Service: ReplySuggestionSet JSON (3 templates + native previews)
        Service-->>Popup: Render copyable reply cards
    end
```

---

## 2. Threading & Concurrency Model

A responsive desktop utility **must never freeze the UI or lag global mouse/keyboard events**. Translate Mate isolates responsibilities into three execution contexts:

1. **Qt Main Thread (`PySide6` Event Loop)**
   - Owns `FloatingTrigger`, `PopupWindow`, `ReplyPanel`, and `SystemTray`.
   - Receives typed signals (`selection_captured`, `translation_ready`, `replies_ready`, `error_occurred`).
   - Performs zero blocking I/O or subprocess waits.
2. **OS Input / Hook Thread (`capture/`)**
   - Listens for selection gestures (mouse drag release / double-click) and global hotkeys (`Ctrl+Shift+T` / `Cmd+Shift+T`).
   - Runs lightweight debouncing and dispatches capture reads without blocking the OS input queue (prevents mouse stutter on Windows/macOS).
3. **Async AI & Cache Worker (`asyncio` Event Loop in dedicated background thread)**
   - Executes `TranslationService`, `ReplyService`, `CacheService`, and `AgyCliProvider` subprocesses.
   - Supports **request cancellation**: whenever a new selection triggers a popup or the popup closes, any previous in-flight `agy` subprocess is cancelled cleanly (`proc.terminate()`).

---

## 3. Core Module Contracts

### `capture/` — Selection & Context Capture
- `CapturedSelection`: Immutable dataclass holding `text`, `cursor_x`, `cursor_y`, `app_name`, `window_title`, `context_type`, and `capture_method` (`accessibility` | `clipboard_fallback`).
- `SelectionCaptureBackend`: Abstract protocol implemented by `WindowsCaptureBackend` (`capture/windows.py`) and `MacOSCaptureBackend` (`capture/macos.py`).
- `ContextDetector` (`capture/context_detector.py`): Maps process/bundle names and window titles to `ContextType` (`email`, `chat`, `spreadsheet_note`, `document`, `code_or_note`, `unknown`).

### `ai/` — Pluggable AI Backend
- `AIProvider` (`ai/base.py`): Async protocol with `translate(...)`, `suggest_replies(...)`, and `health_check()`.
- `AgyCliProvider` (`ai/agy_cli_provider.py`): Default adapter invoking Antigravity CLI (`agy`) via `asyncio.create_subprocess_exec` with `shell=False`, prompt passed via `stdin`, bounded timeouts, and defensive JSON extraction.
- `schemas.py`: Pydantic v2 models (`TranslationRequest`, `TranslationResult`, `WordDetails`, `ReplyRequest`, `ReplySuggestion`, `ReplySuggestionSet`).

### `services/` — Application Orchestration
- `TranslationService`: Applies Smart Flip (e.g., `Auto → Vietnamese`, auto-flipping Vietnamese input to `English`), picks `word` vs `text` mode, checks `CacheService`, and delegates cache misses to `AIProvider`.
- `ReplyService`: Generates channel-aware reply templates (`email` vs `chat`), supporting tone presets and custom native-language user intent.
- `CacheService`: Local SQLite cache keyed by SHA-256 hash of `(normalized_text, target_lang, mode, context_type)`.

### `ui/` — Mate Translate Inspired Overlay
- `FloatingTrigger`: Compact pill button (`Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus`), auto-dismisses on timeout/click/keystroke.
- `PopupWindow`: Compact always-on-top popover with **Translate** and **Reply** sections, language swap, pin toggle, copy buttons, and clean QSS styling (`styles.qss`).
- `SystemTray`: Menu bar / taskbar tray icon for quick language switching, pausing auto-trigger, diagnostics (`agy` status), and quitting.
