import hashlib
import json
import os
import sys
import time
import logging
import fnmatch
from pathlib import Path

# Setup logging to FileWatch.log
logging.basicConfig(
    filename="FileWatch.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Colors for alerts
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"

IGNORE_PATTERNS = ["*.tmp", ".git", "__pycache__", "FileWatch.log", "baseline.json"]

def should_ignore(path_str):
    parts = Path(path_str).parts
    if ".git" in parts:
        return True
    for pat in IGNORE_PATTERNS:
        if fnmatch.fnmatch(Path(path_str).name, pat):
            return True
    return False

def hash_file(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except (OSError, PermissionError, FileNotFoundError) as e:
        logging.warning(f"Permission/unreadable file skipped: {path} - {e}")
        return None

def walk_and_hash(folder):
    folder = Path(folder)
    if not folder.exists():
        return {}
    result = {}
    for file_path in sorted(folder.rglob("**")):
        if file_path.is_file() and not should_ignore(str(file_path)):
            rel = str(file_path.relative_to(folder))
            file_hash = hash_file(file_path)
            if file_hash is not None:
                result[rel] = file_hash
    return result

def save_baseline(folder, baseline_path="baseline.json"):
    data = walk_and_hash(folder)
    with open(baseline_path, "w") as f:
        json.dump(data, f, indent=2)
    return data

def load_baseline(baseline_path="baseline.json"):
    if not os.path.exists(baseline_path):
        return None
    with open(baseline_path) as f:
        return json.load(f)

def compare(baseline, current):
    added = sorted([p for p in current if p not in baseline])
    deleted = sorted([p for p in baseline if p not in current])
    modified = sorted([p for p in current if p in baseline and baseline[p] != current[p]])
    return {"added": added, "modified": modified, "deleted": deleted}

def watch_folder(folder, interval=5):
    print(f"{GREEN}[*] Monitoring {folder} every {interval}s - Press Ctrl+C to stop{RESET}")
    print(f"{GREEN}[*] Logs saved to FileWatch.log{RESET}")
    logging.info(f"Started monitoring {folder} every {interval}s")
    previous = walk_and_hash(folder)
    try:
        while True:
            time.sleep(interval)
            current = walk_and_hash(folder)
            result = compare(previous, current)
            if not any(result.values()):
                print(f"[{time.strftime('%H:%M:%S')}] No changes...")
                continue
            for p in result["added"]:
                msg = f"ADDED: {p}"
                print(f"{GREEN}[ALERT] {msg}{RESET}")
                logging.info(msg)
            for p in result["modified"]:
                msg = f"MODIFIED: {p}"
                print(f"{YELLOW}[ALERT] {msg}{RESET}")
                logging.info(msg)
            for p in result["deleted"]:
                msg = f"DELETED: {p}"
                print(f"{RED}[ALERT] {msg}{RESET}")
                logging.info(msg)
            previous = current
    except KeyboardInterrupt:
        print(f"\n{GREEN}[*] Monitoring stopped cleanly. Goodbye!{RESET}")
        logging.info("Monitoring stopped by user (Ctrl+C)")

def main():
    if len(sys.argv) < 2:
        print("Usage: python filewatch.py hash <file> | baseline <folder> | check <folder> | watch <folder> [interval]")
        return
    command = sys.argv[1]
    if command == "hash" and len(sys.argv) == 3:
        result = hash_file(sys.argv[2])
        print(result if result else "File not found or unreadable")
    elif command == "baseline" and len(sys.argv) == 3:
        data = save_baseline(sys.argv[2])
        print(f"Baseline created with {len(data)} files saved to baseline.json")
    elif command == "check" and len(sys.argv) == 3:
        baseline = load_baseline()
        if baseline is None:
            print("No baseline.json found. Run baseline first.")
            return
        current = walk_and_hash(sys.argv[2])
        result = compare(baseline, current)
        if not any(result.values()):
            print("No changes detected.")
        else:
            for p in result["added"]:
                print(f"ADDED: {p}")
            for p in result["modified"]:
                print(f"MODIFIED: {p}")
            for p in result["deleted"]:
                print(f"DELETED: {p}")
    elif command == "watch" and len(sys.argv) >= 3:
        interval = int(sys.argv[3]) if len(sys.argv) == 4 else 5
        watch_folder(sys.argv[2], interval)
    else:
        print("Usage: python filewatch.py hash <file> | baseline <folder> | check <folder> | watch <folder> [interval]")

if __name__ == "__main__":
    main()
