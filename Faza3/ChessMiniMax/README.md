# Detyra 3 – Teoria e Lojërave: MiniMax dhe Alpha-Beta Pruning (Shah)

**Lënda:** Inteligjenca Artificiale – Faza 3
**Data e dorëzimit:** 24/12/2026

## 1. Titulli dhe Qëllimi i Detyrës

Qëllimi i kësaj detyre është implementimi i algoritmit **MiniMax**, së bashku me optimizimin **Alpha-Beta Pruning**, për analizimin e një pozicioni fundor (*endgame*) të shahut. Implementimi:

- analizon pozicionin e dhënë të shahut,
- përcakton lëvizjen optimale për secilin lojtar,
- krahason performancën (nyjet e eksploruara dhe kohën e ekzekutimit) të dy algoritmeve në thellësi të ndryshme kërkimi (depth 1–4).

## 2. Përshkrimi i Problemit

Shahu modelohet si një **lojë me shumë zero (zero-sum game)** me informacion të plotë ndërmjet dy lojtarëve,I Bardhi (*maximizing player*) dhe I Zivi (*minimizing player*). Në çdo moment lojtari në radhë zgjedh lëvizjen që i jep vlerën më të mirë të mundshme, duke supozuar se kundërshtari do të luajë po ashtu në mënyrë optimale kundër tij. Kjo është pikërisht ideja e algoritmit **MiniMax**.

Meqë numri i lëvizjeve të mundshme rritet eksponencialisht me thellësinë e kërkimit, përdoret optimizimi **Alpha-Beta Pruning**, i cili "pret" (eliminon) degët e pemës së kërkimit që nuk mund të ndikojnë në vendimin final, duke ruajtur saktësisht të njëjtin rezultat si MiniMax, por me shumë më pak nyje të eksploruara.

## 3. Pozicioni Fillestar dhe FEN Notation

Pozicioni (endgame me mbretëresha) i dhënë në FEN (*Forsyth–Edwards Notation*):

```
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1
```

Figurat në tabelë:

| Lojtari | Figurat |
|---|---|
| **I Bardhi** | Mbret (Kg2), Mbretëreshë (Qf3), Pe (Pd4, Pf2) |
| **I Zivi** | Mbret (Kg7), Mbretëreshë (Qd5), Pe (pf7, pg6) |

```
8 . . . . . . . .
7 . . . . . p k .
6 . . . . . . p .
5 . . . q . . . .
4 . . . P . . . .
3 . . . . . Q . .
2 . . . . . P K .
1 . . . . . . . .
  a b c d e f g h
```

Pozicioni mund të shfaqet me:

```bash
python chess_minimax.py --board
```

## 4. Shpjegimi i të Dy Skenarëve

E njëjta renditje figurash analizohet nën dy skenarë, duke ndryshuar vetëm fushën "radha për të lëvizur" (*side to move*) në FEN:

| Skenari | FEN | Kush e nis kërkimin |
|---|---|---|
| **White to Move** | `... w - - 0 1` | I Bardhi (maximizing) nis kërkimin, I Zivi minimizing |
| **Black to Move** | `... b - - 0 1` | I Zivi (minimizing) nis kërkimin, Bardhi maximizing |

Në implementim, `board.turn == chess.WHITE` përcakton nëse niset kërkimi si "maximizing" (Bardhi) apo "minimizing" (Zivi), dhe kjo alternohet në çdo nivel (*ply*) të pemës së kërkimit, siç kërkohet nga MiniMax.

## 5. Struktura e Implementimit

```
ChessMiniMax/
├── chess_minimax.py        # implementimi i plotë (evaluation, minimax, alpha-beta, benchmark)
├── requirements.txt        # varësitë (python-chess, matplotlib)
├── README.md               # ky dokument
└── results/
    ├── benchmark_results.csv    # rezultatet reale të benchmark-ut
    └── performance_chart.png    # grafiku krahasues MiniMax vs Alpha-Beta
```

Gjenerimi dhe vlefshmëria e lëvizjeve legale (përfshirë shah, mat, pat, *en passant*) realizohet nëpërmjet librarisë **`python-chess`**, që garanton korrektësinë e rregullave të shahut; mbi të ndërtohen algoritmet e kërkimit dhe funksioni i vlerësimit, që janë pjesa kryesore e kësaj detyre.

