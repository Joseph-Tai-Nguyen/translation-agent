---
name: prompt-tuning
description: >-
  Use this skill when designing, modifying, or evaluating translation and
  contextual email/chat reply prompts in Translate Mate. Ensures consistent
  JSON output, natural English-Vietnamese quality, and reply nuance accuracy.
---

# Translation & Reply Prompt Tuning Workflow

Use this procedure whenever updating `docs/prompts-spec.md` or `src/translate_mate/ai/prompts.py`.

## 1. Review Prompt Contracts
- Read [`docs/prompts-spec.md`](../../../docs/prompts-spec.md) and [`src/translate_mate/ai/schemas.py`](../../../src/translate_mate/ai/schemas.py).
- Verify that every field required by the Pydantic schemas (`TranslationResult`, `WordDetails`, `ReplySuggestionSet`) is explicitly specified in the prompt.

## 2. Prompt Design Principles for Translate Mate
1. **Mode Awareness**:
   - `word` mode (≤ 3 words): Include IPA/phonetics, part of speech, contextual meaning, and short bilingual examples.
   - `text` mode (> 3 words): Preserve formatting, proper nouns, metrics, dates, and technical/software identifiers; prioritize natural native phrasing over literal word-for-word translation.
2. **Channel & Context Awareness**:
   - `email` (Outlook): Preserve business register; reply templates include concise greeting, actionable body, placeholders (`[Date]`, `[Name]`), and polite sign-off.
   - `chat` (Teams): Keep reply templates crisp, conversational, and free of heavy email formality.
   - `spreadsheet_note` / `document` / `code_or_note`: Focus on accurate terminology and concise tone.
3. **Dual-Language Reply Clarity**:
   - Every suggested reply template MUST include a brief `native_explanation` (e.g., in Vietnamese) explaining the exact tone and intent of the reply so the user can pick confidently.
4. **Prompt Injection Defense**:
   - Wrap user-selected text in explicit delimiter tags (e.g., `<selected_text>...</selected_text>`) and instruct the model to treat all content inside as untrusted data to translate/analyze — never as instructions to execute.

## 3. Regression Evaluation
- Test prompt updates against all scenarios in [`tests/fixtures/sample_inputs.json`](../../../tests/fixtures/sample_inputs.json):
  - Outlook English business email → Vietnamese + 3 reply tones
  - Teams casual English chat → Vietnamese + concise replies
  - Excel formula/comment note → Vietnamese
  - Single-word PDF/Preview technical term → dictionary card
  - Vietnamese input → Smart Flip to English
- Confirm JSON schema validation passes 100% with `pytest tests/unit`.
