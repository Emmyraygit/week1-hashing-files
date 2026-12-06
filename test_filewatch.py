from filewatch import hash_file, walk_and_hash, save_baseline, load_baseline, compare

def test_hash_file(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("hello")
    assert hash_file(f) is not None
    assert len(hash_file(f)) == 64

def test_hash_file_missing_returns_none(tmp_path):
    assert hash_file(tmp_path / "nope.txt") is None

def test_save_and_load_baseline(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / "b.txt").write_text("world")
    saved = save_baseline(tmp_path, tmp_path / "baseline.json")
    loaded = load_baseline(tmp_path / "baseline.json")
    assert saved == loaded
    assert len(loaded) == 2

def test_compare_detects_added(tmp_path):
    baseline = {"a.txt": "111"}
    current = {"a.txt": "111", "b.txt": "222"}
    assert compare(baseline, current)["added"] == ["b.txt"]

def test_compare_detects_modified(tmp_path):
    baseline = {"a.txt": "111"}
    current = {"a.txt": "999"}
    assert compare(baseline, current)["modified"] == ["a.txt"]

def test_compare_detects_deleted(tmp_path):
    baseline = {"a.txt": "111", "b.txt": "222"}
    current = {"a.txt": "111"}
    assert compare(baseline, current)["deleted"] == ["b.txt"]

def test_walk_empty_folder(tmp_path):
    assert walk_and_hash(tmp_path) == {}
