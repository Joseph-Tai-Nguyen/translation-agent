# Rule: Antigravity CLI (`agy`) Backend Integration

Apply these constraints whenever editing `src/translate_mate/ai/` or `src/translate_mate/services/`.

## 1. Subprocess Security & Non-Blocking Execution
- Invoke `agy` strictly via `asyncio.create_subprocess_exec(executable, *args, stdin=PIPE, stdout=PIPE, stderr=PIPE)`.
- **Never** use `shell=True`, `os.system`, or string-interpolated shell commands.
- Pass user-selected text via `stdin` (or structured prompt payload) — never concatenate untrusted email/chat text directly onto the shell command line.

## 2. Configurable CLI Contract
- Do not hardcode an absolute path to `agy`. Read `ai.agy_cli.executable` from config (overridable via `AGY_CLI_PATH` env var, defaulting to `"agy"` resolved via `shutil.which`).
- Keep non-interactive CLI flags configurable in `config/default_config.yaml` (`ai.agy_cli.extra_args`), and verify flags against `agy --help` before changing defaults.

## 3. Timeouts, Cancellation & Health Checks
- Every `agy` call must enforce a bounded timeout (`ai.timeout_seconds`, default `25.0`s).
- If a new selection arrives or the user closes the popup while a subprocess is in flight, terminate the subprocess cleanly (`proc.terminate()`, fallback `proc.kill()`) to avoid zombie processes.
- Implement `health_check()` to detect missing binary, unauthenticated CLI session, or non-zero exit codes, and surface clear actionable errors to the UI.

## 4. Defensive Structured Output Parsing
- Prompt `agy` for strict JSON conforming to `docs/prompts-spec.md` and validate with Pydantic v2 models (`ai/schemas.py`).
- Strip optional Markdown code fences (```` ```json ... ``` ````) before JSON parsing.
- If JSON parsing still fails on a translation request, degrade gracefully by returning the raw cleaned text as `translated_text` with a warning flag rather than crashing the popup.

## 5. Privacy in Logging
- Never log raw `source_text`, `translated_text`, or reply body strings at `INFO`, `WARNING`, or `ERROR` level. Only log safe metadata: request ID, text length, language pair, context type, cache hit/miss, and elapsed milliseconds.
