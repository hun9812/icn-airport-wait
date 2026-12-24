import os
from datetime import datetime, timezone
from pathlib import Path

import httpx

from airport_wait.collector import Collector
from airport_wait.incheon_api import T1_URL, IncheonApiSource
from airport_wait.local_store import LocalRawStore

# T1_URL = "https://apis.data.go.kr/B551177/statusOfDepartureCongestion/getDepartureCongestion"

def main() -> None:
    service_key = os.environ["DATA_GO_KR_KEY"]

    with httpx.Client(timeout=10) as client:
        source = IncheonApiSource(url=T1_URL, service_key=service_key, client=client)
        store = LocalRawStore(base_dir=Path("data/raw/t1"))
        collector = Collector(
            source=source,
            store=store,
            clock=lambda: datetime.now(timezone.utc),
        )
        collector.run_once()

    print("저장 완료")


if __name__ == "__main__":
    main()
