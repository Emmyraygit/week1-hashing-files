import hashlib
import json
import os
import sys
from pathlib import Path

def hash_file(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except (OSError, PermissionError, FileNotFoundError):
        return None

def walk_and_hash(folder):
    folder = Path(folder)
    if not folder.exists():
        return {}
    result = {}
    for file_path in sorted(folder.rglob("*")):
        if file_path.is_file() and file_path.name != "baseline.json":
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

def main():
    if len(sys.argv) < 2:
        print("Usage: python filewatch.py hash <file> | baseline <folder> | check <folder>")
        return
    command = sys.argv[1]
    if command == "hash" and len(sys.argv) == 3:
        result = hash_file(sys.argv[2])
        print(result if result else "File not found or unreadable")
    elif command == "baseline" and len(sys.argv) == 3:
        data = save_baseline(sys.argv[2])
        print(f"Baseline created: {len(data)} files saved to baseline.json")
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
    else:
        print("Invalid command.")

if __name__ == "__main__":
    main()
