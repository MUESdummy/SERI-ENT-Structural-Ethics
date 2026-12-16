import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import sync_ent_data


class SyncEntDataTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.destination = self.root / "upstream" / "ent"
        self.marker = self.destination / "SOURCE_COMMIT"
        self.destination.mkdir(parents=True)
        self.marker.write_text("old commit\n")
        self.commit = "a" * 40
        self.downloads = [json.dumps({"sha": self.commit}).encode()] + [
            f"content {i}".encode() for i in range(len(sync_ent_data.FILES))
        ]
        self.file_patch = patch.object(
            sync_ent_data, "__file__", str(self.root / "scripts" / "sync_ent_data.py")
        )
        self.file_patch.start()
        self.addCleanup(self.file_patch.stop)

    def test_success_records_commit_after_writing_files(self):
        with patch.object(sync_ent_data, "fetch", side_effect=self.downloads):
            sync_ent_data.main()

        self.assertEqual(self.marker.read_text(), self.commit + "\n")
        for path, content in zip(sync_ent_data.FILES, self.downloads[1:]):
            self.assertEqual((self.destination / path).read_bytes(), content)

    def test_first_sync_without_marker(self):
        self.marker.unlink()
        with patch.object(sync_ent_data, "fetch", side_effect=self.downloads):
            sync_ent_data.main()

        self.assertEqual(self.marker.read_text(), self.commit + "\n")

    def test_failed_download_preserves_existing_snapshot_marker(self):
        with patch.object(
            sync_ent_data, "fetch", side_effect=[self.downloads[0], OSError("download")]
        ):
            with self.assertRaises(OSError):
                sync_ent_data.main()

        self.assertEqual(self.marker.read_text(), "old commit\n")

    def test_failed_replacement_removes_marker(self):
        write = sync_ent_data.atomic_write
        calls = 0

        def fail_second_write(path, content):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("replacement")
            write(path, content)

        with patch.object(sync_ent_data, "fetch", side_effect=self.downloads):
            with patch.object(sync_ent_data, "atomic_write", side_effect=fail_second_write):
                with self.assertRaises(OSError):
                    sync_ent_data.main()

        self.assertEqual((self.destination / sync_ent_data.FILES[0]).read_bytes(), self.downloads[1])
        self.assertFalse(self.marker.exists())

    def test_failed_marker_write_leaves_no_marker(self):
        write = sync_ent_data.atomic_write

        def fail_marker_write(path, content):
            if path == self.marker:
                raise OSError("marker")
            write(path, content)

        with patch.object(sync_ent_data, "fetch", side_effect=self.downloads):
            with patch.object(sync_ent_data, "atomic_write", side_effect=fail_marker_write):
                with self.assertRaises(OSError):
                    sync_ent_data.main()

        self.assertFalse(self.marker.exists())

    def test_marker_removal_failure_prevents_replacements(self):
        with patch.object(sync_ent_data, "fetch", side_effect=self.downloads):
            with patch.object(Path, "unlink", side_effect=PermissionError("marker")):
                with patch.object(sync_ent_data, "atomic_write") as write:
                    with self.assertRaises(PermissionError):
                        sync_ent_data.main()

        write.assert_not_called()
        self.assertEqual(self.marker.read_text(), "old commit\n")

    def test_build_source_url_encodes_unicode_and_spaces(self):
        source_url = sync_ent_data.build_source_url(self.commit, sync_ent_data.FILES[-1])

        self.assertIn("%20", source_url)
        self.assertIn("%E2%80%94", source_url)


if __name__ == "__main__":
    unittest.main()
