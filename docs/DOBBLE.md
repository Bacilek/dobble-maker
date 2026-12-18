# Dobble – source of truth (karty)

Tento dokument je jediný zdroj pravdy o tom, jak je postavený balíček karet Dobble (v USA *Spot it!*) a jak ho generovat. Pravidla hry záměrně neřešíme, jen **karty**.

> Legenda důvěryhodnosti: **[jisté]** = matematika / široce potvrzené, **[ověřit]** = z maloobchodních výpisů, rozměry se mezi edicemi liší.

---

## 1. Originální balíček (klasický Dobble)

| Vlastnost | Hodnota |
|---|---|
| Počet karet | **55** [jisté] |
| Symbolů na kartě | **8** [jisté] |
| Různých symbolů v balíčku | **57** (některé zdroje a obaly uvádějí 50 – záleží na edici) [jisté pro matematický model] |
| Kolikrát je symbol v balíčku | 8× (v plné rovině). V 55kartovém balíčku matematicky: 42 symbolů 8×, 14 symbolů 7×, 1 symbol 6× (viz níže) |
| Společné symboly 2 libovolných karet | **právě 1** [jisté] |
| Tvar karty | kulatý |
| Průměr karty | **≈ 83–90 mm** [ověřit – zdroje se liší, v aplikaci nastavitelné; výchozí 90 mm] |
| Krabička/plechovka | cca 97 × 97 × 45 mm (pro orientaci) [ověřit] |

### Rozměr karty – co říkají zdroje (oficiální specifikace nenalezena)
| Zdroj | Údaj |
|---|---|
| Popis produktu Asmodee na Amazonu (Dobble classic, Minions…) | „55 kulatých karet o průměru cca **9 cm**“ |
| EVORETRO (průvodce uskladněním) | kolem **8,5 cm** |
| Výpis na eBay / Target Q&A | **83 mm (3¼″)** |
| Dobble Kids | cca **8 cm** (jiná edice) |
| Krabička (plechovka) | cca 9,5 × 9,5 × 4,5 cm až 13 × 13 × 5 cm podle edice |

Závěr: rozumné rozmezí je **83–90 mm**. Aplikace používá výchozích **90 mm** (uváděno výrobcem v popisech) a průměr lze změnit; hra se hraje stejně s libovolným průměrem.

### Proč 55 a ne 57
Matematicky dokonalý balíček má **57 karet** (viz kap. 2). Výrobce vydává **55**, protože se prý lépe tiskne na strojích pro standardní hrací karty (Wikipedia). Odebrání libovolných karet vlastnost „každé dvě mají právě 1 společný" **nenaruší**. Odebrané dvě karty mají vždy právě 1 společný symbol, takže při 55 kartách je 1 symbol na 6 kartách, 14 symbolů na 7 a zbylých 42 na 8 (aplikace to počítá: 6×:1, 7×:14, 8×:42). Jedna matematická zpráva uvádí, že symboly v komerčním balíčku jsou „7 nebo 8×“; to nelze s pravidlem „1 společný“ u dvou odebraných karet slučit, takže přesné rozdělení v prodávané hře zůstává neověřeno.

### Pozor na „8" – nejčastější záměna
- **8 = symbolů na kartě** = n + 1
- **n = 7 = řád roviny** (základní hra)
- 57 = n² + n + 1 = 49 + 7 + 1

Řád n = 8 by dal 9 symbolů na kartě a 73 karet – to je **jiný**, větší balíček, ne základní hra.

---

## 2. Matematika: konečná projektivní rovina

Dobble je **konečná projektivní rovina řádu n**. Karty = „přímky", symboly = „body". Pro řád n platí:

| Veličina | Vzorec |
|---|---|
| Symbolů na kartě | n + 1 |
| Karet v plném balíčku | n² + n + 1 |
| Různých symbolů | n² + n + 1 (stejně jako karet) |
| Karet, na kterých je každý symbol | n + 1 |
| Společných symbolů 2 karet | 1 |

Rovina existuje, když je **n prvočíslo nebo mocnina prvočísla** (Bruck–Ryser vylučuje např. 6; n = 10 vyloučeno výpočtem; 12 je neznámé).

