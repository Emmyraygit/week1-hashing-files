# ## Week 3 - Scanning & Reporting
- `filewatch.py` now scans recursively
- `check` logs all results to `FileWatch.log` with timestamp
- Report shows Added / Modified / Deleted + total files scanned
- Handles missing baseline, empty folder, unreadable files

## How to run Week 3
python filewatch.py baseline test_folder
python filewatch.py check test_folder
cat FileWatch.log
