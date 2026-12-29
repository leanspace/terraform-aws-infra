import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class VaultExportPaths(unittest.TestCase):
    def test_all_export_entries_use_shared_mount_and_prefix(self):
        entries = []
        for path in ROOT.glob('*.tf'):
            text = path.read_text()
            entries.extend(re.findall(r'mount\s*=\s*([^\n]+)\n\s*path\s*=\s*([^\n]+)', text))
        self.assertEqual(len(entries), 23)
        for mount, path in entries:
            self.assertEqual(mount.strip(), '"infrastructure"')
            self.assertTrue(path.strip().startswith('"${local.vault_export_prefix}/'), path)

    def test_prefix_is_independent_of_profile(self):
        text = (ROOT / 'common.tf').read_text()
        self.assertRegex(text, r'vault_export_prefix\s*=.*var\.vault_customer.*var\.vault_provider.*var\.environment')
        self.assertNotRegex(text, r'vault_export_prefix\s*=.*var\.profile')


if __name__ == '__main__':
    unittest.main()
