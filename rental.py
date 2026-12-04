"""Kölcsönzési szolgáltatás: a készlet és a bérlések szabályai."""
from typing import Iterable, Protocol

from models import Gear, Rental, RentalError


class RentalStore(Protocol):
    def load(self) -> list[Rental]: ...
    def save(self, rentals: Iterable[Rental]) -> None: ...


class RentalShop:
    def __init__(self, gear: Iterable[Gear], store: RentalStore):
        catalog = tuple(gear)
        self._catalog = {item.code: item for item in catalog}
        if len(self._catalog) != len(catalog):
            raise RentalError("Ismétlődő felszereléskód.")
        self._store = store
        records = store.load()
        self._rentals = {r.rental_id: r for r in records}
        active_codes = [r.gear_code for r in records if r.is_open]
        if (len(self._rentals) != len(records)
                or len(active_codes) != len(set(active_codes))
                or any(r.gear_code not in self._catalog for r in records)):
            raise RentalError("A mentés nem egyezik a készlettel vagy ismétlődő bérlést tartalmaz.")

    def _gear(self, code: str) -> Gear:
        code = code.strip().upper()
        if code not in self._catalog:
            raise RentalError(f"Ismeretlen felszereléskód: {code}")
        return self._catalog[code]

    def _available(self, code: str) -> bool:
        return not any(r.gear_code == code and r.is_open for r in self._rentals.values())

    def catalog(self) -> tuple[tuple[Gear, bool], ...]:
        return tuple((item, self._available(item.code)) for item in self._catalog.values())

    def rentals(self) -> tuple[Rental, ...]:
        return tuple(self._rentals.values())

    def quote(self, code: str, days: int) -> int:
        return self._gear(code).price(days)

    def _commit(self, record: Rental) -> Rental:
        updated = {**self._rentals, record.rental_id: record}
        # Csak sikeres mentés után változik a memóriában lévő állapot.
        self._store.save(updated.values())
        self._rentals = updated
        return record

    def rent(self, code: str, days: int) -> Rental:
        item = self._gear(code)
        if not self._available(item.code):
            raise RentalError(f"A(z) {item.code} már ki van kölcsönözve.")
        price = item.price(days)
        rental_id = max(self._rentals, default=0) + 1
        return self._commit(Rental(rental_id, item.code, days, price))

    def return_item(self, rental_id: int) -> Rental:
        if rental_id not in self._rentals:
            raise RentalError("Nincs ilyen bérlés.")
        return self._commit(self._rentals[rental_id].close())
