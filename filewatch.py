import os, sys, json, hashlib, time, logging, fnmatch

logging.basicConfig(
    filename="FileWatch.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def load_ignore():
    patterns = []
    try:
        with open(".filewatchignore") as f:
            for line in f:
                if line.strip():
                    patterns.append(line.strip())
    except FileNotFoundError:
        pass
    return patterns

def is_ignored(path, patterns):
    for pat in patterns:
        if fnmatch.fnmatch(path, pat) or fnmatch.fnmatch(os.path.basename(path), pat) or pat in path:
            return True
    return False

def hash_file(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                h.update(chunk)
        return h.hexdigest()
    except PermissionError:
        logging.info(f"PERMISSION DENIED: {path}")
        return None
    except FileNotFoundError:
        logging.info(f"FILE DISAPPEARED: {path}")
        return None
    except OSError as e:
        logging.info(f"ERROR: {path} {e}")
        return None

def scan(folder, patterns):
    state = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not is_ignored(os.path.join(root, d), patterns)]
        for name in files:
            full = os.path.join(root, name)
            if is_ignored(full, patterns):
                continue
            hv = hash_file(full)
            if hv:
                state[full] = hv
    return state

def watch(folder, interval=5):
    patterns = load_ignore()
    print(f"Monitoring {folder} every {interval}s... Press Ctrl+C to stop")
    logging.info(f"Started monitoring {folder}")
    try:
        with open("baseline.json") as f:
            prev = json.load(f)
    except FileNotFoundError:
        prev = scan(folder, patterns)
        with open("baseline.json", "w") as f:
            json.dump(prev, f, indent=2)
    try:
        while True:
            curr = scan(folder, patterns)
            for p in curr:
                if p not in prev:
                    logging.info(f"ADDED: {p}")
                    print(f"\033[92m[ALERT] ADDED: {p}\033[0m")
                elif curr[p] != prev[p]:
                    logging.info(f"MODIFIED: {p}")
                    print(f"\033[93m[ALERT] MODIFIED: {p}\033[0m")
            for p in prev:
                if p not in curr:
                    logging.info(f"DELETED: {p}")
                    print(f"\033[91m[ALERT] DELETED: {p}\033[0m")
            prev = curr
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nMonitor stopped cleanly.")
        logging.info("Monitor stopped by user")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python filewatch.py watch <folder> [seconds]")
        sys.exit(1)
    cmd, folder = sys.argv[1], sys.argv[2]
    if cmd == "watch":
        sec = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        watch(folder, sec)
    else:
        print("For Week 3, use: watch")
