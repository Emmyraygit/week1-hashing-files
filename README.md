# File Integrity Checker

A simple Python tool to detect changes in files.

It creates a baseline of file hashes, then checks for ADDED, MODIFIED, and DELETED files. It also checks subfolders.

## How to use

```bash
python filewatch.py baseline test_folder
python filewatch.py check test_folder
ls README.md
ls
