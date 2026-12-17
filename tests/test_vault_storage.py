import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from vault_storage import VaultEntry, VaultError, VaultStorage  # noqa: E402


class VaultStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "vault.dat"
        self.storage = VaultStorage(self.path, "master-123")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_missing_vault_starts_empty(self):
        self.assertEqual(self.storage.load_all(), [])

    def test_save_and_load_entry_after_restart(self):
        entry = VaultEntry("1", "GitHub", "student", "Secret123!", "учебная запись")
        self.storage.upsert(entry)
        loaded = VaultStorage(self.path, "master-123").load_all()
        self.assertEqual(loaded, [entry])

    def test_file_does_not_contain_plain_password(self):
        self.storage.upsert(VaultEntry("1", "Site", "user", "Secret123!"))
        self.assertNotIn("Secret123!", self.path.read_text(encoding="utf-8"))

    def test_wrong_master_password_is_rejected(self):
        self.storage.upsert(VaultEntry("1", "Site", "user", "Secret123!"))
        with self.assertRaises(VaultError):
            VaultStorage(self.path, "wrong").load_all()

    def test_search_uses_title_username_and_note(self):
        self.storage.upsert(VaultEntry("1", "GitHub", "student", "pass", "учёба"))
        self.storage.upsert(VaultEntry("2", "Mail", "school@example.com", "pass", "почта"))
        self.assertEqual(len(self.storage.search("github")), 1)
        self.assertEqual(len(self.storage.search("example")), 1)
        self.assertEqual(len(self.storage.search("учёба")), 1)

    def test_delete_entry(self):
        self.storage.upsert(VaultEntry("1", "Site", "user", "pass"))
        self.storage.delete("1")
        self.assertEqual(self.storage.load_all(), [])

    def test_empty_title_is_rejected(self):
        with self.assertRaises(VaultError):
            self.storage.upsert(VaultEntry("1", "   ", "user", "pass"))


if __name__ == "__main__":
    unittest.main()
