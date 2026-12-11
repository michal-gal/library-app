"""Application configuration loaded from environment variables."""

import os


def get_secret_key() -> str:
    key = os.environ.get("LIBRARY_SECRET_KEY", "")
    if len(key) < 32:
        raise RuntimeError("Set LIBRARY_SECRET_KEY to a random string of at least 32 characters")
    return key