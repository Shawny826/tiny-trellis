# Managed files

1. When an upgrade would change an owned file, compare its content with the manifest using SHA-256 after normalizing CRLF to LF. On a conflict, stop unless the user passes `--keep` to preserve the edit or `--force` to back it up before overwriting. [Ownership plan](../../src/ttlib/ownership.py#L49) · [Upgrade tests](../../tests/test_upgrade.py#L96)
2. When a manifest-listed skill or reviewer file is missing, preserve its deletion on upgrade. Restore missing runtime code so the project CLI can still run. [Missing-file handling](../../src/ttlib/ownership.py#L87) · [Upgrade test](../../tests/test_upgrade.py#L142)
3. When replacing an existing managed block in `AGENTS.md`, replace only the lines bounded by its markers and use the file's line ending so surrounding project instructions survive an update. [Block replacement](../../src/ttlib/managed.py#L12) · [Marker and CRLF tests](../../tests/test_managed.py#L23)
