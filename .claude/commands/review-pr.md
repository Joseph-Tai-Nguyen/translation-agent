# Review PR / Changes

Review the current git diff (`$ARGUMENTS`) against Translate Mate's engineering standards.

## Checklist
1. **OS Isolation**: Are Windows (`win32*`, `uiautomation`) and macOS (`AppKit`, `Quartz`, `AXUIElement`) imports strictly isolated to `capture/windows.py` and `capture/macos.py`?
2. **Clipboard Safety**: Does any clipboard fallback snapshot and restore the previous clipboard inside `try ... finally` with a bounded timeout?
3. **Focus Hygiene**: Does the floating trigger avoid stealing focus (`WA_ShowWithoutActivating` / `WindowDoesNotAcceptFocus`), and are overlay positions clamped to the active monitor?
4. **Antigravity CLI Security**: Are `agy` calls invoked with `create_subprocess_exec` (`shell=False`), bounded timeouts, subprocess cancellation, and prompt-injection delimiters?
5. **Privacy**: Are raw email/chat contents excluded from `INFO`/`WARNING`/`ERROR` logs?
6. **Threading**: Is the Qt main UI thread completely free of blocking subprocess or I/O calls?
7. **Tests & Types**: Do `ruff check src tests`, `mypy src`, and `pytest tests/unit` pass?

Summarize findings by severity (Blocker, Major, Minor, Nit) with concrete file/line references.
