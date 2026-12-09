# FileWatch - File Integrity Monitor

FileWatch watches a folder, detects ADDED / MODIFIED / DELETED files using SHA-256 hashes, logs them with timestamps, and shows them in a dashboard and integrity report.

## Features
- SHA-256 hashing of files
- baseline and check commands
- Real-time watch mode with coloured alerts
- Ignore list via .filewatchignore (*.tmp, .git, *.log, __pycache__)
- Handles PermissionError without crashing
- Logs to filewatch.log
- Dashboard with counts by type
- Integrity report generation

## Setup
```bash
pip install pytest
python3 filewatch.py baseline test_folder
python3 filewatch.py check test_folder
python3 filewatch.py watch test_folder 2
python3 filewatch.py report
ADDED: test_folder/new.txt
MODIFIED: test_folder/file1.txt
DELETED: test_folder/old.txt
No changes detected.
## Screenshots
![Dashboard](dashboard.png)
