import hashlib
import json
import os
import sys
import fnmatch
import logging
import time
from pathlib import Path
from datetime import datetime

logging.basicConfig(
    filename="filewatch.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)
logger = logging.getLogger("FileWatch")

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def log_write(msg):
    logger.info(msg)
    for h in logger.handlers:
        h.flush()

# --- Week 2 functions (for tests) ---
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

# --- Week 3 functions ---
def load_ignore():
    try:
        with open(".filewatchignore") as f:
            return [l.strip() for l in f if l.strip() and not l.startswith("#")]
    except FileNotFoundError:
        return ["*.tmp", ".git", "*.log", "__pycache__"]

def scan_folder(folder, patterns):
    result = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, pat) or fnmatch.fnmatch(os.path.join(root, d), pat) for pat in patterns)]
        for name in files:
            p = os.path.join(root, name)
            if any(fnmatch.fnmatch(p, pat) or fnmatch.fnmatch(name, pat) for pat in patterns):
                continue
            try:
                with open(p, "rb") as f:
                    result[p] = hashlib.sha256(f.read()).hexdigest()
            except PermissionError:
                log_write(f"PERMISSION DENIED: {p}")
                print(f"{YELLOW}[DENIED] {p}{RESET}")
            except FileNotFoundError:
                continue
    return result

def watch_folder(folder, interval=5):
    print(f"{GREEN}Monitoring {folder} every {interval}s... Press Ctrl+C to stop{RESET}")
    log_write(f"Started monitoring {folder}")
    patterns = load_ignore()
    try:
        with open("baseline.json") as f:
            prev = json.load(f)
    except FileNotFoundError:
        prev = scan_folder(folder, patterns)
        with open("baseline.json", "w") as f:
            json.dump(prev, f, indent=2)
    try:
        while True:
            curr = scan_folder(folder, patterns)
            for p in curr:
                if p not in prev:
                    log_write(f"ADDED: {p}")
                    print(f"{GREEN}[ALERT] ADDED: {p}{RESET}")
                elif curr[p] != prev[p]:
                    log_write(f"MODIFIED: {p}")
                    print(f"{YELLOW}[ALERT] MODIFIED: {p}{RESET}")
            for p in prev:
                if p not in curr:
                    log_write(f"DELETED: {p}")
                    print(f"{RED}[ALERT] DELETED: {p}{RESET}")
            prev = curr
            time.sleep(interval)
    except KeyboardInterrupt:
        print(f"{GREEN}Monitor stopped by user{RESET}")
        log_write("Monitor stopped by user")
        logging.shutdown()

# --- Week 4 functions ---
def parse_log(log_path="filewatch.log"):
    events = []
    if not os.path.exists(log_path):
        return events
    with open(log_path) as f:
        for line in f:
            # 2026-12-07 15:53:30 - FileWatch - INFO - ADDED: test_folder/addtest.txt
            parts = line.strip().split(" - ")
            if len(parts) >= 4:
                timestamp = parts[0]
                message = parts[3]
                event_type = "INFO"
                for t in ["ADDED", "MODIFIED", "DELETED", "PERMISSION DENIED"]:
                    if t in message:
                        event_type = t
                        break
                events.append({"timestamp": timestamp, "type": event_type, "message": message})
    return events

def generate_report(log_path="filewatch.log", output="integrity_report.md"):
    events = parse_log(log_path)
    counts = {"ADDED": 0, "MODIFIED": 0, "DELETED": 0}
    for e in events:
        if e["type"] in counts:
            counts[e["type"]] += 1
    with open(output, "w") as f:
        f.write("# FileWatch Integrity Report\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Total events: {len(events)}\n\n")
        f.write(f"- ADDED: {counts['ADDED']}\n- MODIFIED: {counts['MODIFIED']}\n- DELETED: {counts['DELETED']}\n\n")
        f.write("## Recent Events\n\n")
        for e in events[-20:]:
            f.write(f"- {e['timestamp']} | {e['type']} | {e['message']}\n")
    return output

def parse_log(log_path="filewatch.log"):
    events = []
    if not os.path.exists(log_path):
        return events
    with open(log_path, errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            timestamp = line[:19]
            event_type = "INFO"
            for t in ["ADDED", "MODIFIED", "DELETED", "PERMISSION DENIED"]:
                if t in line:
                    event_type = t
                    break
            events.append({"timestamp": timestamp, "type": event_type, "message": line})
    return events

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python filewatch.py watch <folder> [seconds] | baseline <folder> | check <folder> | report")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "watch":
        folder = sys.argv[2] if len(sys.argv) > 2 else "test_folder"
        sec = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        watch_folder(folder, sec)
    elif cmd == "baseline" and len(sys.argv) == 3:
        data = save_baseline(sys.argv[2])
        print(f"Baseline created: {len(data)} files saved to baseline.json")
    elif cmd == "check" and len(sys.argv) == 3:
        baseline = load_baseline()
        if baseline is None:
            print("No baseline.json found. Run baseline first.")
        else:
            current = walk_and_hash(sys.argv[2])
            result = compare(baseline, current)
            if not any(result.values()):
                print("No changes detected.")
            else:
                for p in result["added"]: print(f"ADDED: {p}")
                for p in result["modified"]: print(f"MODIFIED: {p}")
                for p in result["deleted"]: print(f"DELETED: {p}")
    elif cmd == "report":
        out = generate_report()
        print(f"Report generated: {out}")
    elif cmd == "hash" and len(sys.argv) == 3:
        print(hash_file(sys.argv[2]) or "File not found")
    else:
        print("Invalid command.")