| n | Symbolů/kartu (n+1) | Karet = symbolů (n²+n+1) | Poznámka |
|---|---|---|---|
| 1 | 2 | 3 | triviální |
| 2 | 3 | 7 | Fanova rovina |
| 3 | 4 | 13 | |
| 4 | 5 | 21 | GF(4) |
| 5 | 6 | 31 | |
| 7 | **8** | **57** | **originální Dobble** (z toho vydáno 55) |
| 8 | 9 | 73 | GF(8) |
| 9 | 10 | 91 | GF(9) |
| 11 | 12 | 133 | |
| 13 | 14 | 183 | |
| 6, 10, 12 | – | – | neexistuje / neznámo → nepodporovat |

**Pozor: n není počet symbolů.** n je jen „řád“, z něhož se počítají obě skutečná čísla: n+1 symbolů na kartě a n²+n+1 různých symbolů v celé hře.

**Nejmenší příklad, n = 2** (7 symbolů A–G, 3 na kartě, 7 karet):

```
1: A B C     5: B E G
2: A D E     6: C D G
3: A F G     7: C E F
4: B D F
```

**Odvození:** vezměme kartu s k symboly. Každá další karta s ní sdílí právě 1 symbol, takže přes každý z k symbolů vede stejný počet n dalších karet. Karet je pak 1 + k·n; aby to platilo i naopak, musí být k = n+1, tedy (n+1)·n + 1 = n²+n+1.

Důležitý důsledek pro layout: **čím větší n, tím víc symbolů se musí vejít na jednu kartu** → symboly menší. Pro tisk na kartu Ø 83 mm je praktický strop n = 7 (8 symbolů), n = 8 (9 symbolů) je ještě rozumné, n ≥ 9 už jsou symboly malé.

---

## 3. Jak zajistit, že každé dvě karty mají právě 1 společný symbol

### 3.1 Konstrukce pro prvočíslo n (např. 2, 3, 5, 7, 11)
Symboly číslujeme 0 … n²+n. Karty se staví ve třech skupinách:

1. **1 karta:** symboly `0, 1, …, n`.
2. **n karet** (i = 0…n−1): symbol `0`, pak symboly `n+1+i·n + j` pro j = 0…n−1.
3. **n² karet** (i, j = 0…n−1): symbol `i+1`, pak pro k = 0…n−1 symbol `n+1 + k·n + ((i·k + j) mod n)`.

Ověření vždy provedeme programově (kap. 6).

### 3.2 Pro mocniny prvočísel (n = 4, 8, 9)
Modulární aritmetika nestačí, je potřeba **konečné těleso GF(pᵏ)** (např. GF(4), GF(8), GF(9)). Řešení: reprezentovat prvky tělesa jako polynomy nad GF(p) modulo ireducibilní polynom; sčítání a násobení pak počítat v těchto polynomech. Nahrazuje `(i·k + j) mod n` operací `i ⊗ k ⊕ j` v GF(n).

Alternativa bez těles: stavba přes homogenní souřadnice – body a přímky jsou trojice (x:y:z) nad GF(n); bod leží na přímce, když `a·x + b·y + c·z = 0`. Funguje stejně pro všechny řády.

### 3.3 Co když obrázků není přesně n² + n + 1
**Jak to řeší aplikace:** uživatel zadá libovolný počet **různých obrázků** N (nanejvýš tolik, kolik nahrál). Aplikace spočítá možnosti: plný balíček největšího řádu s n²+n+1 ≤ N (zbylé obrázky zůstanou nevyužité), nebo balíček vyššího řádu zmenšený odebíráním symbolů na přesně N (viz 3.4), a doporučí variantu s nejvíc kartami. Volitelně lze počet karet zkrátit (např. na 55 jako originál); vlastnost „právě 1 společný symbol“ se tím neporuší.

Obecný postup pro N nahraných obrázků:
1. Vybrat **největší podporovaný řád n**, pro který `n² + n + 1 ≤ N`.
2. Použít prvních n² + n + 1 obrázků, zbylé nevyužít (aplikace to uživateli oznámí a nabídne přiřazení).
3. Volitelně zkrátit balíček (třeba na 55 jako originál): odebrání karet vlastnost zachovává.
4. Pokud uživatel nechce zahodit obrázky, nabídnout **vyšší řád a zkrácení symbolů**: použít řád n a doplnit chybějící obrázky duplikáty/generovanými – ne doporučeno, jen jako volba.

