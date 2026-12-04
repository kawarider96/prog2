import argparse
from pathlib import Path

from models import RentalError, sample_catalog
from rental import RentalShop
from storage import JsonStore, MemoryStore


def money(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " Ft"


def list_gear(shop: RentalShop) -> None:
    for item, available in shop.catalog():
        status = "elérhető" if available else "kölcsönözve"
        print(f"  {item.code} | {item.name:<20} | {money(item.daily_rate)}/nap | {status}")


def demo() -> None:
    shop = RentalShop(sample_catalog(), MemoryStore())
    print("\n=== TÚRAKÖLCSÖNZŐ | OOP-bemutató ===")
    print("\n1. Ugyanaz a price(3) hívás, három különböző árazási szabály:")
    for item, _ in shop.catalog():
        print(f"  {item.name:<20} {money(item.price(3)):>10}  ({type(item).__name__})")
    print("\n2. Sátor kölcsönzése három napra:")
    rental = shop.rent("S01", 3)
    print(f"  Bérlés: #{rental.rental_id}, díj: {money(rental.price_ft)}")
    list_gear(shop)
    print("\n3. Mi történik, ha ugyanezt a sátrat újra kikérjük?")
    try:
        shop.rent("S01", 1)
    except RentalError as exc:
        print(f"  A program megállítja a műveletet: {exc}")
    print("\n4. Visszavétel; a sátor ismét elérhető:")
    shop.return_item(rental.rental_id)
    list_gear(shop)
    print("\nA demó nem ír fájlt.")


def menu(shop: RentalShop) -> None:
    print("=== TÚRAKÖLCSÖNZŐ ===")
    while True:
        try:
            choice = input("\n1 Készlet | 2 Árajánlat | 3 Kölcsönzés | 4 Visszavétel | 5 Bérlések | 0 Kilépés\n> ").strip()
            if choice == "0":
                return
            if choice == "1":
                list_gear(shop)
            elif choice in ("2", "3"):
                code = input("Felszereléskód (pl. S01): ")
                days = int(input("Hány napra? "))
                if choice == "2":
                    print(f"Árajánlat: {money(shop.quote(code, days))}")
                else:
                    record = shop.rent(code, days)
                    print(f"Bérlés létrejött: #{record.rental_id}, díj: {money(record.price_ft)}")
            elif choice == "4":
                record = shop.return_item(int(input("Bérlés sorszáma: ")))
                print(f"Bérlés lezárva: #{record.rental_id}")
            elif choice == "5":
                records = shop.rentals()
                if not records:
                    print("Még nincs bérlés.")
                for record in records:
                    status = "aktív" if record.is_open else "lezárt"
                    print(f"#{record.rental_id} | {record.gear_code} | {record.days} nap | "
                          f"{money(record.price_ft)} | {status}")
            else:
                print("Válassz 0 és 5 között.")
        except RentalError as exc:
            print(f"Hiba: {exc}")
        except ValueError:
            print("Egész számot adj meg.")
        except OSError as exc:
            print(f"Nem sikerült menteni: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nKilépés.")
            return


def main() -> int:
    parser = argparse.ArgumentParser(description="Túrafelszerelés-kölcsönző")
    parser.add_argument("--demo", action="store_true", help="bemutató adatmódosítás nélkül")
    parser.add_argument("--data", type=Path, default=Path(__file__).with_name("rentals.json"),
                        help="a bérléseket tároló JSON-fájl helye")
    args = parser.parse_args()
    if args.demo:
        demo()
        return 0
    try:
        shop = RentalShop(sample_catalog(), JsonStore(args.data))
    except (OSError, RentalError) as exc:
        parser.exit(1, f"Nem sikerült elindítani: {exc}\n")
    menu(shop)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
