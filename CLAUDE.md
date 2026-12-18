# CLAUDE.md — Claude Code Workspace Instructions

You are working on **Translate Mate** (`translation-agent`) using **Claude Code**.

## Canonical Context & Rules
- Read and follow [`AGENTS.md`](AGENTS.md) as the primary engineering contract.
- Consult [`project_context.md`](project_context.md), [`requirements.md`](requirements.md), and [`docs/architecture.md`](docs/architecture.md) before modifying module boundaries or adding features.
- Read and maintain the shared decision log at [`.agents/memory/decisions.md`](.agents/memory/decisions.md) so context stays synchronized with Antigravity sessions.
- Also respect the specialized engineering constraints in:
  - [`.agents/rules/platform-capture.md`](.agents/rules/platform-capture.md)
  - [`.agents/rules/agy-backend.md`](.agents/rules/agy-backend.md)

## Claude Code Project Workflow
- **Slash Commands**: Project commands are defined in `.claude/commands/`:
  - `/project:implement-feature` — Implement a requirement (`FR-*`) end-to-end with unit tests and verification.
  - `/project:review-pr` — Review changes for OS isolation, clipboard safety, focus hygiene, and `agy` CLI security.
- **Minimal, Verifiable Diffs**: Implement one cohesive slice at a time (e.g., schema → provider → service → UI widget) with unit tests in `tests/unit/` mocking OS APIs and `agy` subprocesses.
- **Platform Guarding**: Never break Windows imports on macOS or vice versa. Keep OS-specific libraries isolated inside `src/translate_mate/capture/windows.py` and `src/translate_mate/capture/macos.py`.
- **Verification**: Always run `pytest tests/unit`, `ruff check src tests`, and `mypy src` before finishing a task.
