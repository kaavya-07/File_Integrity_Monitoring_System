"""SHA-256 helpers for file integrity monitoring."""
import hashlib
from pathlib import Path

CHUNK_SIZE = 1024 * 1024

def calculate_sha256(file_path: str | Path) -> str:
    """Return the SHA-256 digest of a file, reading it in chunks."""
    digest = hashlib.sha256()
    with Path(file_path).open("rb") as file:
        for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()
