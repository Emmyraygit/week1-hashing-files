# File Integrity Monitor - Week 1, 2 & 3

A Python tool that hashes files and detects changes.

## Week 1 - Hashing
- `hash.py` hashes a file with SHA-256
- `test_folder/` has sample files

## Week 2 - Baseline & Check
- `filewatch.py` can:
    - `baseline` - save hashes of a folder to baseline.json
    - `check` - compare current files vs baseline and report Added / Modified / Deleted
- `test_filewatch.py` - 7 tests, all passing with pytest

## Week 3 - Scanning & Reporting
- `filewatch.py` now scans recursively
- `check` logs all results to `FileWatch.log` with timestamp
- Report shows Added / Modified / Deleted + total files scanned
- Handles missing baseline, empty folder, unreadable files

## How to run Week 3
python filewatch.py baseline test_folder
python filewatch.py check test_folder
cat FileWatch.log
