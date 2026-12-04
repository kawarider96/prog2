"""Cserélhető memóriás és fájlos tárolás."""
import json
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Iterable

from models import Rental, RentalError


class MemoryStore:
    def __init__(self) -> None:
        self._records: tuple[Rental, ...] = ()

    def load(self) -> list[Rental]:
        return list(self._records)

    def save(self, rentals: Iterable[Rental]) -> None:
        self._records = tuple(rentals)


class JsonStore:
    def __init__(self, path: Path):
        self._path = path

    def load(self) -> list[Rental]:
        try:
            raw = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return []
        try:
            entries = json.loads(raw)
            if not isinstance(entries, list):
                raise TypeError("Nem lista.")
            return [Rental(**entry) for entry in entries]
        except (ValueError, TypeError) as exc:
            raise RentalError(f"Hibás bérlési adatfájl: {self._path}. Nem írom felül.") from exc

    def save(self, rentals: Iterable[Rental]) -> None:
        payload = json.dumps([asdict(r) for r in rentals], ensure_ascii=False, indent=2)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", delete=False,
                                    dir=self._path.parent) as output:
                temporary = Path(output.name)
                output.write(payload + "\n")
            temporary.replace(self._path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
