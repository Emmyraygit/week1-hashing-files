# File Integrity Monitor - Week 1, 2 & 3

A Python tool that hashes files and detects changes.

<<<<<<< HEAD
## Week 1 - Hashing
- `hash.py` hashes a file with SHA-256
- `test_folder/` has sample files

## Week 2 - Baseline & Check
- `filewatch.py` can:
    - `baseline` - save hashes of a folder to baseline.json
    - `check` - compare current files vs baseline and report Added / Modified / Deleted
- `test_filewatch.py` - 7 tests, all passing with pytest
=======
It creates a baseline of file hashes, then checks for ADDED, MODIFIED, and DELETED files.
It also checks subfolders.

## Week 2 - Baseline & Check
>>>>>>> 01973b7 (week 3: add live monitor)

## Week 3 - Scanning & Reporting
- `filewatch.py` now scans recursively
- `check` logs all results to `FileWatch.log` with timestamp
- Report shows Added / Modified / Deleted + total files scanned
- Handles missing baseline, empty folder, unreadable files

## How to run Week 3
python filewatch.py baseline test_folder
python filewatch.py check test_folder
<<<<<<< HEAD
cat FileWatch.log
=======
python filewatch.py watch test_folder 2
cat > README.md << 'EOF'
# File Integrity Checker

A simple Python tool to detect changes in files.

Week 2 - Baseline and Check
python filewatch.py baseline test_folder
python filewatch.py check test_folder

Week 3 - Live Monitor
python filewatch.py watch test_folder 2

Features:
- Detects ADDED, MODIFIED, DELETED instantly
- Coloured ALERT in terminal
- Logs everything to FileWatch.log
- Ignores .tmp files and .git folders
- Logs PERMISSION DENIED and keeps running, no crash
- Ctrl+C stops cleanly with Monitor stopped cleanly

How to use:
python filewatch.py watch folder seconds
Example: python filewatch.py watch test_folder 2

Log file:
All events are saved in FileWatch.log - this is your history.
>>>>>>> 01973b7 (week 3: add live monitor)
