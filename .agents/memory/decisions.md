# Persistent Agent Memory & Decision Log

> Shared memory file maintained by both **Antigravity** and **Claude Code** sessions. Record architectural choices, discovered desktop-app quirks, and open questions here so future sessions never repeat investigation work.

---

## Architectural Decisions

### 2026-12-02 — Initial Architecture & Dual-Agent Workspace
- **Tech Stack**: Selected **Python 3.11+ + PySide6 (Qt6)** with OS-native capture adapters (`windows.py`, `macos.py`) and `AgyCliProvider` for Antigravity CLI (`agy`). Rationale documented in [`docs/adr/001-tech-stack.md`](../../docs/adr/001-tech-stack.md).
- **AI Backend Contract**: All translation and reply-suggestion calls go through an async `AIProvider` protocol. `AgyCliProvider` is the default implementation using `asyncio.create_subprocess_exec` (`shell=False`) with configurable executable path (`AGY_CLI_PATH` or `config/default_config.yaml`), structured JSON prompting, and cancellation support.
- **Smart Flip Default**: Default language pair is `Auto → Vietnamese`, automatically flipping to `Vietnamese → English` when the selected source text is already Vietnamese (user-configurable).
- **Dual-Agent Sync**: `AGENTS.md` is the canonical rule set; `GEMINI.md` (Antigravity) and `CLAUDE.md` (Claude Code) stay thin and point to shared docs and this memory file.

---

## Known Desktop App Quirks (To Verify During Implementation)

- **Microsoft Outlook (Windows)**: Classic Outlook uses Word's `RichEdit`/WordEditor controls (`TextPattern` works well); New Outlook uses WebView2 (Electron/Chromium Accessibility tree). Both must be tested.
- **Microsoft Excel**: Synthetic `Ctrl+C` while a user is editing a cell triggers Excel's marching-ants copy state. Prefer UI Automation value extraction first, or trigger clipboard fallback only on explicit hotkey when Excel is focused.
- **Adobe Acrobat / PDF**: Accessibility tree may be disabled by default in Acrobat; clipboard-preserving fallback is primary. Scanned PDFs yield empty text and must show a helpful non-error hint.
- **Sublime Text (macOS / Windows)**: Uses a custom UI renderer without standard `AXSelectedText` / `TextPattern`; clipboard-preserving fallback is required.
- **Apple Preview (macOS)**: Requires macOS Accessibility permission (`System Settings → Privacy & Security → Accessibility`) for `AXUIElement` and `CGEventTap`.

---

## Open Questions / Next Decisions

1. **Exact `agy` Non-Interactive CLI Flags**: Confirm the exact headless/single-shot flag syntax supported by the user's installed `agy` CLI version (`agy --help` / `https://antigravity.google/docs/cli/reference.md`) before finalizing `AgyCliProvider._build_command()` (and keep the command template configurable in `default_config.yaml`).
2. **Streaming vs JSON Mode**: Decide whether to stream raw translated text first for fastest Time-To-First-Token, then fetch structured reply templates asynchronously in a second lightweight call (recommended for perceived speed!).
3. **Global Hotkey Library on macOS**: Evaluate `CGEventTap` vs `Carbon` / `pynput` for reliable hotkey registration under macOS 13+ Gatekeeper/Accessibility permissions.
