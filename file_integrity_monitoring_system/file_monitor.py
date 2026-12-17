"""Directory scanning and integrity comparison logic."""
import os
from pathlib import Path
from hash_generator import calculate_sha256

IGNORED_DIRS = {".git", ".venv", "venv", "__pycache__", ".idea"}

def discover_files(root: str | Path, recursive=True):
    root = Path(root).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Not a folder: {root}")

    paths = []
    if recursive:
        for current, dirs, names in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS
                       and not (Path(current) / d).is_symlink()]
            for name in names:
                candidate = Path(current) / name
                if candidate.is_file() and not candidate.is_symlink():
                    paths.append(candidate)
    else:
        paths = [p for p in root.iterdir() if p.is_file() and not p.is_symlink()]
    return sorted(paths, key=lambda p: str(p).lower())

def scan_directory(root, database, recursive=True):
    """Compare current files to baseline. First scan creates baseline."""
    files = discover_files(root, recursive=recursive)
    previous = database.get_baselines()
    current_paths = set()
    results = []
    errors = []

    for file_path in files:
        path = str(file_path.resolve())
        current_paths.add(path)
        try:
            stat = file_path.stat()
            digest = calculate_sha256(file_path)
            old = previous.get(path)

            if old is None:
                event = "New file"
                database.upsert_baseline(path, digest, stat.st_size, stat.st_mtime, event)
                database.add_event(path, event, None, digest, "File discovered after baseline.")
            elif old["sha256"] != digest:
                event = "Modified"
                database.upsert_baseline(path, digest, stat.st_size, stat.st_mtime, event)
                database.add_event(path, event, old["sha256"], digest,
                                   "SHA-256 digest differs from the stored baseline.")
            else:
                event = "Unchanged"
                database.upsert_baseline(path, digest, stat.st_size, stat.st_mtime, event)

            results.append({"File": path, "Status": event, "SHA-256": digest,
                            "Size (bytes)": stat.st_size})
        except (OSError, PermissionError) as exc:
            errors.append({"File": path, "Error": str(exc)})

    # Treat missing monitored files as deleted, but only within the scanned root.
    root_resolved = str(Path(root).expanduser().resolve())
    for old_path, old in previous.items():
        try:
            is_inside = os.path.commonpath([root_resolved, old_path]) == root_resolved
        except ValueError:
            is_inside = False
        if is_inside and old_path not in current_paths and old["status"] != "Deleted":
            database.set_status(old_path, "Deleted")
            database.add_event(old_path, "Deleted", old["sha256"], None,
                               "Previously monitored file is no longer present.")
            results.append({"File": old_path, "Status": "Deleted",
                            "SHA-256": old["sha256"], "Size (bytes)": old["file_size"]})

    return results, errors

def create_baseline(root, database, recursive=True):
    """Explicitly establish/replace baseline for files under selected folder."""
    files = discover_files(root, recursive=recursive)
    created = 0
    errors = []
    for file_path in files:
        try:
            stat = file_path.stat()
            digest = calculate_sha256(file_path)
            path = str(file_path.resolve())
            database.upsert_baseline(path, digest, stat.st_size, stat.st_mtime, "Unchanged")
            database.add_event(path, "Baseline created/updated", None, digest,
                               "Baseline explicitly established by user.")
            created += 1
        except OSError as exc:
            errors.append(f"{file_path}: {exc}")
    return created, errors
