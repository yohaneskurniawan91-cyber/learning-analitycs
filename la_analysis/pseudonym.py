"""Irreversible pseudonyms for student identifiers (HMAC-SHA256).

The secret key is never stored in this repository. Provide it at runtime with
either PSEUDONYM_KEY_FILE (path to a file holding the key) or PSEUDONYM_KEY.
"""
import hashlib
import hmac
import os


def load_key() -> bytes:
    path = os.environ.get("PSEUDONYM_KEY_FILE")
    if path:
        with open(path, "rb") as f:
            return f.read().strip()
    key = os.environ.get("PSEUDONYM_KEY")
    if key:
        return key.encode()
    raise RuntimeError(
        "Set PSEUDONYM_KEY_FILE or PSEUDONYM_KEY. The key must never be committed."
    )


def pseudonym(cls, student_id, key: bytes) -> str:
    """Return a 16-hex-character pseudonym for a (class, student id) pair."""
    msg = f"{str(cls).strip()}|{str(student_id).strip()}".encode()
    return hmac.new(key, msg, hashlib.sha256).hexdigest()[:16]
