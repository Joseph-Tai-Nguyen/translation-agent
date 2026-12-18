# Implement Feature

Implement the requested Translate Mate feature or requirement (`$ARGUMENTS`).

## Steps
1. Read `AGENTS.md`, `requirements.md`, `docs/architecture.md`, and `.agents/memory/decisions.md`.
2. Identify the matching requirement IDs (`FR-*` / `NFR-*`) and affected modules under `src/translate_mate/`.
3. Outline a concise implementation plan (files to create/edit, schemas, mocks, and tests) before editing code.
4. Implement the change following:
   - `.agents/rules/platform-capture.md` (if touching `capture/` or `ui/`)
   - `.agents/rules/agy-backend.md` (if touching `ai/` or `services/`)
5. Write or update unit tests in `tests/unit/` covering happy path, edge cases, and error handling.
6. Run verification:
   - `ruff check src tests`
   - `mypy src`
   - `pytest tests/unit`
7. Update `.agents/memory/decisions.md` and `project_context.md` if any architectural decision or milestone status changed.
