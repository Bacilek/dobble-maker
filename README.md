# Dobble Maker

Generátor vlastních balíčků karet ve stylu Dobble. Nahrajete obrázky, vyberete velikost balíčku (kolik různých obrázků bude existovat) a aplikace vytvoří PDF připravené k tisku: kulaté karty, na každé dvojici karet právě jeden společný obrázek.

Podrobná dokumentace karet a matematiky: [docs/DOBBLE.md](docs/DOBBLE.md)

## Spuštění (Windows)
1. Poprvé dvakrát klikněte na `start.bat` (vytvoří prostředí a nainstaluje knihovny; vyžaduje Python 3.10+).
2. Zástupce s ikonkou na plochu vytvoříte: `powershell -ExecutionPolicy Bypass -File install_shortcut.ps1`
3. Aplikace se otevře v prohlížeči na http://127.0.0.1:8765. Běží jen lokálně, obrázky nikam neodchází (ukládají se do `data/`).

## Použití
1. Přetáhněte obrázky (PNG s průhledností vypadá nejlépe; neprůhledné se ořežou do kruhu).
2. Zvolte velikost balíčku, např. 57 obrázků = 57 karet po 8 symbolech (originální Dobble), případně zkraťte na 55 karet.
3. Nastavte průměr karty (výchozí 83 mm), velikosti symbolů, natočení, seed.
4. Náhled a „Stáhnout PDF“ (A4 nebo Letter, kulaté karty s řeznou čárou).

## Vývoj
```
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m app.server
```

Struktura: `dobble/engine.py` (projektivní rovina nad GF(q)), `dobble/layout.py` (rozmístění symbolů), `dobble/pdf.py` (sazba), `app/` (Flask server + web UI).
