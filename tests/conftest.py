import os
from pathlib import Path

import pytest


def _load_env_local() -> None:
    """Load .env.local into os.environ (no python-dotenv dependency)."""
    env_file = Path(__file__).resolve().parent.parent / ".env.local"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


_load_env_local()


def pytest_configure(config):
    config.addinivalue_line("markers", "live: hits the real Cerebras API (slow, costs tokens)")
