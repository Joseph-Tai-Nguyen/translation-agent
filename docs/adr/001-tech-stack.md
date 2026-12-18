# ADR-001: Primary Technology Stack (Python 3.11+ & PySide6 + Antigravity CLI)

- **Status**: Accepted
- **Date**: 2026-12-02

## Context
Translate Mate must:
1. Detect text selection globally across native Windows & macOS desktop apps (Outlook, Teams, Excel, Adobe PDF, Notepad, Apple Preview, Sublime Text).
2. Render lightweight, frameless, non-focus-stealing floating triggers and compact always-on-top popups on multi-monitor / high-DPI screens.
3. Run AI translation and reply-template generation via **Antigravity CLI (`agy`)** (and optionally the Antigravity Python SDK).
4. Enable fast iteration by both human developers and AI coding agents (Antigravity & Claude Code).

## Decision
Use **Python 3.11+** with **PySide6 (Qt6)** for the desktop overlay UI, isolated OS-native capture modules (`pywin32`/`uiautomation` on Windows; `pyobjc` `AXUIElement`/`Quartz` on macOS), **Pydantic v2** for schemas/config, **SQLite** for caching, and **`asyncio` subprocesses** to invoke **Antigravity CLI (`agy`)**.

## Rationale
- **Alignment with Repository**: The workspace was initialized as a Python repository (`.gitignore`).
- **Native OS Accessibility Support**: Python has mature bindings for both Windows UI Automation (`comtypes`/`uiautomation`/`pywin32`) and macOS Accessibility (`pyobjc-framework-ApplicationServices` / `Quartz`).
- **Non-Focus-Stealing Floating Overlays**: Qt6 (`PySide6`) provides rock-solid cross-platform control over `FramelessWindowHint`, `WindowStaysOnTopHint`, `WindowDoesNotAcceptFocus`, `WA_ShowWithoutActivating`, high-DPI scaling, and native system tray icons.
- **Native Antigravity Integration**: Invoking `agy` via `asyncio.create_subprocess_exec` is straightforward, and Python also gives a zero-friction upgrade path to the official `google-antigravity` Python SDK (`pip install google-antigravity`) if streaming agent sessions are desired in Phase 2+.

## Alternatives Considered
- **Tauri (Rust + Web UI)**: Smaller binary footprint, but steeper dual-language complexity (Rust + TypeScript) and more friction iterating on Windows UIA / macOS AX bindings during MVP.
- **Electron**: Heavier RAM footprint (>200 MB idle) for an always-running background utility tray app.

## Consequences
- Packaging for end users will use **PyInstaller** or **Briefcase** in Milestone 5.
- OS-specific capture dependencies are declared as optional extras (`pip install -e ".[windows]"` or `".[macos]"`) so unit tests run cleanly on any OS.
