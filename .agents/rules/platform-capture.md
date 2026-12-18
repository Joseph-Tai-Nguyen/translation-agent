# Rule: Cross-Platform Selection Capture & Focus Hygiene

Apply these constraints whenever editing `src/translate_mate/capture/` or `src/translate_mate/ui/`.

## 1. Platform Import Isolation
- Never import Windows-only modules (`win32api`, `win32gui`, `win32clipboard`, `comtypes`, `uiautomation`) or macOS-only modules (`AppKit`, `ApplicationServices`, `Quartz`, `HIServices`) outside their dedicated platform modules (`capture/windows.py` and `capture/macos.py`).
- All cross-platform code must interact only with the `SelectionCaptureBackend` protocol and `CapturedSelection` dataclass in `capture/base.py`.

## 2. Two-Stage Capture Priority
1. **Native Accessibility First**: Attempt UI Automation (`TextPattern.GetSelection()`) on Windows or `AXUIElementCopyAttributeValue(focused, kAXSelectedTextAttribute)` on macOS.
2. **Clipboard-Safe Fallback Second**: Only fall back to synthetic `Ctrl+C` / `Cmd+C` when Accessibility returns `None` or is unsupported by the target app (e.g., Sublime Text, Adobe Acrobat PDF, custom canvas apps).

## 3. Clipboard Safety Invariants
- Always snapshot the clipboard text and clipboard sequence number (`GetClipboardSequenceNumber` on Windows, `NSPasteboard.changeCount` on macOS) **before** sending a synthetic copy keystroke.
- Wait for the sequence number to change using short polling intervals with a strict max timeout (≤ 200 ms).
- Always restore the previous clipboard value inside a `try ... finally` block so crashes or timeouts never wipe the user's clipboard.
- Never trigger clipboard fallback automatically on plain single-clicks or window drags; require either a genuine text-selection gesture (drag distance threshold / double-click / triple-click) or the explicit global hotkey.

## 4. Secure Fields & App Exclusions
- Skip capture when the focused control is a password/secure text field (`IsPassword` in UIA; `AXSecureTextField` on macOS).
- Respect the configured `capture.excluded_apps` list and ignore selections originating inside Translate Mate's own process.

## 5. Window Focus & Multi-Monitor Placement
- The floating trigger badge (`ui/floating_trigger.py`) must use `Qt.WindowDoesNotAcceptFocus` and `Qt.WA_ShowWithoutActivating` so the user's active app keeps focus.
- Clamp both the floating trigger and popup coordinates to `QGuiApplication.screenAt(cursor_pos).availableGeometry()` so overlays never render off-screen on multi-monitor or mixed-DPI setups.
