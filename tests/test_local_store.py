from datetime import datetime, timezone

from airport_wait.local_store import LocalRawStore


def test_save_writes_raw_bytes_to_file(tmp_path):
    store = LocalRawStore(base_dir=tmp_path)
    collected_at = datetime(2026, 12, 22, 0, 30, 15, tzinfo=timezone.utc)

    store.save(b'{"waiting": 625}', collected_at)

    saved_file = tmp_path / "2026-12-22" / "003015.json"
    assert saved_file.read_bytes() == b'{"waiting": 625}'
