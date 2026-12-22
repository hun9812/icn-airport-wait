from datetime import datetime
from pathlib import Path


class LocalRawStore:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir

    def save(self, raw: bytes, collected_at: datetime) -> None:
        folder = self._base_dir / collected_at.strftime("%Y-%m-%d")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / collected_at.strftime("%H%M%S.json")
        path.write_bytes(raw)

