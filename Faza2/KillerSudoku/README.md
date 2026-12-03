# Detyra 3 – Killer Sudoku
**Constraint Programming (CSP)**

Loja: [sudoku.com/killer](https://sudoku.com/killer)

## 1. Problemi

Rrjetë `9 × 9`, si te sudoku klasik. Qelizat janë të ndara në **kafaze** (cages), kufij me vija të ndërprera, dhe për çdo kafaz jepet një **shumë**. Rregullat:
1. Çdo **rresht**, **kolonë** dhe **bllok 3×3** përmban shifrat 1–9 saktësisht një herë.
2. Shifrat brenda një **kafazi nuk përsëriten**.
3. Mbledhja e shifrave në kafaz është e barabartë me **shumën e kafazit**.

Ndryshe nga sudoku klasik, zakonisht **nuk jepet asnjë shifër**, vetëm kafazet dhe shumat.

## 2. Modeli CSP

Një CSP përkufizohet me treshen **(X, D, C)**:

| Elementi | Përkufizimi |
|---|---|
| **Variablat X** | `X[r][c]`, për `r, c ∈ {1…9}`, pra **81 variabla** |
| **Domeni D** | `D(X[r][c]) = {1, 2, …, 9}` |
| **Kufizimet C** | shih më poshtë |

**Kufizimet:**

| Kufizimi | Numri | Përkufizimi |
|---|---|---|
| C1 – rreshtat | 9 | `AllDifferent(X[r][1], …, X[r][9])` |
| C2 – kolonat | 9 | `AllDifferent(X[1][c], …, X[9][c])` |
| C3 – blloqet | 9 | `AllDifferent(9 qelizat e bllokut 3×3)` |
| C4 – kafazet (dallim) | 1 për kafaz | `AllDifferent(qelizat e kafazit K)` |
| C5 – kafazet (shuma) | 1 për kafaz | `∑_{(r,c)∈K} X[r][c] = S_K` |

**Kontroll paraprak (validim):** shuma e të gjitha kafazeve duhet të jetë `405 = 9 × 45`. Gjithashtu çdo kafaz duhet të ketë shumë të arritshme me shifra të ndryshme (p.sh. kafaz me 2 qeliza nuk mund të ketë shumën 18).

**Reprezentimi në kod:** domeni i secilës qelizë ruhet si **bitmask** (`biti v = 1` ⇔ vlera `v` është ende e mundshme). Kështu heqja e një vlere, prerja e domeneve dhe numërimi i vlerave bëhen me operacione bitësh, në `O(1)`.

## 3. Landscape (hapësira e kërkimit)

| Masa | Vlera |
|---|---|
| Të gjitha mbushjet e mundshme | `9⁸¹ ≈ 2.0 × 10⁷⁷` |
| Sudoku valide (pa kafaze) | `≈ 6.67 × 10²¹` |
| Pas propagimit fillestar (`∏ |D|`): 1_lehte | `10^0`, zgjidhet pa kërkim |
| Pas propagimit fillestar: 2_mesme | `≈ 10^44`, 14 qeliza të fiksuara |
| Pas propagimit fillestar: 3_veshtire | `≈ 10^59`, 7 qeliza të fiksuara |

Propagimi i kufizimeve e zvogëlon hapësirën me dhjetëra rende madhësie para se të fillojë kërkimi.

## 4. Zgjidhësi – tri nivele të teknikave CSP

Implementuam vetë tri nivele, që të shihet sa vlen secila teknikë:

### (a) `bt` – Backtracking i thjeshtë
- Qelizat mbushen me radhë (renditje statike).
- Për çdo vlerë kontrollohet vetëm a bie ndesh me qelizat e caktuara më parë (rresht, kolonë, bllok, kafaz) dhe a mund të arrihet ende shuma e kafazit.

### (b) `fc` – Forward Checking + MRV
- **MRV (Minimum Remaining Values):** zgjidhet qeliza me më pak vlera të mbetura në domen ("fail-first").
- **Forward Checking:** pas çdo caktimi, vlera hiqet nga domenet e të gjithë fqinjëve. Nëse ndonjë domen zbrazet, kthehet menjëherë mbrapa.
- Për shumën e kafazit kontrollohen vetëm kufijtë: `shuma_e_caktuar + min(qelizat e lira) ≤ S ≤ shuma_e_caktuar + max(qelizat e lira)`.

### (c) `mac` – MRV + propagim i plotë (Maintaining Arc Consistency)
Pas çdo caktimi, tre rregulla zbatohen **derisa asgjë të mos ndryshojë më** (pikë fikse):
1. **AllDifferent (arc consistency):** nëse qeliza ka vetëm një vlerë, ajo hiqet nga të gjithë fqinjët e saj (rresht, kolonë, bllok, kafaz).
2. **Hidden single:** nëse në një njësi një vlerë mund të shkojë vetëm në një qelizë, ajo qelizë merr atë vlerë.
3. **Kombinimet e lejuara të kafazit:** për çdo kafaz me `k` qeliza dhe shumë `S` janë parallogaritur të gjitha bashkësitë e `k` shifrave të ndryshme me shumë `S`. Mbahen vetëm bashkësitë që përmbajnë shifrat e fiksuara dhe që mund të plotësohen nga domenet e qelizave të lira. Pastaj domeni i çdo qelize të lirë pritet në bashkimin e tyre.
   Shembull: kafaz me 2 qeliza dhe shumë 3 ka vetëm `{1, 2}`, kështu që të dyja qelizat marrin domenin `{1, 2}`. Kafaz me 3 qeliza dhe shumë 23 ka vetëm `{6, 8, 9}`.

Ky është **propagimi i kufizimit global të shumës**, që e bën Killer Sudoku-n të zgjidhshëm shpejt.

## 5. Enigmat

Në folderin `enigmat/` janë 5 enigma, të gjitha me **zgjidhje unike** të verifikuar (zgjidhësi kërkon deri në 2 zgjidhje dhe gjen vetëm një):

| Enigma | Burimi | Kafaze | Madhësia maks. | Shifra të dhëna |
|---|---|---|---|---|
| `0_sudokucom_easy.json` | **sudoku.com/killer (Easy)**, nga screenshot | 33 | 4 | 31 |
| `0b_sudokucom_pa_dhena.json` | e njëjta, **pa shifrat e dhëna** | 33 | 4 | 0 |
| `1_lehte.json` | e gjeneruar | 36 | 3 | 0 |
| `2_mesme.json` | e gjeneruar | 36 | 4 | 0 |
| `3_veshtire.json` | e gjeneruar | 27 | 6 | 0 |

**Enigma nga sudoku.com:** kafazet, shumat dhe shifrat e dhëna u kopjuan nga screenshot-i i lojës. Kontrollet: shuma e kafazeve është 405, enigma ka zgjidhje unike dhe OR-Tools jep të njëjtën zgjidhje. Versioni `0b` është i njëjti rrjet pa shifrat e dhëna, për të parë sa punë bëjnë vetëm kufizimet e shumës.

**Enigmat e gjeneruara** krijohen me programin: (1) një sudoku i plotë i rastësishëm, (2) kafaze të rastësishme me qeliza fqinje dhe shifra të ndryshme, (3) **kontroll i unikitetit**. Me `--gjenero` krijohen enigma të reja.

### Si të futet një enigmë nga sudoku.com

Formati JSON është ndërtuar që të kopjohet lehtë nga ekrani. Çdo kafazi i jepet një shkronjë dhe vizatohet harta 9 × 9:

```json
{
  "harta": [
    "vuuAmddpf",
    "vqqqmrrpf",
    "vcqjmmrpf",
    "vcjjmziif",
    "vcxxxhkio",
    "aexbbkkoo",
    "aaxxbwooo",
    "ggtybwnnn",
    "ggtttwlns"
  ],
  "shumat": {"a": 18, "b": 20, "c": 14, "d": 8, "e": 4, "f": 17, "g": 14, "h": 7, "i": 9, "j": 17, "k": 17, "l": 9, "m": 27, "n": 19, "o": 31, "p": 24, "q": 19, "r": 11, "s": 5, "t": 13, "u": 9, "v": 30, "w": 19, "x": 29, "y": 9, "z": 1, "A": 5}
}
```
E njëjta shkronjë = i njëjti kafaz. Te `shumat` shkruhet shuma për secilën shkronjë. Shkronjat e vogla dhe të mëdha janë të ndryshme (p.sh. `a` ≠ `A`).

Nëse loja jep edhe shifra (si niveli Easy në sudoku.com), shtohet fusha opsionale `dhenat`, ku `.` shënon qelizë bosh:
```json
  "dhenat": ["2.6....8.", ".4.872.1.", "...6...5.", ".5...92..", ".....1..7",
             "4...3.6.1", "5..9.687.", ".67.5....", "...34..65"]
```
Shembulli i plotë është te `enigmat/0_sudokucom_easy.json`.

## 6. Rezultatet

| Enigma | Metoda | Statusi | Nyje (caktime) | Backtracks | Koha (s) |
|---|---|---|---|---|---|
| 0_sudokucom_easy | bt | zgjidhje | 82 | 32 | 0.000 |
| 0_sudokucom_easy | fc | zgjidhje | 52 | 2 | 0.000 |
| 0_sudokucom_easy | **mac** | zgjidhje | **0** | **0** | **0.000** |
| 0b_sudokucom_pa_dhena | bt | zgjidhje | 1 231 875 | 1 231 794 | 3.3 |
| 0b_sudokucom_pa_dhena | fc | zgjidhje | 814 038 | 813 957 | 4.6 |
| 0b_sudokucom_pa_dhena | **mac** | zgjidhje | **5** | **1** | **0.003** |
| 1_lehte | bt | zgjidhje | 14 997 | 14 916 | 0.05 |
| 1_lehte | fc | zgjidhje | 23 380 | 23 299 | 0.12 |
| 1_lehte | **mac** | zgjidhje | **0** | **0** | **0.001** |
| 2_mesme | bt | zgjidhje | 951 199 | 951 118 | 3.6 |
| 2_mesme | fc | zgjidhje | 859 486 | 859 405 | 5.2 |
| 2_mesme | **mac** | zgjidhje | **6** | **2** | **0.003** |
| 3_veshtire | bt | zgjidhje | 5 458 664 | 5 458 583 | 17.2 |
| 3_veshtire | fc | zgjidhje | 1 828 626 | 1 828 545 | 10.0 |
| 3_veshtire | **mac** | zgjidhje | **251** | **242** | **0.081** |

Të gjitha zgjidhjet verifikohen automatikisht (rreshtat, kolonat, blloqet, kafazet). Me `--ortools` zgjidhja krahasohet me **Google OR-Tools CP-SAT** (solver industrial CP), që jep **të njëjtën zgjidhje** te të gjitha enigmat.

Zgjidhja e enigmës nga **sudoku.com** (`0_sudokucom_easy`):
```
+-------+-------+-------+
| 2 7 6 | 5 1 3 | 4 8 9 |
| 9 4 5 | 8 7 2 | 3 1 6 |
| 1 3 8 | 6 9 4 | 7 5 2 |
+-------+-------+-------+
| 7 5 1 | 4 6 9 | 2 3 8 |
| 6 9 3 | 2 8 1 | 5 4 7 |
| 4 8 2 | 7 3 5 | 6 9 1 |
+-------+-------+-------+
| 5 1 4 | 9 2 6 | 8 7 3 |
| 3 6 7 | 1 5 8 | 9 2 4 |
| 8 2 9 | 3 4 7 | 1 6 5 |
+-------+-------+-------+
```

Zgjidhja e enigmës `3_veshtire`:
```
+-------+-------+-------+
| 3 8 1 | 5 9 2 | 6 7 4 |
| 9 2 7 | 6 1 4 | 5 8 3 |
| 5 6 4 | 7 8 3 | 2 9 1 |
+-------+-------+-------+
| 7 5 8 | 2 6 1 | 3 4 9 |
| 6 3 9 | 4 5 7 | 1 2 8 |
| 1 4 2 | 8 3 9 | 7 5 6 |
+-------+-------+-------+
| 8 9 6 | 3 2 5 | 4 1 7 |
| 4 1 5 | 9 7 6 | 8 3 2 |
| 2 7 3 | 1 4 8 | 9 6 5 |
+-------+-------+-------+
```

**Çfarë tregojnë rezultatet:**
0. **Enigma nga sudoku.com** (Easy, me 31 shifra të dhëna) zgjidhet nga MAC vetëm me propagim. **Pa shifrat e dhëna**, backtracking-u i thjeshtë i duhen 1.2 milionë caktime, kurse MAC vetëm 5. Pra kafazet vetë mjaftojnë për zgjidhje unike, por vetëm propagimi i shumave e bën këtë informacion të përdorshëm.
1. **MAC është mijëra herë më efikas.** Te `3_veshtire` mjaftojnë 251 caktime, kundrejt 5.4 milionë me backtracking të thjeshtë, pra rreth 20 000 herë më pak. Enigma e lehtë zgjidhet **vetëm me propagim**, pa asnjë hamendësim.
2. **Forward Checking ndihmon pak te Killer Sudoku.** Ai e përdor mirë kufizimin AllDifferent, por kufizimin e shumës e kontrollon vetëm me kufij (min/max). Pikërisht shumat e kafazeve janë thelbi i Killer Sudoku-s. Te enigma e lehtë FC del madje më i ngadaltë se BT, sepse MRV dhe kopjimi i domeneve kushtojnë kohë, kurse krasitja (pruning) është e dobët.
3. **Mësimi kryesor:** fuqia e CSP vjen nga **propagimi i kufizimeve specifike të problemit** (këtu: kombinimet e lejuara të shumës), jo vetëm nga kërkimi.

## 7. Si ekzekutohet

```bash
python killer_sudoku_csp.py                            # të gjitha enigmat, të tri metodat → rezultatet.md
python killer_sudoku_csp.py -f enigmat/3_veshtire.json # një enigmë
python killer_sudoku_csp.py -m mac                     # vetëm metoda më e mirë
python killer_sudoku_csp.py --gjenero --seed 7 --madhesia 5   # enigmë e re me zgjidhje unike
pip install ortools                                    # opsionale
python killer_sudoku_csp.py --ortools                  # verifikim me OR-Tools CP-SAT
```

Zgjidhësi kryesor nuk kërkon asnjë librari të jashtme (vetëm Python 3). OR-Tools përdoret vetëm për verifikim opsional.

## 8. Përfundime

- Killer Sudoku modelohet natyrshëm si CSP: **81 variabla**, domen `{1…9}`, kufizime **AllDifferent** dhe **shumë**.
- Tri nivelet tregojnë qartë dallimin: BT → FC → MAC. Propagimi i shumave të kafazeve me **kombinime të parallogaritura** e zvogëlon kërkimin nga miliona nyje në dhjetëra ose qindra.
- Rezultati përputhet plotësisht me një solver profesional CP (OR-Tools).
