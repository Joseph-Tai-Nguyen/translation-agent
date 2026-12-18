# Translate Mate (`translation-agent`)

A cross-platform desktop live translation and smart reply assistant — inspired by **Mate Translate**, built for **native desktop apps** (Microsoft Outlook, Teams, Excel, Adobe PDF, Notepad, Apple Preview, Sublime Text, and more) and powered behind the scenes by **Antigravity CLI (`agy`)**.

Select any word, sentence, or paragraph anywhere on your desktop to trigger a lightweight floating **Translate Mate** button and compact popup that translates the text instantly (e.g., English → Vietnamese) and suggests contextual reply templates for emails and chats.

---

## Core Capabilities

- **Universal Desktop Selection Capture**: Works across Outlook, Microsoft Teams, Excel, Adobe Acrobat/PDF, Notepad, Apple Preview, Sublime Text, browsers, and other Windows/macOS apps.
- **Floating Trigger + Compact Popup ("Mate Translate" UX)**: Highlight text → click the subtle floating badge near your cursor (or press the global hotkey) → view a clean, always-on-top mini popup without losing focus on your work.
- **Smart Translation Modes**:
  - **Word / Phrase Mode**: Contextual definition, phonetic pronunciation, part of speech, and usage nuance.
  - **Sentence / Paragraph Mode**: Natural, domain-aware translation (business email, chat, spreadsheet note, technical doc) with streaming output.
- **Contextual Reply Template Suggestions**: Detects email/chat context and suggests ready-to-send reply templates (e.g., Professional, Friendly, Concise, Polite Decline, Follow-up) with dual-language explanations so you know the exact tone before replying.
- **Antigravity CLI (`agy`) AI Backend**: Runs AI inference through local Antigravity CLI behind a clean `AIProvider` interface (with optional support for the Antigravity Python SDK or custom providers).
- **Privacy & Clipboard Safety**: Restores your clipboard if fallback capture is needed; keeps history local and configurable.

---

## Project Structure

```text
translation-agent/
├── AGENTS.md                       # Shared canonical instructions for AI coding agents
├── GEMINI.md                       # Antigravity-specific instructions & memory entrypoint
├── CLAUDE.md                       # Claude Code-specific instructions & memory entrypoint
├── project_context.md              # Living product vision, architecture & platform context
├── requirements.md                 # Functional, non-functional & app compatibility specs
├── README.md                       # Project overview & quickstart
├── pyproject.toml                  # Python package config, dependencies & tooling
├── config/
│   └── default_config.yaml         # Default language pairs, hotkeys, tones & CLI settings
├── .agents/                        # Antigravity workspace customizations & agent memory
│   ├── memory/
│   │   └── decisions.md            # Persistent architectural & app-quirk decision log
│   ├── rules/
│   │   ├── platform-capture.md     # Windows UIA / macOS Accessibility & clipboard rules
│   │   └── agy-backend.md          # Safe Antigravity CLI invocation & schema rules
│   └── skills/
│       ├── dev-workflow/SKILL.md   # Feature build, test & verification runbook
│       └── prompt-tuning/SKILL.md  # Translation & reply prompt evaluation workflow
├── .claude/                        # Claude Code workspace config & slash commands
│   ├── settings.json               # Project defaults for Claude Code
│   └── commands/
│       ├── implement-feature.md    # End-to-end requirement implementation workflow
│       └── review-pr.md            # Safety & cross-platform code review checklist
├── docs/
│   ├── architecture.md             # Component, threading & data-flow architecture
│   ├── prompts-spec.md             # Prompt templates & JSON output schemas
│   └── adr/
│       └── 001-tech-stack.md       # Tech stack rationale (Python + PySide6 + agy CLI)
├── scripts/
│   └── check_env.py                # Environment & Antigravity CLI health check script
├── src/
│   └── translate_mate/             # Main application package
│       ├── app.py                  # Desktop app & system tray entry point
│       ├── config/                 # Pydantic settings & YAML loader
│       ├── capture/                # OS text selection hooks (Windows/macOS/fallback)
│       ├── ai/                     # Antigravity CLI provider, prompts & response schemas
│       ├── services/               # Translation, reply suggestion & SQLite cache services
│       └── ui/                     # Floating trigger, popup window, reply panel & tray
└── tests/
    ├── unit/                       # Pure unit tests (mocks for OS capture & agy CLI)
    ├── integration/                # End-to-end provider & UI integration tests
    └── fixtures/
        └── sample_inputs.json      # Realistic Outlook/Teams/Excel/PDF test cases
```

---

## Planned Setup & Usage

> **Status**: Project architecture and AI-agent workspace scaffolding are initialized; core modules in `src/translate_mate/` are ready for implementation following [`requirements.md`](requirements.md).

### Prerequisites

- **Python 3.11+**
- **Antigravity CLI (`agy`)** installed and authenticated (run `agy --help` to verify)
- **Windows 10/11** (UI Automation) or **macOS 13+** (Accessibility permission required for global selection capture)

### Local Development Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Install editable package with dev tools (and OS extras)
pip install -e ".[dev,windows]"   # Windows
# or:
pip install -e ".[dev,macos]"     # macOS

# 3. Verify environment & Antigravity CLI availability
python scripts/check_env.py

# 4. Run tests & linting
pytest
ruff check src tests
```

---

## Working with AI Coding Agents

This repository is pre-configured for seamless collaboration across **Antigravity** and **Claude Code**:

- **Antigravity** automatically loads `GEMINI.md`, `AGENTS.md`, `.agents/rules/`, and `.agents/skills/`.
- **Claude Code** automatically loads `CLAUDE.md`, `AGENTS.md`, and `.claude/commands/`.
- **Shared Memory & Specs**: Keep [`project_context.md`](project_context.md), [`requirements.md`](requirements.md), and [`.agents/memory/decisions.md`](.agents/memory/decisions.md) updated as architectural decisions evolve.
