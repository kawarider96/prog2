# Túrakölcsönző

Konzolos Python-alkalmazás, amely túrafelszereléseket áraz, kölcsönöz és vesz vissza. A három felszereléstípus eltérő árazása látványosan mutatja meg a polimorfizmust. A program egygépes bemutató, nem többfelhasználós foglalási rendszer.

## Indítás Windows alatt

Csomagold ki a ZIP-et. Nyisd meg a kicsomagolt **turakolcsonzo** mappát a terminálban.

```powershell
py main.py --demo
py main.py
py -m unittest -v
```

- **Első parancs:** előre megírt, mindig ugyanúgy futó bemutató; nem módosít fájlt.
- **Második:** használható menü, amely a bérléseket a mappában lévő `rentals.json` fájlba menti. Külön próbaadathoz: `py main.py --data proba.json`.
- **Harmadik:** az automatikus tesztek. Linuxon vagy macOS-en `py` helyett `python3`.


| Fájl | Szerep |
| --- | --- |
| `models.py` | Felszereléstípusok, árazás, bérlésobjektum |
| `rental.py` | Kölcsönzés, visszavétel, ütközés ellenőrzése |
| `storage.py` | Cserélhető memóriás vagy JSON-os tárolás |
| `main.py` | Menü és órai demó |
| `test_rental.py` | Tesztek az árazásra, a bérlésre és a tárolásra |

## Osztálykapcsolatok

```text
Gear (absztrakt)
├── Backpack   napidíj × nap
├── Tent       3 naptól 10% kedvezmény
└── GPS        napidíj × nap + 1 200 Ft

RentalShop
├── Gear objektumok katalógusa
├── Rental objektumok nyilvántartása
└── RentalStore szerződés alapján tárol: MemoryStore vagy JsonStore
```

**Absztrakció:** A `Gear` kimondja, mit tud minden felszerelés: árat ad. A konkrét számítást nem ő találja ki.  
**Öröklődés:** A három típus megörökli a közös adatokat és az árazás előtti ellenőrzést.  
**Polimorfizmus:** A klienskód mindegyikre ugyanazt a `price(days)` metódust hívja. A `Gear.price()` az adott objektum felülírt `_price()` metódusát futtatja, típusvizsgáló elágazás nélkül.  
**Egységbezárás:** A kölcsönző a saját metódusain keresztül változtatja a bérléseket; a bérlésobjektum kívülről nem módosítható mezőnként. Egy lezárás új, lezárt példányt ad. A Python aláhúzása belső használatot jelölő konvenció, nem Java-szerű hozzáférés-tiltás.  
**Objektumok együttműködése:** A `RentalShop` tárolót kap, nem annak leszármazottja. A tárolási mód cserélhető az üzleti szabályok átírása nélkül.

Az árak kitaláltak. Minden felszerelésből egy darab van, az ár előre rögzül, és a visszavétel nem számolja újra.
