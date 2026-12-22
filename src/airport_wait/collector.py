from collections.abc import Callable
# Callable[[int, str], bool] : function gets int, str as input parameter, return bool

from datetime import datetime

from typing import Protocol

class Source(Protocol):
    def fetch(self) -> bytes: ...


# Protocol 로 save() method가 있으면 Rawstore로 인정한다.
# def store(store: Rawstore):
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

