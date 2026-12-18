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
| Kolikrát je symbol v balíčku | **8×** (u dvou symbolů, které „ztratily" odebrané karty, méně – viz níže) |
| Společné symboly 2 libovolných karet | **právě 1** [jisté] |
| Tvar karty | kulatý |
| Průměr karty | **≈ 83 mm (3¼″)** [ověřit – v aplikaci nastavitelné] |
| Krabička/plechovka | cca 97 × 97 × 45 mm (pro orientaci) [ověřit] |

### Proč 55 a ne 57
Matematicky dokonalý balíček má **57 karet** (viz kap. 2). Výrobce vydává **55**, protože se prý lépe tiskne na strojích pro standardní hrací karty (Wikipedia). Odebrání libovolných karet vlastnost „každé dvě mají právě 1 společný" **nenaruší** – jen některé symboly budou v balíčku méně než 8×.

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
**Jak to řeší aplikace:** uživatel nahraje libovolný počet obrázků a v tabulce si zvolí velikost balíčku (7, 13, 21, 31, 57, 73, 91, 133, 183 různých obrázků). Volitelně může počet karet zkrátit (např. na 55 jako originál), vlastnost „právě 1 společný symbol“ se tím neporuší. Z nahraných obrázků se použije prvních n²+n+1 podle pořadí nahrání, ostatní zůstanou nevyužité. Počet **různých obrázků** je tedy vždy dán zvoleným řádem.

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

(Řád 6 neexistuje, proto pro 31–56 obrázků zůstává n = 5.)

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
| Karta | kruh, Ø 83 mm (nastavitelné) |
| Rozložení | mřížka 2 × 3 = **6 karet na stranu** (Ø 83 mm: 2 × 83 = 166 mm do 210; 3 × 83 = 249 mm do 297) |
| Spadávka (bleed) | 3 mm (volitelné) |
| Ořezové značky | ano (volitelné) |
| Rozlišení obrázků | 300 DPI (min. 600 px na symbol velkého rozměru) |
| Formát výstupu | PDF (vektorový kruh + vložené PNG s průhledností) |
| Rub | volitelně jednotný vzor (duplexní tisk) |

Pozn.: Počet stran = ⌈karet / 6⌉; 55 karet = 10 stran, 57 karet = 10 stran.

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
- Přesný průměr karty u české edice (83 mm vs. 90 mm).
- Přesný počet různých symbolů (50 vs. 57) podle edice.
- Zda mají tisková zařízení uživatele limit tisku bez okrajů (u A4 obvykle 3–5 mm).
