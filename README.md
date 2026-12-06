# File Integrity Monitor - Week 1 & 2

A Python tool that hashes files and detects changes.

## Week 1 - Hashing
- `hash.py` hashes a file with SHA-256
- `test_folder/` has sample files

## Week 2 - Baseline & Check
- `filewatch.py` can:
    - `baseline` - save hashes of a folder to baseline.json
    - `check` - compare current files vs baseline and report Added / Modified / Deleted
- `test_filewatch.py` - 7 tests, all passing with pytest

## How to run
python filewatch.py baseline test_folder
python filewatch.py check test_folder

## How to test
pytest test_filewatch.py -v
