"""Generic shell popouts must not become a second Settings Dock entry."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'modules/brianos/dock'))
from app_catalog import AppCatalog
from app_identity import ProcessIdentities


class ShellUtilities(unittest.TestCase):
    def test_registry_and_history_keep_shell_popouts_separate_from_apps(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            apps = root / 'applications'
            apps.mkdir()
            for key in ['org.quickshell', 'org.gnome.Settings', 'nwg-look']:
                (apps / (key + '.desktop')).write_text(
                    f'[Desktop Entry]\nType=Application\nName={key}\nExec=/bin/sh\nIcon=preferences-system\n')
            catalog = AppCatalog([root])
            catalog.system_catalog = True
            # No publishing to the user's live AppRegistry or Steam scan.
            with patch.object(catalog, '_publish'), patch.object(catalog, '_steam'):
                catalog.refresh()
                shell = catalog.resolve('org.quickshell')
                self.assertTrue(shell['utility'])
                settings = catalog.resolve('org.brianos.Settings')
                self.assertFalse(settings.get('utility', False))
                clients = [
                    {'pid': 101, 'class': 'org.quickshell', 'title': 'BrianOS Floating Player'},
                    {'pid': 102, 'class': 'org.brianos.Settings', 'title': 'Settings'},
                ]
                identities = ProcessIdentities(root / 'missing-proc').identify(clients, catalog)
                self.assertEqual(identities['101']['key'], 'org.quickshell')
                self.assertEqual(identities['102']['key'], 'org.brianos.settings')
                # This is the same registry flag consumed by Dock._parseClients.
                visible = [c for c in clients if not catalog.resolve(c['class']).get('utility')]
                self.assertEqual([c['pid'] for c in visible], [102])
                # Clean both newly remembered popouts and history from older shells.
                rows = [{'key': key} for key in ['org.quickshell', 'org.brianos.settings',
                        'org.gnome.Settings', 'nwg-look', 'org.brianos.calculator']]
                clean = catalog.sanitize(rows)
                self.assertEqual([a['key'] for a in clean], [row['key'] for row in rows[1:]])
                self.assertEqual(catalog.sanitize(clean), clean)


if __name__ == '__main__':
    unittest.main()
