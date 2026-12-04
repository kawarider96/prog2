import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from models import Gear, Rental, RentalError, sample_catalog
from rental import RentalShop
from storage import JsonStore, MemoryStore


class RentalTests(unittest.TestCase):
    def setUp(self):
        self.catalog = sample_catalog()
        self.shop = RentalShop(self.catalog, MemoryStore())

    def test_abstract_gear(self):
        with self.assertRaises(TypeError):
            Gear("X", "Elvont eszköz", 1000)

    def test_three_pricing_rules(self):
        self.assertEqual([item.price(3) for item in self.catalog], [4500, 6750, 6600])
        self.assertEqual(self.shop.quote("s01", 2), 5000)

    def test_invalid_days(self):
        for days in (0, -1, 1.5, True):
            with self.subTest(days=days), self.assertRaises(RentalError):
                self.shop.rent("S01", days)
        self.assertEqual(self.shop.rentals(), ())

    def test_unknown_gear(self):
        with self.assertRaises(RentalError):
            self.shop.quote("NINCS", 1)

    def test_no_double_rental(self):
        self.shop.rent("S01", 3)
        with self.assertRaisesRegex(RentalError, "már ki van kölcsönözve"):
            self.shop.rent("S01", 1)
        self.assertEqual(len(self.shop.rentals()), 1)

    def test_return_and_rent_again(self):
        first = self.shop.rent("S01", 3)
        closed = self.shop.return_item(first.rental_id)
        self.assertFalse(closed.is_open)
        self.assertEqual(closed.price_ft, first.price_ft)
        second = self.shop.rent("S01", 1)
        self.assertGreater(second.rental_id, first.rental_id)
        with self.assertRaisesRegex(RentalError, "már lezárták"):
            self.shop.return_item(first.rental_id)

    def test_rental_cannot_be_mutated_from_outside(self):
        record = self.shop.rent("B01", 1)
        with self.assertRaises(FrozenInstanceError):
            record.days = 0

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            store = JsonStore(Path(folder) / "rentals.json")
            first = RentalShop(self.catalog, store)
            rented = first.rent("G01", 2)
            second = RentalShop(self.catalog, store)
            self.assertEqual(second.rentals(), (rented,))
            second.return_item(rented.rental_id)
            third = RentalShop(self.catalog, store)
            self.assertFalse(third.rentals()[0].is_open)

    def test_corrupt_json_is_not_rewritten(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rentals.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(RentalError, "Nem írom felül"):
                RentalShop(self.catalog, JsonStore(path))
            self.assertEqual(path.read_text(encoding="utf-8"), "{")

    def test_failed_save_does_not_change_live_state(self):
        class FailingStore(MemoryStore):
            def save(self, rentals):
                raise OSError("Teszt: nem írható a fájl.")

        shop = RentalShop(self.catalog, FailingStore())
        with self.assertRaises(OSError):
            shop.rent("B01", 1)
        self.assertEqual(shop.rentals(), ())

    def test_invalid_saved_state_is_rejected(self):
        store = MemoryStore()
        store.save([Rental(1, "B01", 1, 1500), Rental(2, "B01", 2, 3000)])
        with self.assertRaises(RentalError):
            RentalShop(self.catalog, store)


if __name__ == "__main__":
    unittest.main()