## 6. Algoritmi MiniMax

Funksioni `minimax(board, depth, maximizing, stats)`:

- Nëse `depth == 0` ose loja ka mbaruar (mat/pat), kthehet vlera e `evaluate(board)` (gjethe e pemës).
- Përndryshe, gjenerohen të gjitha lëvizjet legale dhe eksplorohen rekursivisht:
  - Nëse lojtari është **maximizing**, zgjidhet lëvizja me vlerën më të lartë.
  - Nëse lojtari është **minimizing**, zgjidhet lëvizja me vlerën më të ulët.
- Çdo thirrje e funksionit numërohet si një **nyje e eksploruar** (`stats["nodes"]`).
- Krahas vlerës, kthehet edhe **Principal Variation (PV)** — vargu i lëvizjeve të linjës optimale.

## 7. Alpha-Beta Pruning

Funksioni `alphabeta(board, depth, alpha, beta, maximizing, stats)` zgjeron MiniMax me dy kufij:

- `alpha` = vlera më e mirë e garantuar deri tani për lojtarin maximizing,
- `beta` = vlera më e mirë e garantuar deri tani për lojtarin minimizing.

Në çdo nyje:
- Në degën **maximizing**: `alpha = max(alpha, best_score)`; nëse `alpha >= beta`, ndodh **beta cutoff** — pjesa tjetër e degëve nuk eksplorohet, sepse kundërshtari (minimizing) nuk do ta lejonte kurrë lojtarin maximizing të arrijë këtë linjë.
- Në degën **minimizing**: `beta = min(beta, best_score)`; nëse `alpha >= beta`, ndodh **alpha cutoff**, në mënyrë simetrike.

E rëndësishme: **Alpha-Beta Pruning nuk ndryshon rezultatin**, vetëm redukton numrin e nyjeve të eksploruara — kjo verifikohet eksperimentalisht në seksionin 11.

**Renditja e lëvizjeve (move ordering):** për të rritur efektivitetin e "krasitjes", lëvizjet renditen paraprakisht me një heuristikë të thjeshtë **MVV-LVA** (*Most Valuable Victim – Least Valuable Attacker*): kapjet me fitore materiale më të madhe analizohen të parat. E njëjta renditje përdoret nga **të dy** algoritmet, në mënyrë që krahasimi i numrit të nyjeve të jetë i drejtë (dallimi vjen vetëm nga krasitja, jo nga renditja e ndryshme e lëvizjeve).

## 8. Funksioni i Vlerësimit (Evaluation Function)

Funksioni `evaluate(board)` kthen një vlerë numerike nga **perspektiva e te Bardhit**: vlerë pozitive favorizon Bardhin, vlerë negative favorizon Zezin. Katër elementet e kërkuara:

### 8.1 Vlera Materiale e Figurave

Vlerat standarde në *centipawns*:

| Figura | Vlera |
|---|---|
| Pe (Pawn) | 100 |
| Kalë (Knight) | 320 |
| Oficer (Bishop) | 330 |
| Kullë (Rook) | 500 |
| Mbretëreshë (Queen) | 900 |
| Mbret (King) | 0 (vlera e tij vjen nga siguria, jo materiali) |

### 8.2 Pozicioni i Figurave (Piece-Square Tables)

Përdoren **Piece-Square Tables (PST)** standarde (modeli i njohur si *"Simplified Evaluation Function"* i Tomasz Michniewski) që i japin bonus/penalitet një figure në varësi të katrorit ku ndodhet (p.sh. pe në qendër vlen më shumë se pe në cep). Meqë pozicioni ynë është **endgame** (vetëm mbretëresha dhe pe), për mbretin përdoret specifikisht tabela e **endgame-it**, e cila nxit centralizimin e mbretit — strategji e njohur në fundlojërat e shahut.

### 8.3 Siguria e Mbretit (King Safety)

