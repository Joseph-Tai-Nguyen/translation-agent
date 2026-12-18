"""Environment and Antigravity CLI health check utility for Translate Mate."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys


def check_python() -> bool:
    version = sys.version_info
    ok = version >= (3, 11)
    status = "OK" if ok else "FAIL (requires 3.11+)"
    print(f"[Python]  {version.major}.{version.minor}.{version.micro} -> {status}")
    return ok


def check_agy_cli() -> bool:
    executable = os.environ.get("AGY_CLI_PATH", "agy")
    resolved = shutil.which(executable)
    if not resolved:
        print(f"[agy CLI] NOT FOUND ('{executable}' not on PATH; set AGY_CLI_PATH or install agy)")
        return False

    try:
        result = subprocess.run(
            [resolved, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        output = (result.stdout or result.stderr).strip().splitlines()[0:1]
        detail = output[0] if output else f"exit code {result.returncode}"
        print(f"[agy CLI] Found at {resolved} ({detail})")
        return result.returncode == 0
    except Exception as exc:  # pragma: no cover - diagnostic utility
        print(f"[agy CLI] Found at {resolved}, but failed to execute: {exc}")
        return False


def check_pyside6() -> bool:
    try:
        import PySide6  # type: ignore[import-not-found]

        print(f"[PySide6] Installed ({PySide6.__version__})")
        return True
    except ImportError:
        print("[PySide6] NOT INSTALLED (run: pip install -e '.[dev]')")
        return False


def main() -> int:
    print(f"Translate Mate Environment Check — {platform.system()} {platform.release()}")
    print("-" * 60)
    py_ok = check_python()
    qt_ok = check_pyside6()
    agy_ok = check_agy_cli()
    print("-" * 60)
    if py_ok and qt_ok and agy_ok:
        print("All core prerequisites look ready.")
        return 0
    print("Some prerequisites are missing. See README.md for setup instructions.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
