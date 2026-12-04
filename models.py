"""A túrakölcsönző üzleti objektumai."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace


class RentalError(ValueError):
    """Felhasználónak megjeleníthető üzleti hiba."""


def check_days(days: int) -> None:
    if type(days) is not int or days < 1:
        raise RentalError("A napok száma pozitív egész legyen.")


@dataclass(frozen=True) #nem kell init | nem megváltoztathatóak a propok
class Gear(ABC):
    code: str
    name: str
    daily_rate: int

    def __post_init__(self) -> None: #példányosítás után ellenőrzés, ha nem jó a paraméter, akkor hibát dob
        if not self.code.strip() or not self.name.strip(): #strip levágja a szó elejéről és végéről a felesleges whitespace karaktereket
            raise RentalError("A felszerelés kódja és neve kötelező.")
        if type(self.daily_rate) is not int or self.daily_rate < 1:
            raise RentalError("A napidíj legyen pozitív egész forint.")

    def price(self, days: int) -> int:
        """A közös ellenőrzés után a konkrét eszköz áraz."""
        check_days(days)
        return self._price(days)

    @abstractmethod
    def _price(self, days: int) -> int:
        """Az adott eszköz díjszámítása, egész forintban."""


class Backpack(Gear):
    def _price(self, days: int) -> int:
        return self.daily_rate * days


class Tent(Gear):
    def _price(self, days: int) -> int:
        total = self.daily_rate * days
        # Legalább három napra a teljes díjból 10% kedvezmény jár.
        return total * 90 // 100 if days >= 3 else total


class GPS(Gear):
    setup_fee = 1200

    def _price(self, days: int) -> int:
        return self.daily_rate * days + self.setup_fee


@dataclass(frozen=True)
class Rental:
    rental_id: int
    gear_code: str
    days: int
    price_ft: int
    # Külső kód nem tudja egy meglévő példány attribútumát átírni.
    _returned: bool = field(default=False, repr=False)

    def __post_init__(self) -> None:
        check_days(self.days)
        if (type(self.rental_id) is not int or self.rental_id < 1
                or not isinstance(self.gear_code, str) or not self.gear_code.strip()
                or type(self.price_ft) is not int or self.price_ft < 1
                or type(self._returned) is not bool):
            raise RentalError("Érvénytelen bérlési adat.")

    @property
    def is_open(self) -> bool:
        return not self._returned

    def close(self) -> "Rental":
        if not self.is_open:
            raise RentalError("Ezt a bérlést már lezárták.")
        return replace(self, _returned=True)


def sample_catalog() -> tuple[Gear, ...]:
    return (
        Backpack("B01", "Túrahátizsák", 1500),
        Tent("S01", "Kétszemélyes sátor", 2500),
        GPS("G01", "Kézi GPS", 1800),
    )
