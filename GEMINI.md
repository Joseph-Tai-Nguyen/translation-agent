# GEMINI.md — Antigravity Workspace Instructions

You are working on **Translate Mate** (`translation-agent`) inside **Google Antigravity**.

## Canonical Context & Rules
- Follow all shared project guidelines in [`AGENTS.md`](AGENTS.md).
- Read [`project_context.md`](project_context.md) and [`requirements.md`](requirements.md) before proposing architecture changes or implementing a new milestone.
- Check [`.agents/memory/decisions.md`](.agents/memory/decisions.md) for prior decisions and app-specific quirks, and record new findings there.

## Antigravity Workspace Customizations
This repository includes project-scoped rules and skills under `.agents/`:
- **Rules**:
  - [`.agents/rules/platform-capture.md`](.agents/rules/platform-capture.md) — OS selection capture (Windows UIA, macOS `AXUIElement`), clipboard safety, and focus hygiene.
  - [`.agents/rules/agy-backend.md`](.agents/rules/agy-backend.md) — Antigravity CLI (`agy`) subprocess invocation, structured JSON parsing, cancellation, and error handling.
- **Skills** (load on demand when relevant):
  - `dev-workflow` ([`.agents/skills/dev-workflow/SKILL.md`](.agents/skills/dev-workflow/SKILL.md)) — Implementing features, running tests, and verifying cross-platform boundaries.
  - `prompt-tuning` ([`.agents/skills/prompt-tuning/SKILL.md`](.agents/skills/prompt-tuning/SKILL.md)) — Iterating on translation and reply-template prompts against `tests/fixtures/sample_inputs.json`.

## Antigravity Execution Preferences
- **Plan Before Multi-File Edits**: For new modules or cross-layer features (e.g., wiring `capture/` → `services/` → `ui/`), outline the plan concisely and align against `requirements.md` IDs (`FR-*`).
- **Verify `agy` CLI Assumptions**: Before hardcoding any `agy` CLI flags in `src/translate_mate/ai/agy_cli_provider.py`, check the installed binary with `agy --help` or consult the `antigravity-guide` skill (`https://antigravity.google/docs/cli/reference.md`) so flags stay accurate across CLI releases.
- **Keep Context Lean**: Do not duplicate `AGENTS.md` or `requirements.md` verbatim into sub-files; link to canonical docs instead.
- **Test Discipline**: Run `pytest tests/unit` and `ruff check src tests` after every code change before reporting completion.