| Obrázků N | Nejvyšší řád | Symbolů/kartu | Karet (plný balíček) |
|---|---|---|---|
| 7 – 12 | 2 | 3 | 7 |
| 13 – 20 | 3 | 4 | 13 |
| 21 – 30 | 4 | 5 | 21 |
| 31 – 56 | 5 | 6 | 31 |
| 57 – 72 | 7 | 8 | 57 |
| 73 – 90 | 8 | 9 | 73 |
| 91 – 132 | 9 | 10 | 91 |
| 133 – 182 | 11 | 12 | 133 |

(Řád 6 neexistuje, proto pro 31–56 obrázků zůstává n = 5, pokud se symboly neodebírají – viz 3.4.)

### 3.4 Přesně N různých obrázků: odebírání symbolů
Chcete-li přesně N různých obrázků, kde N není n²+n+1, lze z roviny vyššího řádu **odebrat symbol včetně všech karet, které jej obsahují**. Samotné smazání symbolu z karet nestačí: dvojice karet, které se protínaly jen v něm, by už žádný společný symbol neměla. Zbylé karty (přímky neprocházející odebraným bodem) se protínají v právě jednom zbylém bodě.

Ztráta karet: odebraný bod leží na n+1 kartách. Příklady (hledá se odebrání s co nejmenší ztrátou):

| N obrázků | Nejlepší možnost | Karet | Symbolů/kartu | Poznámka |
|---|---|---|---|---|
| 57 | řád 7, plná | 57 | 8 | originální Dobble (55 po zkrácení) |
| 56 | řád 7 − 1 symbol | **49** | 8 | 57 − 8 karet obsahujících odebraný symbol; 1 176 = C(49,2) dvojic ověřeno |
| 58 | řád 7, plná | 57 | 8 | 1 obrázek zbyde nevyužit |
| 58 | řád 8 zmenšený na 58 symbolů | 18 | 9 | využije všech 58, ale karet je málo (heuristické hledání) |

Vyšší řád tedy karty dramaticky ztrácí: 58. obrázek nelze k originálu „přidat zadarmo“. Nejlepší je 57 karet a jeden obrázek nevyužít. Aplikace u zadaného N vždy vypíše možnosti a doporučí tu s nejvíc kartami.

---

## 4. Vzhled karty: velikost, rotace, rozložení

Pozorování z originálních karet:
- Symboly mají **různou velikost** (na jedné kartě 1–2 velké, ostatní střední/malé; poměr zhruba 1 : 2 až 1 : 2,5).
- Každý symbol je **natočený o libovolný úhel** (0–360°) – proto lze společný symbol najít, i když je „vzhůru nohama".
- **Stejný symbol se na různých kartách liší velikostí i rotací** – to je záměr, ztěžuje hledání podle velikosti.
- Symboly se **nepřekrývají** a nepřesahují okraj kruhu; mezery jsou malé a rovnoměrné.
- Symboly se nezrcadlí (nezmění se chiralita).

### Doporučený algoritmus rozložení (pro aplikaci)
1. Pro každou kartu: n+1 symbolů, náhodný (seedovaný) poloměr z rozsahu `[r_min, r_max]` (výchozí poměr 0,55–1,0 vůči základní velikosti).
2. Umístit symboly v kruhu o poloměru `R_karty − okraj`, postupně od největšího: náhodná pozice, test kolize s již umístěnými (kruhová aproximace symbolu; lépe skutečná maska z alfa kanálu).
3. Při neúspěchu: zmenšit symbol o 5 %, opakovat; po N pokusech celé rozložení znovu s novým seedem.
4. Náhodná rotace 0–360° pro každý symbol.
5. Seed = hash(globální seed, číslo karty) → **reprodukovatelný tisk**.

### Parametry (nastavitelné v aplikaci)
| Parametr | Výchozí |
|---|---|
| Průměr karty | 83 mm |
| Okraj uvnitř karty | 3 mm |
| Min./max. velikost symbolu | 0,55× / 1,0× základu |
| Rotace | 0–360° (lze vypnout) |
| Seed | náhodný, zobrazený |

---

## 5. Tisk

