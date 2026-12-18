# Project Context — Translate Mate (`translation-agent`)

> **Living Document**: Read this file before planning or implementing any feature. Update it whenever major architectural decisions, supported platforms, or milestone statuses change.

---

## 1. Product Vision

Desktop knowledge workers constantly read and respond to messages, documents, and spreadsheets across disparate native apps — **Microsoft Outlook**, **Microsoft Teams**, **Excel**, **Adobe Acrobat / PDF**, **Notepad**, **Apple Preview**, and **Sublime Text** — often in a second language (for example, receiving English emails or chats and wanting quick Vietnamese comprehension plus natural English replies).

Browser extensions like **Mate Translate** make in-browser translation effortless via a tiny floating popup right next to highlighted text, but they stop working the moment the user switches to a desktop email client, PDF viewer, spreadsheet, or code/text editor.

**Translate Mate** brings the **Mate Translate** experience to the entire desktop and pairs it with **AI-powered reply template generation**, driven behind the scenes by **Antigravity CLI (`agy`)**.

### Core User Flow

1. User highlights a **word**, **sentence**, or **paragraph** in any desktop app (e.g., an English email in Microsoft Outlook or a chat in Microsoft Teams).
2. A subtle, non-stealing **Floating Trigger** (small Translate Mate icon/pill) appears near the end of the selection (alternatively, the user presses a global hotkey such as `Ctrl+Shift+T` / `Cmd+Shift+T`).
3. Clicking the trigger opens a compact, always-on-top **Translate Mate Popup** anchored near the selection:
   - **Translation Tab / Section**: Auto-detects source language (e.g., English) and renders a clear, contextual translation (e.g., Vietnamese). Single words show dictionary-style info (phonetics, part of speech, contextual meaning); sentences/paragraphs show fluent translation with tone notes.
   - **Reply Suggestions Tab / Section**: Recognizes whether the selection came from an email, chat, or note, and proposes 2–4 actionable reply templates (e.g., *Professional*, *Friendly*, *Concise*, *Polite Decline*) in the conversation's language alongside a brief native-language summary of what each reply says.
4. User clicks **Copy** (translation or reply template) or pins the popup for reference, and returns immediately to their workflow.

---

## 2. Target Applications & Platform Capture Strategy

Desktop applications expose selected text very differently across OSes and UI toolkits. The capture subsystem **must** use a layered strategy so every target app works reliably without corrupting the user's clipboard.

| Target Application | OS | Primary Capture Method | Fallback Method | Context Type Detected |
| :--- | :--- | :--- | :--- | :--- |
| **Microsoft Outlook** | Windows / macOS | UI Automation (`TextPattern`) / `AXSelectedText` | Clipboard-safe `Ctrl/Cmd+C` | `email` |
| **Microsoft Teams** | Windows / macOS | Electron Accessibility (`UIA` / `AXUIElement`) | Clipboard-safe `Ctrl/Cmd+C` | `chat` |
| **Microsoft Excel** | Windows / macOS | UIA cell / formula bar value | Clipboard-safe `Ctrl/Cmd+C` | `spreadsheet_note` |
| **Adobe Acrobat / PDF** | Windows / macOS | Accessibility (often disabled/partial) | Clipboard-safe `Ctrl/Cmd+C` | `document` |
| **Notepad** | Windows | UI Automation (`TextPattern`) | Clipboard-safe `Ctrl+C` | `note` |
| **Apple Preview** | macOS | `AXUIElement` (`AXSelectedText`) | Clipboard-safe `Cmd+C` | `document` |
| **Sublime Text** | macOS / Windows | Custom canvas (no standard AX text) | Clipboard-safe `Cmd/Ctrl+C` | `code_or_note` |
| **Browsers / Slack / VS Code** | Windows / macOS | Accessibility APIs | Clipboard-safe `Ctrl/Cmd+C` | Inferred by window title |

### Critical Capture Principle: Never Destroy the User's Clipboard

When the fallback (`Ctrl+C` / `Cmd+C`) path runs:
1. Snapshot the existing clipboard payload (text/formats) and clipboard sequence number.
2. Send synthetic copy keystroke after verifying modifier keys are released.
3. Wait briefly (bounded timeout, e.g., 120–200ms) for the clipboard sequence number to increment.
4. Read the newly copied text.
5. **Restore the user's previous clipboard contents** immediately afterward.

---

## 3. High-Level Architecture

