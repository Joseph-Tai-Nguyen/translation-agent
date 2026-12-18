---
name: dev-workflow
description: >-
  Use this skill when implementing features, bug fixes, or refactoring modules
  in Translate Mate (translation-agent). Guides requirement lookup, OS-safe
  implementation, mocking strategies, and verification checks.
---

# Translate Mate Development Workflow

Follow this runbook whenever building or modifying application code in `src/translate_mate/`.

## 1. Pre-Implementation Alignment
1. Identify the target requirement ID(s) in [`requirements.md`](../../../requirements.md) (e.g., `FR-1.3`, `FR-5.2`).
2. Review [`docs/architecture.md`](../../../docs/architecture.md) for module boundaries and threading rules.
3. Check [`.agents/memory/decisions.md`](../../memory/decisions.md) for known OS or app quirks affecting the target area.

## 2. Implementation Standards
- Keep OS-specific capture logic strictly inside `src/translate_mate/capture/windows.py` or `macos.py`.
- Keep AI calls behind the `AIProvider` protocol in `src/translate_mate/ai/base.py`.
- Add Pydantic v2 schemas in `src/translate_mate/ai/schemas.py` for any new structured AI response fields.
- Ensure every new service or provider method has corresponding unit tests under `tests/unit/` using fake/mocked providers and mocked capture events (so CI runs headless on any OS).

## 3. Verification Checklist
Run all commands from the repository root:

```bash
ruff check src tests
ruff format --check src tests
mypy src
pytest tests/unit
```

If `src/translate_mate/ai/agy_cli_provider.py` or environment setup changed, also run:

```bash
python scripts/check_env.py
```

## 4. Memory & Docs Sync
- If a new app quirk or design decision emerged, append a dated entry to [`.agents/memory/decisions.md`](../../memory/decisions.md).
- Update Section 5 of [`project_context.md`](../../../project_context.md) if a milestone item changed status.
