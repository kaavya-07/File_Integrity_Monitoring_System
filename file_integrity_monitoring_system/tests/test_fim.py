import tempfile
import unittest
from pathlib import Path

from database import Database
from file_monitor import scan_directory, create_baseline
from hash_generator import calculate_sha256

class FileIntegrityTests(unittest.TestCase):
    def test_sha256_known_content(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "hello.txt"
            path.write_text("hello", encoding="utf-8")
            self.assertEqual(
                calculate_sha256(path),
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
            )

    def test_baseline_then_unchanged(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "watch"
            root.mkdir()
            (root / "a.txt").write_text("original")
            db = Database(Path(temp) / "test.db")
            count, errors = create_baseline(root, db)
            self.assertEqual(count, 1)
            self.assertEqual(errors, [])
            results, errors = scan_directory(root, db)
            self.assertEqual(errors, [])
            self.assertEqual(results[0]["Status"], "Unchanged")

    def test_modified_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "watch"
            root.mkdir()
            file = root / "a.txt"
            file.write_text("original")
            db = Database(Path(temp) / "test.db")
            create_baseline(root, db)
            file.write_text("changed content")
            results, _ = scan_directory(root, db)
            self.assertEqual(results[0]["Status"], "Modified")

    def test_new_and_deleted_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "watch"
            root.mkdir()
            original = root / "old.txt"
            original.write_text("old")
            db = Database(Path(temp) / "test.db")
            create_baseline(root, db)
            original.unlink()
            (root / "new.txt").write_text("new")
            results, _ = scan_directory(root, db)
            statuses = {Path(item["File"]).name: item["Status"] for item in results}
            self.assertEqual(statuses["old.txt"], "Deleted")
            self.assertEqual(statuses["new.txt"], "New file")

if __name__ == "__main__":
    unittest.main()
