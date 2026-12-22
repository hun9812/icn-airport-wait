from collections.abc import Callable
from datetime import datetime
from typing import Protocol

class Source(Protocol):
    def fetch(self) -> bytes: ...

class Rawstore(Protocol):
    def save(self, raw: bytes, collected_at: datetime) -> None: ...

class Collector:
    def __init__(self, source: Source, store: Rawstore, clock: Callable[[], datetime]) -> None:
        self._source = source
        self._store = store
        self._clock = clock

    def run_once(self) -> None:
        raw = self._source.fetch()            # 1. 데이터 받기
        collected_at = self._clock()          # 2. 지금 시각
        self._store.save(raw, collected_at)   # 3. 둘을 같이 저장

