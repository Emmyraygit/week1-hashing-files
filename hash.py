import hashlib
import os

def hash_file(path):
    try:
        with open(path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    except FileNotFoundError:
        return "File not found"
    except Exception as e:
        return f"Error: {e}"

folder = "test_folder"
if not os.path.exists(folder):
    print("test_folder not found")
else:
    for filename in sorted(os.listdir(folder)):
        filepath = os.path.join(folder, filename)
        if os.path.isfile(filepath):
            print(f"{filename}: {hash_file(filepath)}")
