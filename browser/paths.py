"""Пути и константы файловой системы для Chrome/CDP."""

from pathlib import Path

# Корень проекта (каталог, где лежит main.py).
PACKAGE_ROOT = Path(__file__).resolve().parent.parent

# Лог stderr процесса Chrome.
CHROME_STDERR_LOG = PACKAGE_ROOT / "chrome_cdp_stderr.log"

# Профиль Chrome по умолчанию — рядом с репозиторием (как в исходном main.py: parent.parent).
DEFAULT_CHROME_USER_DATA_DIR = PACKAGE_ROOT.parent / ".chrome-cdp-profile"