```mermaid
flowchart LR
    subgraph OS["OS Desktop Layer (Windows / macOS)"]
        APP["Active App\n(Outlook, Teams, Excel, PDF,\nNotepad, Preview, Sublime)"]
        HOOK["Selection & Hotkey Listener\n(Mouse Drag / Double-Click / Hotkey)"]
        META["Active Window Inspector\n(App Name + Window Title)"]
    end

    subgraph CORE["Translate Mate App (Python 3.11+ / PySide6)"]
        CAP["Selection Capture Engine\n(Native Accessibility → Clipboard Fallback)"]
        CTX["Context Detector\n(Email / Chat / Doc / Note)"]
        SVC["Translation & Reply Orchestrator\n(Async Worker + SQLite Cache)"]
        UI["Overlay UI\n(Floating Trigger → Compact Popup\n+ Reply Templates + System Tray)"]
    end

    subgraph AI["AI Backend Layer"]
        PROV["AIProvider Interface"]
        AGY["Antigravity CLI Adapter\n(subprocess: agy ...)"]
        SDK["Optional: Antigravity Python SDK\n(google-antigravity)"]
    end

    APP --> HOOK
    APP --> META
    HOOK --> CAP
    META --> CTX
    CAP --> UI
    UI -->|User clicks trigger / hotkey| SVC
    CTX --> SVC
    SVC --> PROV
    PROV --> AGY
    PROV -. optional .-> SDK
    SVC -->|Streaming / Structured JSON| UI
```

---

## 4. Tech Stack & Key Decisions

See [`docs/adr/001-tech-stack.md`](docs/adr/001-tech-stack.md) for the full decision record.

- **Runtime & Language**: Python 3.11+ (aligned with repository setup, strong OS automation bindings, clean `asyncio` subprocess handling, and direct compatibility with the `google-antigravity` Python SDK).
- **Desktop Overlay UI**: **PySide6 (Qt6)** — frameless, translucent, non-focus-stealing (`WA_ShowWithoutActivating`), DPI-aware floating popups and native system tray across Windows and macOS.
- **OS Integration**:
  - Windows: `pywin32`, `uiautomation` / `comtypes`, `pynput` (or Win32 low-level hooks).
  - macOS: `pyobjc-framework-Cocoa`, `pyobjc-framework-ApplicationServices` (`AXUIElement`), `pyobjc-framework-Quartz` (`CGEventTap`).
- **AI Engine**: **Antigravity CLI (`agy`)** invoked asynchronously via `asyncio.create_subprocess_exec` (never shell string interpolation), behind an `AIProvider` protocol so users can switch between `agy` CLI, Antigravity Python SDK, or mock providers in tests.
- **Data Validation & Config**: `pydantic` v2 + `PyYAML` (`config/default_config.yaml` + user overrides in OS config dir).
- **Local Cache**: Lightweight SQLite cache (hashed `(source_text, source_lang, target_lang, mode)`) for instant repeat lookups.

---

## 5. Current Project Status & Roadmap

- **Current Phase**: `Phase 0 — Project Scaffolding & Specification` (Completed)
  - Project structure, dual-agent instructions (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`), Antigravity rules/skills/memory, Claude Code commands, requirements, architecture docs, and Python package skeleton are in place.
- **Next Phase**: `Phase 1 — MVP (Core Capture + Antigravity CLI Translation + Popup UI)`
  1. Implement `config/settings.py` and `ai/agy_cli_provider.py` with unit tests and mock provider.
  2. Implement `capture/` (Windows UIA + clipboard-safe fallback first, then macOS `AXUIElement`).
  3. Implement `ui/floating_trigger.py`, `ui/popup_window.py`, and `ui/tray.py`.
  4. Wire end-to-end translation flow (English ↔ Vietnamese default) and verify on Outlook, Teams, Notepad, and PDF.
- **Phase 2 — Smart Reply Templates & Context Awareness**
  - Implement `context_detector.py`, `reply_service.py`, and `ui/reply_panel.py` with tone selectors and dual-language previews.
- **Phase 3 — Polish, macOS Parity & Packaging**
  - Verify Apple Preview & Sublime Text on macOS, add glossary/history drawer, streaming UI polish, and build distributable binaries (PyInstaller / Briefcase).

---

## 6. Key References

- [`requirements.md`](requirements.md) — Detailed functional/non-functional requirements and acceptance criteria.
- [`docs/architecture.md`](docs/architecture.md) — Threading model, event flow, and component contracts.
- [`docs/prompts-spec.md`](docs/prompts-spec.md) — Prompt templates and strict JSON response schemas.
- [`.agents/memory/decisions.md`](.agents/memory/decisions.md) — Running log of design choices, app quirks, and open questions.