| Parametr | Hodnota |
|---|---|
| Papír | A4, 210 × 297 mm |
| Karta | kruh, Ø 90 mm (nastavitelné; zdroje uvádějí 83–90 mm) |
| Rozložení | mřížka 2 × 3 = **6 karet na stranu** (Ø 90 mm + mezera 2 mm: 2 × 92 = 184 mm do 210; 3 × 92 = 276 mm do 297; okraj papíru ≥ 5 mm) |
| Spadávka (bleed) | 3 mm (volitelné) |
| Ořezové značky | ano (volitelné) |
| Rozlišení obrázků | 300 DPI (min. 600 px na symbol velkého rozměru) |
| Formát výstupu | PDF (vektorový kruh + vložené PNG s průhledností) |
| Rub | volitelně jednotný vzor (duplexní tisk) |

Pozn.: Počet stran = ⌈karet / 6⌉; 55 karet = 10 stran, 57 karet = 10 stran. Při Ø 83 mm vychází stejná mřížka 2 × 3 (kratší strana pojme 2 karty, delší 3). Rozvržení „do hexagonu“ (střídavé řady) by u 83 mm pojalo víc karet, ale do ořezu kruhovým děrovačem to nestojí za složitost.

**Tisk – co je ověřeno a co ne**
- Domácí tiskárny mají neotisknutelné okraje typicky 3–5 mm, některé levnější až 12,7 mm dole (např. HP DeskJet Plus 4120). Mřížka je vystředěná a nejníže položený okraj karty je ≈ 11,5 mm od spodku papíru; u tiskáren s větším spodním okrajem se může ořezat krajní bod spodního kruhu (jen bílý okraj/řezná čára, symboly jsou ≥ 3 mm od okraje karty).
- Tiskněte na **100 % („Skutečná velikost“)**, nikoli „Přizpůsobit stránce“, jinak se průměr změní.
- Domácí inkjety mají typicky limit gramáže ~200 g/m²; 250–300 g/m² je často nad doporučením. Na silnější karton raději v tiskárně/copy centru.
- Řezná čára je jen tenká šedá kružnice; po ořezu kolem ní zůstane šedý proužek, nebo ji v aplikaci vypněte a ořezávejte podle středu karty.

**Výstupní formáty**
- **PDF:** vektorové kruhy, obrázky ve ≈ 210+ DPI (ořezané na 700 px/symbol). Při kontrole je průměr každého kruhu v PDF měřen v testech (± 0,05 mm).
- **DOCX:** pevná tabulka (zarovnání na střed, nulové vnitřní okraje buněk), každá karta je PNG 300 DPI přesné velikosti. Rozměry (obrázek, řádky, papír) ověřujeme čtením XML. **Vykreslení ve Wordu nebylo možné ověřit** (na vývojovém stroji není Word/LibreOffice); u Wordu proto zkontrolujte náhled tisku, nebo tiskněte z PDF.

Materiál: gramáž 250–300 g/m², matný nebo lehce lesklý, po vyříznutí kulatým děrovačem nebo ručně.

---

## 6. Ověřovací kritéria (testy)

Pro libovolný vygenerovaný balíček řádu n musí platit:
1. Počet karet = n² + n + 1 (nebo požadovaný zkrácený počet).
2. Každá karta má právě n + 1 různých symbolů.
3. Pro každé dvě různé karty je `|A ∩ B| = 1`.
4. V plném balíčku je každý symbol právě na n + 1 kartách.
5. Nejsou dvě stejné karty.
6. Layout: žádné dva symboly se nepřekrývají, všechny leží uvnitř kruhu.

---

## 7. Zdroje a otevřené otázky

- [Wikipedia – Dobble](https://en.wikipedia.org/wiki/Dobble): 55 karet, 8 symbolů, 57 symbolů teoreticky, důvod 55 vs. 57.
- Maloobchodní výpisy (Target Q&A, eBay): průměr karty cca 83 mm / 3¼″, plechovka cca 97 mm.
- Matematika: Fanova rovina, Singer/Bruck–Ryser–Chowla, projektivní roviny nad GF(q).

**Otevřené / k ověření změřením skutečné karty:**
- Přesný průměr karty u české edice (83 vs. 85 vs. 90 mm) – nejlépe změřit.
- Přesný počet různých symbolů (50 vs. 57) podle edice.
- Zda mají tisková zařízení uživatele limit tisku bez okrajů (u A4 obvykle 3–5 mm).
