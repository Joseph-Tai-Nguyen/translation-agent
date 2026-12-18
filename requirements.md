# Product & Technical Requirements — Translate Mate

**Version**: 0.1.0 (Initial Specification)  
**Scope**: Cross-platform desktop live translation & contextual reply assistant powered by Antigravity CLI (`agy`).

---

## 1. Functional Requirements

### FR-1: Global Text Selection Detection & Capture
- **FR-1.1**: Detect when the user finishes selecting text in any foreground desktop window (via mouse drag release, double-click word selection, or triple-click paragraph selection) without interfering with normal clicking, scrolling, or dragging UI elements.
- **FR-1.2**: Support an on-demand global keyboard shortcut (default: `Ctrl+Shift+T` on Windows, `Cmd+Shift+T` on macOS) to capture the current selection and open the popup immediately — essential for keyboard-only selections (`Shift+Arrow`) or apps with restricted mouse hooks.
- **FR-1.3**: Use native Accessibility APIs first (Windows UI Automation; macOS `AXUIElement`) and fall back to clipboard-preserving copy (`Ctrl+C` / `Cmd+C`) for apps that do not expose text via Accessibility (e.g., Sublime Text, Adobe Acrobat PDF, Excel grids).
- **FR-1.4**: Ignore empty selections, whitespace-only strings, selections inside password/secure input fields, and selections inside Translate Mate's own popup window (unless explicitly triggered).
- **FR-1.5**: Capture active application metadata (process/bundle name and window title) to infer message context (`email`, `chat`, `spreadsheet_note`, `document`, `code_or_note`, `unknown`).

### FR-2: Floating Trigger Badge ("Mate Translate" Experience)
- **FR-2.1**: When valid text is selected and auto-trigger mode is enabled, display a small, unobtrusive floating badge (icon/pill, ~28–36px) near the mouse release position, clamped cleanly within the active monitor's bounds (multi-monitor & high-DPI aware).
- **FR-2.2**: The floating badge **must not steal keyboard focus** from the active application (`WA_ShowWithoutActivating` / non-activating panel).
- **FR-2.3**: Auto-dismiss the floating badge if the user clicks elsewhere, starts typing, scrolls away, or after a configurable idle timeout (default: 4 seconds).
- **FR-2.4**: Allow users to pause/disable the automatic floating badge per-app (e.g., disable in games or specific editors) or globally from the system tray while keeping the hotkey active.

### FR-3: Compact Translate Mate Popup
- **FR-3.1**: Clicking the floating badge (or pressing the hotkey) opens a sleek, compact popup (default ~380×420px, resizable) anchored near the selection and always-on-top.
- **FR-3.2**: Header controls:
  - Source language badge (default: `Auto-detect`) ↔ Target language selector (default: `Vietnamese`, easily swappable to `English` or any supported language).
  - **Swap Languages** button.
  - **Pin Window** toggle (keeps popup open when clicking outside; unpinned popup dismisses on `Esc` or outside click).
  - **Close** button.
- **FR-3.3**: Display the original selected snippet (collapsible when long), the translated output with clear typography, a loading/streaming indicator, and a 1-click **Copy Translation** button with visual confirmation.
- **FR-3.4**: Support manual editing or pasting inside the popup's source box to re-translate on the fly.

### FR-4: Adaptive Translation Modes
- **FR-4.1 (Word / Short Phrase Mode — ≤ 3 words)**:
  - Return concise translation(s), phonetic pronunciation/IPA (when applicable), part of speech, primary contextual meaning, and 1–2 short example usages.
- **FR-4.2 (Sentence / Paragraph Mode — > 3 words)**:
  - Return a natural, idiomatic translation preserving formatting (bullet points, line breaks, names, numbers, dates, and technical/product terms).
  - Include an optional brief **Nuance / Tone Note** (e.g., "Polite request with mild urgency") when helpful for business emails or chats.
