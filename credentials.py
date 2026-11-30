"""
The verified-human credential (stretch).

A writer who appeals a decision earns a credential: appealing is a deliberate,
human act, so it's a cheap but meaningful proof-of-human. Once earned, every
later submission from that creator_id carries a `verified_human` badge.

Stored as a small JSON file beside the audit log so it survives a restart.
"""

import json

import config

_FILE = config.LOG_DIR / "verified.json"


def _load() -> set:
    try:
        return set(json.loads(_FILE.read_text(encoding="utf-8")))
    except Exception:
        return set()


def verify(creator_id: str) -> bool:
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    verified = _load()
    verified.add(creator_id)
    _FILE.write_text(json.dumps(sorted(verified)), encoding="utf-8")
    return True


def is_verified(creator_id: str) -> bool:
    return bool(creator_id) and creator_id in _load()
