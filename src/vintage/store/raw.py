"""Keep every distinct raw response, gzipped, named by its SHA-256, never overwritten."""

import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path


def save(
    root: Path,
    source: str,
    code: str,
    body: bytes,
    extension: str,
    fetched_at: datetime,
    previous_hash: str | None,
) -> str:
    """Store the body unless it matches the last fetch. Return its hash either way."""
    digest = hashlib.sha256(body).hexdigest()
    if digest == previous_hash:
        return digest
    relative = Path("raw", source, code, fetched_at.date().isoformat(), f"{digest}.{extension}.gz")
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0 so the same body always produces the same file.
    target.write_bytes(gzip.compress(body, mtime=0))
    entry = {
        "code": code,
        "fetched_at": fetched_at.isoformat(),
        "sha256": digest,
        "path": relative.as_posix(),
        "bytes": len(body),
    }
    with (root / "raw" / source / "manifest.jsonl").open("a", encoding="utf-8") as manifest:
        manifest.write(json.dumps(entry) + "\n")
    return digest
