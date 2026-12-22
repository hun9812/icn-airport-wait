from datetime import datetime, timezone

import pytest

from airport_wait.collector import Collector

class FakeSource:
    # fake that always gives normal response
    def fetch(self) -> bytes:
        return b'{"waiting": 625}'

class BrokenSource:
    # fake that always gives abnormal response
    def fetch(self) -> bytes:
        raise RuntimeError("API down")

class FakeStore:
    # fake that store in list instead of file
    def __init__(self) -> None:
        self.saved = []

    def save(self, raw: bytes, collected_at: datetime) -> None:
        self.saved.append((raw, collected_at))


def test_run_once_saves_raw_response_with_time():
    now = datetime(2026, 12, 22, 0, 0, tzinfo=timezone.utc)
    store = FakeStore()
    collector = Collector(source=FakeSource(), store=store, clock=lambda: now)

    collector.run_once()

    assert store.saved == [(b'{"waiting": 625}', now)]


def test_run_once_saved_nothing_when_fetch_fails():
    now = datetime(2026, 12, 22, 0, 0, tzinfo=timezone.utc)
    store = FakeStore()
    collector = Collector(source=BrokenSource(), store=store, clock=lambda: now)

    with pytest.raises(RuntimeError):
        collector.run_once()

    assert store.saved == []