- **FR-4.3 (Language Pair Defaults)**:
  - Primary default pair: **Auto-detect → Vietnamese** (if detected source is already Vietnamese, automatically invert to **Vietnamese → English** — configurable "Smart Flip").

### FR-5: Contextual Reply Template Suggestions
- **FR-5.1**: Provide a dedicated **Reply Suggestions** tab/section in the popup (auto-activated or 1-click generated when the selection looks like an email or chat message, e.g., from Outlook or Teams, or on user click for any text).
- **FR-5.2**: Generate **3 distinct reply templates** tailored to the selected message's content and detected channel (`email` includes Subject/Greeting/Sign-off structure; `chat` is brief and conversational).
- **FR-5.3**: Support selectable tone presets:
  - `Professional` (formal business email/chat)
  - `Friendly` (warm colleague tone)
  - `Concise` (short, direct confirmation/action)
  - `Polite Decline` / `Ask for Clarification` (quick intent chips)
- **FR-5.4**: For each suggested reply template, display:
  1. The reply text in the **reply language** (default: matches the sender's language, e.g., English for an English email).
  2. A short **meaning summary in the user's native language** (e.g., Vietnamese) so the user understands the exact nuance before sending.
  3. **1-click Copy** button (and optional placeholder highlights like `[Date]`, `[Name]`).
- **FR-5.5**: Allow a short custom user intent box (e.g., user types in Vietnamese: *"đồng ý họp chiều mai lúc 3h"*) and regenerates polished English reply templates incorporating that intent.

### FR-6: Antigravity CLI (`agy`) AI Backend
- **FR-6.1**: Implement an `AIProvider` interface with `AgyCliProvider` as the default backend, invoking the locally installed Antigravity CLI (`agy`) as an async subprocess.
- **FR-6.2**: Verify `agy` availability and authentication status on startup; show an actionable, friendly setup guide if `agy` is missing or unauthenticated.
- **FR-6.3**: Enforce structured JSON output parsing with defensive fallback (handles markdown code fences or partial text gracefully) and configurable request timeouts (default: 25s) plus cancellation when the user selects new text or closes the popup.
- **FR-6.4**: Support configurable CLI executable path, model override (optional), and pluggable secondary providers (e.g., Antigravity Python SDK `google-antigravity` or mock provider for tests).

### FR-7: System Tray, Configuration & Local Cache
- **FR-7.1**: Run quietly in the OS system tray / menu bar with quick actions: Toggle Auto-Popup, Change Target Language, Open Settings, View Recent History, Check `agy` Status, Quit.
- **FR-7.2**: Persist user preferences in a clean YAML/JSON config file (default language pair, Smart Flip, hotkey, trigger delay, excluded apps, `agy` CLI settings, reply tone defaults).
- **FR-7.3**: Cache recent translations in a local SQLite database (configurable TTL and size limit) so re-selecting the same word/paragraph returns instantaneously without re-invoking `agy`.

---

## 2. Non-Functional Requirements

| Category | Requirement | Target / Constraint |
| :--- | :--- | :--- |
| **Responsiveness** | Floating badge appearance after selection | < 150 ms |
| **Responsiveness** | Cached translation display | < 50 ms |
| **Responsiveness** | Uncached AI translation (first token / response) | Bounded by `agy` CLI; UI never freezes (async worker) |
| **Clipboard Safety** | Fallback capture restores original clipboard | 100% best-effort restore for text/standard formats; never silently wipe user data |
| **Privacy & Security** | No third-party telemetry; no shell injection | Subprocess uses `exec` arg arrays (`shell=False`); never log selected sensitive email bodies in production logs |
| **Focus Hygiene** | Zero disruption to user's active window | Floating badge never steals focus; `Esc` cleanly returns control |
| **Cross-Platform** | Target operating systems | Windows 10/11 (x64/ARM64) & macOS 13+ (Apple Silicon/Intel) |
| **Resource Usage** | Idle background footprint | < 1% CPU idle, < 120 MB RAM |
| **Accessibility** | Keyboard navigation & readable UI | Full keyboard dismissal (`Esc`), copy shortcut, high-contrast light/dark theme support |

---

## 3. Target Application Compatibility Matrix

| App | Platform | Expected Behavior | Special Notes / Edge Cases |
| :--- | :--- | :--- | :--- |
| **Microsoft Outlook** | Win / macOS | Auto-badge + Hotkey; detects `email` context | New Outlook uses WebView2; Classic Outlook uses Word editor control. Test both. |
| **Microsoft Teams** | Win / macOS | Auto-badge + Hotkey; detects `chat` context | WebView2/Electron DOM; Accessibility may lag slightly on long threads. |
| **Microsoft Excel** | Win / macOS | Hotkey + Auto-badge (formula bar & cell text); detects `spreadsheet_note` | Avoid accidental `Ctrl+C` marching-ants disruption during formula editing — prefer UIA or explicit hotkey when editing cells. |
| **Adobe Acrobat / PDF** | Win / macOS | Auto-badge + Hotkey; detects `document` context | Scanned image PDFs (no text layer) show graceful "No selectable text detected" hint. |
| **Notepad** | Windows | Auto-badge + Hotkey; detects `note` context | Reliable UIA `TextPattern` support. |
| **Apple Preview** | macOS | Auto-badge + Hotkey; detects `document` context | Requires macOS Accessibility permission; clean `AXSelectedText` on text PDFs. |
| **Sublime Text** | macOS / Win | Auto-badge + Hotkey; detects `code_or_note` context | Custom rendering engine; relies on clipboard-preserving fallback. |

---

## 4. User Stories & Acceptance Criteria

1. **Email Comprehension (Outlook)**
   - *As a user*, when I select a paragraph in an English email in Outlook, a small Translate Mate icon appears near my cursor; clicking it shows a clear Vietnamese translation within the compact popup without hiding Outlook.
2. **Email Reply Assistant (Outlook / Teams)**
   - *As a user*, after translating an English message, I can switch to **Reply Suggestions**, pick a tone (or type a short Vietnamese note like *"xin dời lịch sang thứ 5"*), see 3 natural English reply drafts with Vietnamese explanations, and copy one with a single click.
3. **Quick Word Lookup (PDF / Apple Preview / Sublime Text)**
   - *As a user*, when I double-click an unfamiliar English term in Adobe PDF or Apple Preview, Translate Mate shows its Vietnamese meaning, pronunciation, and context-appropriate definition.
4. **Spreadsheet Note Translation (Excel)**
   - *As a user*, when I select a note or press `Ctrl+Shift+T` on a cell in Excel, Translate Mate translates the text without breaking my clipboard or corrupting my worksheet.
5. **Graceful `agy` Offline/Auth Handling**
   - *As a user*, if Antigravity CLI is not installed or not signed in, the popup displays a clear diagnostic message and instructions rather than crashing or hanging.

---

## 5. Milestones

- **M1 — Foundation & AI Backend**: Config system, `AIProvider` abstraction, `AgyCliProvider` (with timeout, cancellation, JSON parsing), prompt builder, cache service, and comprehensive unit tests.
- **M2 — Windows Live Capture & Popup MVP**: Selection detector (UIA + safe clipboard fallback), floating trigger badge, compact PySide6 popup (Word & Paragraph modes), system tray, English ↔ Vietnamese Smart Flip.
- **M3 — Smart Reply Templates**: Context detector (`email` / `chat` / `document` / `note`), reply generator service, tone presets, custom native-language intent input, dual-language reply cards.
- **M4 — macOS Parity & App Hardening**: macOS `AXUIElement` + `CGEventTap` capture, Accessibility permission onboarding flow, verified testing on Outlook, Teams, Excel, Adobe PDF, Notepad, Apple Preview, and Sublime Text.
- **M5 — Packaging & Distribution**: App icons, light/dark themes, exclusion list UI, Windows installer & macOS `.app` bundle.
