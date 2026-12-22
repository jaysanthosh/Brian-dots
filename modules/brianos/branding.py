"""Change visible product branding without migrating IPC names or user state."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
legacy = ('Liquintosh', 'QuickShell', 'QuikShell')
for path in root.rglob('*'):
    if not path.is_file() or path.suffix not in {'.qml', '.json', '.desktop'}:
        continue
    try:
        original = path.read_text()
    except (OSError, UnicodeDecodeError):
        continue
    updated = original
    for name in legacy:
        updated = updated.replace(name, 'BrianOS')
    if updated != original:
        path.chmod(path.stat().st_mode | 0o200)
        path.write_text(updated)