Funksioni `_king_safety_score` llogarit për secilin mbret:
- **"Mburoja" e pengjeve (pawn shield):** numri i peneve miqësore në kolonat ngjitur me mbretin (bonus +10 për pe).
- **Kolonë e hapur:** nëse mbreti nuk ka asnjë pe miqësor në kolonën e tij, merr penalitet (−20), sepse kjo e bën mbretin më të ekspozuar.

### 8.4 Avantazhi Pozicional (Mobiliteti)

Funksioni `_mobility_score` llogarit diferencën e **numrit të lëvizjeve legale** të secilit lojtar (Bardhi − Zezi) × 2. Lojtari që ka më shumë opsione lëvizjesh konsiderohet të ketë avantazh pozicional. Për të marrë mobilitetin e lojtarit që nuk është në radhë, përdoret një *null move* (teknikë standarde te motorët e shahut) që nuk ndryshon pozicionin real në tabelë.

**Rastet terminale:** nëse pozicioni është **mat (checkmate)**, kthehet ±100000 (në favor të lojtarit që ka dhënë matin); nëse është **pat (stalemate)** ose material i pamjaftueshëm, kthehet 0 (barazim).

```
evaluate(board) = material_i_pozicionit + PST + king_safety + mobility
```

## 9. Principal Variation (PV)

**Principal Variation** është vargu i lëvizjeve që përfaqëson **linjën e luajtur optimalisht** nga të dy lojtarët, sipas pemës së kërkimit — pra lëvizja më e mirë e lojtarit në radhë, pastaj përgjigja më e mirë e kundërshtarit, e kështu me radhë deri në thellësinë e kërkuar.

Në implementim, çdo thirrje rekursive e `minimax`/`alphabeta` kthen, krahas vlerës së vlerësimit, edhe listën `pv` (lëvizjet pasardhëse optimale), e cila ndërtohet duke bashkuar lëvizjen aktuale me `pv` e kthyer nga thirrja rekursive më e mirë. Më pas, PV konvertohet në notacion **SAN** (p.sh. `Qxd5 Kg8 Qxf7+`) duke i luajtur lëvizjet rradhazi mbi një kopje të tabelës.

## 10. Metodologjia e Testimit

Për secilin nga katër thellësitë e kërkimit (**depth 1, 2, 3, 4**), secilin nga dy algoritmet (**MiniMax**, **Alpha-Beta**) dhe secilin nga dy skenarët (**White to Move**, **Black to Move**), ekzekutohet funksioni `run_search`, i cili:

1. Ngarkon pozicionin nga FEN-i përkatës.
2. Ekzekuton algoritmin e kërkimit me `time.perf_counter()` para dhe pas thirrjes, për matje precize të kohës.
3. Numëron çdo thirrje rekursive si një nyje e eksploruar.
4. Nxjerr **Best Move**, **Evaluation Score**, **Nodes Explored**, **Execution Time** dhe **Principal Variation**.

Rezultatet ruhen automatikisht në `results/benchmark_results.csv`, printohen në formë tabelare dhe vizualizohen në `results/performance_chart.png`.

**Kufizime të matjes:** koha e ekzekutimit varet nga makina ku ekzekutohet testi (CPU, ngarkesa e sistemit) dhe nga implementimi i `python-chess` (gjenerim lëvizjesh në Python, jo në C); numrat absolutë të kohës mund të ndryshojnë pak nga ekzekutimi në ekzekutim, por **numri i nyjeve të eksploruara** është plotësisht **determinist** dhe riprodhueshëm, sepse varet vetëm nga algoritmi dhe renditja e lëvizjeve, jo nga shpejtësia e makinës.

## 11. Rezultatet Reale (White to Move)

| Depth | Algorithm | Nodes Explored | Time (ms) | Best Move | Eval Score | Principal Variation |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 9 | 3.07 | Qxd5 | 940 | Qxd5 |
| 1 | Alpha-Beta | 9 | 2.64 | Qxd5 | 940 | Qxd5 |
| 2 | MiniMax | 214 | 36.92 | Qxd5 | 902 | Qxd5 Kf6 |
| 2 | Alpha-Beta | 25 | 5.50 | Qxd5 | 902 | Qxd5 Kf6 |
| 3 | MiniMax | 4547 | 841.59 | Qxd5 | 1015 | Qxd5 Kg8 Qxf7+ |
| 3 | Alpha-Beta | 146 | 28.57 | Qxd5 | 1015 | Qxd5 Kg8 Qxf7+ |
| 4 | MiniMax | 109986 | 31431.54 | Qxd5 | 966 | Qxd5 f5 Kf3 Kf6 |
| 4 | Alpha-Beta | 600 | 126.14 | Qxd5 | 966 | Qxd5 f5 Kf3 Kf6 |

