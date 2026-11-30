"""Jalankan tes curl di PowerShell dan ambil screenshot terminal aktual."""

import ctypes
import os
import shutil
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

from PIL import ImageGrab

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"


def _quote_powershell(value):
    """Escape string untuk literal single-quoted PowerShell."""
    return "'" + str(value).replace("'", "''") + "'"


def _find_window(title, timeout=30):
    """Temukan jendela terminal berdasarkan judulnya."""
    user32 = ctypes.windll.user32
    callback_type = ctypes.WINFUNCTYPE(
        wintypes.BOOL, wintypes.HWND, wintypes.LPARAM
    )
    match = {"handle": None}

    def visit_window(handle, _parameter):
        if not user32.IsWindowVisible(handle):
            return True
        title_length = user32.GetWindowTextLengthW(handle)
        title_buffer = ctypes.create_unicode_buffer(title_length + 1)
        user32.GetWindowTextW(handle, title_buffer, title_length + 1)
        if title in title_buffer.value:
            match["handle"] = handle
            return False
        return True

    callback = callback_type(visit_window)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        user32.EnumWindows(callback, 0)
        if match["handle"]:
            return match["handle"]
        time.sleep(0.2)
    raise TimeoutError(f"Jendela terminal tidak ditemukan: {title}")


def _capture_resource(resource):
    """Jalankan tes pada console PowerShell dan screenshot window itu saja."""
    powershell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
    if powershell is None:
        raise RuntimeError("PowerShell tidak ditemukan di PATH.")

    title = f"CURL API - {resource.upper()}"
    log_path = SCREENSHOT_DIR / f"{resource}-api-tests.txt"
    image_path = SCREENSHOT_DIR / f"{resource}-api-tests.png"
    python_executable = sys.executable
    if log_path.exists():
        log_path.unlink()

    ps_command = "; ".join(
        [
            f"$Host.UI.RawUI.WindowTitle = {_quote_powershell(title)}",
            (
                "$Host.UI.RawUI.BufferSize = New-Object "
                "System.Management.Automation.Host.Size -ArgumentList 150, 100"
            ),
            (
                "$Host.UI.RawUI.WindowSize = New-Object "
                "System.Management.Automation.Host.Size -ArgumentList 150, 52"
            ),
            f"Set-Location -LiteralPath {_quote_powershell(PROJECT_ROOT)}",
            "$env:PYTHONWARNINGS = 'ignore::UserWarning:pyramid.asset'",
            (
                f"& {_quote_powershell(python_executable)} "
                "-m pyramid_mahasiswa.scripts.test_api "
                f"--resource {resource} 2>&1 | Tee-Object -FilePath "
                f"{_quote_powershell(log_path)}"
            ),
            "Read-Host 'Screenshot diambil; tekan Enter untuk menutup jendela'",
        ]
    )

    process = subprocess.Popen(
        [powershell, "-NoExit", "-Command", ps_command],
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    window_handle = None
    try:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if log_path.exists():
                log_bytes = log_path.read_bytes()
                is_utf16 = log_bytes.startswith(bytes((255, 254)))
                encoding = "utf-16" if is_utf16 else "utf-8-sig"
                log_content = log_bytes.decode(encoding, errors="replace")
                if "ALL CHECKS PASSED: 10/10" in log_content:
                    break
            if process.poll() is not None:
                raise RuntimeError(
                    f"PowerShell berhenti sebelum tes {resource} selesai."
                )
            time.sleep(0.25)
        else:
            raise TimeoutError(f"Pengujian {resource} melewati batas waktu.")

        window_handle = _find_window(title)
        ctypes.windll.user32.ShowWindow(window_handle, 3)
        time.sleep(1)
        rectangle = wintypes.RECT()
        if not ctypes.windll.user32.GetWindowRect(
            window_handle, ctypes.byref(rectangle)
        ):
            raise OSError("Tidak dapat membaca ukuran jendela PowerShell.")
        capture_width = min(1200, rectangle.right - rectangle.left)
        capture_height = min(760, rectangle.bottom - rectangle.top)
        bounds = (
            rectangle.left,
            rectangle.top,
            rectangle.left + capture_width,
            rectangle.top + capture_height,
        )
        ImageGrab.grab(bbox=bounds).save(image_path)
        normalized_log = log_content.replace("\r\n", "\n").replace("\r", "\n")
        with log_path.open("w", encoding="utf-8", newline="\n") as log_file:
            log_file.write(normalized_log)
        relative_image_path = image_path.relative_to(PROJECT_ROOT)
        print(f"Screenshot terminal aktual disimpan: {relative_image_path}")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


def main():
    """Ambil satu screenshot terminal terpisah untuk setiap API."""
    if os.name != "nt":
        raise RuntimeError("Screenshot terminal ini memerlukan Windows.")

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    _capture_resource("mahasiswa")
    _capture_resource("matakuliah")
    print("Kedua screenshot berasal dari eksekusi curl.exe dan API lokal aktual.")


if __name__ == "__main__":
    main()
