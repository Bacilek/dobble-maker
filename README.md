# Dobble Maker

Generátor vlastních balíčků karet ve stylu Dobble. Nahrajete obrázky, vyberete velikost balíčku (kolik různých obrázků bude existovat) a aplikace vytvoří PDF připravené k tisku: kulaté karty, na každé dvojici karet právě jeden společný obrázek.

Podrobná dokumentace karet a matematiky: [docs/DOBBLE.md](docs/DOBBLE.md)

## Spuštění (Windows)
1. Poprvé dvakrát klikněte na `start.bat` (vytvoří prostředí a nainstaluje knihovny; vyžaduje Python 3.10+).
2. Zástupce s ikonkou na plochu vytvoříte: `powershell -ExecutionPolicy Bypass -File install_shortcut.ps1`
3. Aplikace se otevře v prohlížeči na http://127.0.0.1:8765. Běží jen lokálně, obrázky nikam neodchází (ukládají se do `data/`).

## Použití
1. Přetáhněte obrázky. PNG s průhledností se jen ořízne; u obrázků s **jednobarevným (např. bílým) pozadím** se pozadí samo odstraní, jinak se obrázek ořízne do kruhu. Složité pozadí (fotky) odstranit neumí – takové obrázky předem zpracujte např. v Photopee, **nebo vložte emoji** a každé se samo vykreslí a uloží (barevný systémový font, na Windows Segoe UI Emoji). K dispozici jsou i hotové sady po 57 emoji (Zvířátka, Jídlo, Mix). Emoji jsou grafika výrobce fontu, určená pro osobní použití. Dále jsou k dispozici **zástupné dlaždice postav** (barevný kruh + emoji + jméno; Harry Potter, KPop Demon Hunters, Frozen, Miraculous, Wednesday = 31 postav = balíček 31 karet po 6). Nejsou to oficiální obrázky, slouží k náhledu rozložení. Dlaždici (nebo kterýkoli obrázek) nahradíte vlastním kliknutím na miniaturu nebo přetažením souboru na ni, pozice v balíčku zůstane. Panel „Hledání obrázků postav“ otevře Google Obrázky s hotovým dotazem (průhledné pozadí); nic se nestahuje.
2. Zadejte **kolik různých obrázků** má balíček mít (nebo nechte všechny nahrané). Aplikace nabídne možnosti (karet / symbolů na kartě) a doporučí tu s nejvíc kartami. Při 57 obrázcích je to originální Dobble (57 karet po 8, lze zkrátit na 55).
3. Nastavte průměr karty (výchozí 90 mm; originál se uvádí 83–90 mm), velikosti symbolů, natočení, seed.
4. Náhled a stažení **PDF** nebo **Word (.docx)** (A4 nebo Letter, kulaté karty s řeznou čárou). Tiskněte na 100 %.

Záložka **Testovací sady** obsahuje hotové ukázky (57/55, 57, 56 a 58 obrázků) s ověřením počtů i „právě 1 společného symbolu“ u každé dvojice a s možností kliknout na dvě karty a vidět jejich společný symbol.

## Vývoj
```
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m app.server
```

Struktura: `dobble/engine.py` (projektivní rovina nad GF(q)), `dobble/layout.py` (rozmístění symbolů), `dobble/pdf.py` (sazba), `app/` (Flask server + web UI).

### Hromadný import vlastních obrázků postav

Tlačítko **Importovat složku(y) podle názvů postav** (nebo přetažení složky na rámeček „Obrázky“) přiřadí soubory k zástupným dlaždicím podle názvu souboru, případně i složky: `elsa.png`, `Hermiona.jpg`, `Frozen/Olaf.png`, `dumbledore.png`, `cat-noir.png`. Diakritika, velikost písmen, číselné prefixy a běžné anglické názvy (Dumbledore, Snape, Ladybug, Hawk Moth…) nevadí. Pořadí i počet karet zůstanou stejné, obrázek jen nahradí dlaždici. Po importu aplikace vypíše, co se nepřiřadilo, co je nejednoznačné a které postavy mají stále zástupnou dlaždici. Pozadí se odstraní automaticky jen u jednobarevných obrázků; ostatní nahrávejte jako PNG s průhledností.