## 12. Rezultatet Reale (Black to Move)

| Depth | Algorithm | Nodes Explored | Time (ms) | Best Move | Eval Score | Principal Variation |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 29 | 8.21 | Qxf3+ | −910 | Qxf3+ |
| 1 | Alpha-Beta | 29 | 8.21 | Qxf3+ | −910 | Qxf3+ |
| 2 | MiniMax | 508 | 145.09 | Qxd4 | −10 | Qxd4 Qxf7+ |
| 2 | Alpha-Beta | 88 | 20.16 | Qxd4 | −10 | Qxd4 Qxf7+ |
| 3 | MiniMax | 12720 | 3620.01 | Qxd4 | −220 | Qxd4 Kg3 Qxf2+ |
| 3 | Alpha-Beta | 645 | 163.80 | Qxd4 | −220 | Qxd4 Kg3 Qxf2+ |
| 4 | MiniMax | 289748 | 70461.60 | Qxd4 | −102 | Qxd4 Qc6 Qg4+ Kf1 |
| 4 | Alpha-Beta | 2643 | 366.89 | Qxd4 | −102 | Qxd4 Qc6 Qg4+ Kf1 |

*(Shënim: Eval score nga depth 1 në depth 2 mund të ndryshojë mjaft (p.sh. −910 → −10), sepse në depth 1 lojtari sheh vetëm kapjen e menjëhershme pa parë përgjigjen e kundërshtarit; kjo është sjellje normale dhe e pritshme për MiniMax me thellësi të ulët — tregon pse analiza në thellësi më të mëdha jep vlerësim më të besueshëm.)*

## 13. Tabela e Krahasimit MiniMax vs Alpha-Beta Pruning

| Scenario | Depth | Nodes (MiniMax) | Nodes (Alpha-Beta) | Reduktim nyjesh | Përshpejtim i kohës |
|---|---:|---:|---:|---:|---:|
| White | 1 | 9 | 9 | 0% | ~1.2× |
| White | 2 | 214 | 25 | 88.3% | ~6.7× |
| White | 3 | 4547 | 146 | 96.8% | ~29.5× |
| White | 4 | 109986 | 600 | 99.5% | ~249.2× |
| Black | 1 | 29 | 29 | 0% | ~1.0× |
| Black | 2 | 508 | 88 | 82.7% | ~7.2× |
| Black | 3 | 12720 | 645 | 94.9% | ~22.1× |
| Black | 4 | 289748 | 2643 | 99.1% | ~192.0× |

Grafiku krahasues (`results/performance_chart.png`) tregon vizualisht rritjen eksponenciale të nyjeve të eksploruara nga MiniMax krahasuar me rritjen shumë më të moderuar të Alpha-Beta, në shkallë logaritmike.

## 14. Analiza e Performancës dhe Interpretimi i Rezultateve

