"""Запуск Chrome с CDP и ожидание готовности DevTools."""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

def start_visible_chrome(
    debug_port: int = 9222,
    user_data_dir: str = "",
    *,
    profile_directory: str | None = None,
    stderr: int | Any = subprocess.DEVNULL,
) -> subprocess.Popen:
    """Launch a visible Chrome window with CDP enabled."""
    binary = (os.getenv("CHROME_BINARY") or "google-chrome").strip()
    if not shutil.which(binary):
        raise FileNotFoundError(
            f"Не найден браузер в PATH: {binary!r}. Укажите CHROME_BINARY (полный путь или имя из PATH)."
        )

    chrome_cmd: list[str] = [
        binary,
        f"--remote-debugging-port={debug_port}",
        "--remote-debugging-address=127.0.0.1",
        # f"--remote-allow-origins={allow_origins}",
        f"--user-data-dir={user_data_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-dev-shm-usage",
        "--disable-blink-features=AutomationControlled",
        "--disable-automation",
        "--disable-infobars",
        "--excludeSwitches=enable-automation",
        "--useAutomationExtension=false",
        "--lang=en-US,en;q=0.9",
    ]
    if profile_directory:
        chrome_cmd.append(f"--profile-directory={profile_directory}")
    chrome_cmd.append("about:blank")
    return subprocess.Popen(
        chrome_cmd,
        stderr=stderr,
        stdout=subprocess.DEVNULL,
    )

async def wait_for_cdp(
    debug_port: int = 9222,
    timeout_sec: int = 60,
    *,
    chrome_proc: subprocess.Popen[Any] | None = None,
    stderr_log_path: Path | None = None,
) -> None:
    """Wait until Chrome DevTools endpoint is ready."""
    version_url = f"http://127.0.0.1:{debug_port}/json/version"
    deadline = asyncio.get_running_loop().time() + timeout_sec
    while asyncio.get_running_loop().time() < deadline:
        if chrome_proc is not None and chrome_proc.poll() is not None:
            tail = tail_text_file(stderr_log_path) if stderr_log_path else ""
            extra = f"\nПроцесс Chrome завершился с кодом {chrome_proc.returncode}." + (
                f"\nХвост stderr (см. также {stderr_log_path}):\n{tail}" if tail else ""
            )
            raise RuntimeError(
                "Chrome не поднял CDP: процесс завершился до ответа /json/version."
                + extra
            )
        try:
            with urllib.request.urlopen(version_url, timeout=1) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            pass
        await asyncio.sleep(0.3)
    parts = [
        f"За {timeout_sec}s не ответил {version_url}.",
        "Проверьте: порт не занят другим процессом; профиль не заблокирован (закройте Chrome с тем же CHROME_USER_DATA_DIR); DISPLAY задан для GUI.",
    ]
    if chrome_proc is not None and chrome_proc.poll() is not None:
        parts.append(f"Chrome уже завершился, код: {chrome_proc.returncode}.")
    if stderr_log_path is not None:
        tail = tail_text_file(stderr_log_path)
        if tail.strip():
            parts.append(f"Хвост stderr ({stderr_log_path}):\n{tail}")
    raise RuntimeError("\n".join(parts))