1. **Konsistenca e rezultateve:** Në çdo kombinim depth/skenar, MiniMax dhe Alpha-Beta Pruning japin **saktësisht të njëjtin Evaluation Score dhe Best Move** (verifikuar automatikisht nga `verify_consistency()` në kod — të gjitha 8 testet kaluan). Kjo vërteton teorikisht dhe eksperimentalisht se Alpha-Beta Pruning **nuk e ndryshon rezultatin optimal** të kërkimit, thjesht e arrin atë me më pak punë.
2. **Reduktimi i nyjeve rritet me thellësinë:** Në depth 1 nuk ka krasitje të dukshme (të dy algoritmet eksplorojnë të njëjtin numër nyjesh), sepse nuk ka ende dy nivele për t'u krahasuar. Nga depth 2 e tutje, përfitimi rritet shpejt: në depth 4 (White), Alpha-Beta eksploron vetëm **600** nga **109986** nyje — reduktim prej **99.5%**.
3. **Ndikimi i thellësisë te koha e ekzekutimit:** Pa krasitje, koha rritet në mënyrë eksponenciale me thellësinë (nga 3ms në depth 1 deri në ~31s në depth 4 për White, dhe ~70s për Black në depth 4). Me Alpha-Beta, koha mbetet e kontrollueshme (126ms dhe përkatësisht 367ms në depth 4), duke bërë të mundur kërkim në thellësi më të mëdha brenda të njëjtit kufi kohor.
4. **Dallimi White vs Black:** Skenari "Black to Move" ka numër më të madh nyjesh se "White to Move" në të njëjtën thellësi (p.sh. depth 4: 289748 vs 109986 për MiniMax). Arsyeja është gozhdimi (*pin*): mbretëresha e bardhë në f3 nuk mund të largohet nga diagonalja d5–g2, sepse mbreti në g2 do të mbetej në shah. Prandaj Bardhi ka vetëm 8 lëvizje legale në pozicionin fillestar, kurse Ziu ka 28.
5. **Roli i move ordering:** Renditja MVV-LVA (kapjet e para) rrit efektivitetin e Alpha-Beta Pruning, sepse gjetja e shpejtë e një lëvizje "të mirë" në fillim të degës lejon krasitje më të hershme të degëve të tjera.

## 15. Përfundimi

Implementimi demonstroi me sukses funksionalitetin e plotë të kërkuar nga detyra:

- **MiniMax** dhe **Alpha-Beta Pruning** u implementuan korrekt, duke respektuar alternimin maximizing/minimizing, thellësinë e kërkimit dhe gjenerimin e lëvizjeve legale (përmes `python-chess`).
- **Evaluation Function** u ndërtua duke përfshirë të katër elementet e kërkuara: material, pozicion (PST), siguri mbreti dhe avantazh pozicional (mobilitet).
- Testet eksperimentale, në depth 1–4 dhe në të dy skenarët (White/Black to Move), **vërtetuan** se Alpha-Beta Pruning:
  - **redukton ndjeshëm** numrin e nyjeve të eksploruara (deri në ~99.5% në depth 4),
  - **ruan saktësisht** rezultatin optimal të MiniMax (eval score dhe best move identik në çdo test),
  - **përmirëson dukshëm efikasitetin** e kërkimit, duke lejuar analizë në thellësi më të mëdha brenda të njëjtit kufi kohor.

**Qëllimi përfundimtar** — identifikimi i lëvizjes optimale për të dy lojtarët dhe analiza krahasuese e efikasitetit MiniMax vs Alpha-Beta Pruning — u arrit plotësisht, me rezultate reale, të riprodhueshme dhe të verifikuara automatikisht.

## 16. Udhëzime për Instalim dhe Ekzekutim

### Varësitë

```bash
pip install -r requirements.txt
```

Përmban: `python-chess` (gjenerim/validim i lëvizjeve legale të shahut), `matplotlib` (grafiku krahasues).

### Ekzekutimi

```bash
# Shfaq vetëm pozicionin fillestar në tabelë
python chess_minimax.py --board

# Benchmark i plotë: depth 1-4, MiniMax + Alpha-Beta, White & Black to Move
# (ruan results/benchmark_results.csv dhe results/performance_chart.png)
python chess_minimax.py

# Një kërkim i vetëm, p.sh. Black to Move, depth 4, me Alpha-Beta
python chess_minimax.py --scenario black --depth 4 --algo alphabeta

# Një kërkim i vetëm me MiniMax (pa krasitje), White to Move, depth 3
python chess_minimax.py --scenario white --depth 3 --algo minimax
```

**Shënim:** `--scenario white --depth 4 --algo minimax` dhe `--scenario black --depth 4 --algo minimax` ekzekutohen ngadalë (~30s dhe ~70s respektivisht), sepse MiniMax pa Alpha-Beta Pruning eksploron të gjithë pemën e kërkimit — kjo kohë ngadalësimi është vetë dëshmia eksperimentale e përfitimit që sjell Alpha-Beta Pruning.
