# Detyra 4 – Torso Decompositions
**Metaheuristics: Local Search**

Problemi: [ESA SpOC 3 – Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About). Grafët `easy`, `medium` dhe `hard` janë marrë nga repo-ja zyrtare [esa/SpOC3](https://github.com/esa/SpOC3).

## 1. Problemi me pak fjalë

- **Zgjidhja** është një permutacion i kulmeve `π` plus një prag `t`. Kulmet e fundit `n − t` përbëjnë **torson**.
- Permutacioni kalohet nga e majta në të djathtë. Për çdo kulm, fqinjët e tij që vijnë më vonë lidhen me njëri-tjetrin (*fill-in*).
- **Size** = `n − t`, që duam ta **maksimizojmë**.
- **Width** = shkalla dalëse maksimale në torso, që duam ta **minimizojmë**. Nëse ndonjë kulm i permutacionit (edhe jashtë torsos) ka shkallë > 500, ESA e numëron width-in si 501.
- Dorëzohen **deri në 20 zgjidhje**. Cilësia e tyre matet me **hypervolume**: sipërfaqja që "mbulon" fronti Pareto deri te pika referuese.
- **Score-i zyrtar i ESA-s** (sipas kodit të vlerësimit në platformën [Optimise](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/p/small-graph)): `fitness = [width, t]`, pika referuese `(n, n)`, **score = −hypervolume**. Pra score më negativ = zgjidhje më e mirë. Kodi ynë e llogarit score-in saktësisht kështu.

## 2. Tri vëzhgime që e përcaktuan zgjidhjen

1. **Procesi i ESA-s është "eliminimi i kulmeve"** nga teoria e grafeve (i njëjti proces që përdoret te *treewidth*). Për këtë ekzistojnë heuristika klasike shumë të forta: **min-degree** dhe **min-fill**.
2. **Një permutacion jep width-in për çdo `t` njëkohësisht:** `width(t) = max(out_deg[t:])`. Pra çdo vlerësim jep një front të tërë, jo vetëm një pikë.
3. **Renditja e kulmeve jashtë torsos nuk ka rëndësi.** Dy kulme të torsos lidhen nëse ka rrugë mes tyre nëpër kulmet jashtë torsos, pavarësisht renditjes. Rëndësi ka vetëm **cilat kulme** nxirren jashtë dhe si renditet vetë torso.

### Struktura e grafëve (analizë me k-core dhe klika)

| Grafi | Kulme | Brinjë | Shkalla maks. | Struktura |
|---|---|---|---|---|
| easy | 1 357 | 2 280 | 7 | rrjet i rrallë, pa trekëndësha (clustering 0) |
| medium | 1 399 | 13 799 | 92 | shumë klika të vogla të ngjitura (clustering 0.54) |
| hard | 2 426 | 253 895 | 538 | **klika të plota K500, K400, K300** + një pjesë e rrallë me 1 226 kulme |

Te `hard`, klika K500 detyron width ≥ 499 për çdo torso që e përmban të tërën. Greedy gjen pikërisht **499, që është optimumi** për torson e plotë.

## 3. Algoritmi: pesë faza

Çdo fazë shton zgjidhje në një **arkivë** që ruan, për çdo `t`, width-in më të mirë të gjetur ndonjëherë. Në fund zgjidhen 20 pikat që japin hypervolume më të madh.

| Faza | Lloji | Çfarë bën |
|---|---|---|
| 0. **Hill Climbing** | local search (baseline) | nis nga permutacion i rastësishëm, bën swap të dy kulmeve dhe e pranon nëse nuk përkeqësohet; për 5 madhësi torsoje |
| 1. **Greedy** | heuristikë konstruktive | min-degree / min-fill mbi gjithë grafin, që jep direkt një renditje të mirë |
| 2. **Peeling i pengesës** | heuristikë konstruktive | ndërton gjithë frontin duke nxjerrë jashtë torsos kulmet që shkaktojnë width-in maksimal |
| 3. **Min-fill në torso** | heuristikë | rirendit me min-fill torson e çdo pike të peeling-ut |
| 4. **Simulated Annealing** | local search metaheuristik | përmirëson secilën nga 20 pikat e zgjedhura |
| 5. **Bashkimi** | arkivë | bashkon me zgjidhjet më të mira të ekzekutimeve të mëparshme (`results/submission_*.json`), që rezultati të mos përkeqësohet kurrë |

### Faza 2 – Peeling (ideja kryesore)

Në çdo hap:
1. Torso aktuale renditet me min-degree dhe gjendet **pengesa**: kulmi ku shkalla arrin maksimumin `W` bashkë me fqinjët e tij, që formojnë një klikë me `W + 1` kulme.
2. Regjistrohet pika `(madhësia, W)`.
3. Nga pengesa nxirren jashtë torsos:
   - të gjithë kulmet **simplicial**, d.m.th. kulmet fqinjët e të cilëve janë tashmë klikë. Heqja e tyre **nuk shton asnjë brinje** në torso;
   - nëse nuk ka të tillë, kulmi me **fill më të vogël**.

**Shembull te `hard`:** nga 500 kulmet e klikës K500, vetëm 125 kanë fqinjë jashtë saj. 375 të tjerat janë simplicial. Pas heqjes së tyre, torso me **2 051 kulme ka width 399**, sepse pengesa e re është K400. Greedy i thjeshtë, për width 399, jepte torso me vetëm **400** kulme.

### Faza 4 – Simulated Annealing

- **Fqinji:** swap i dy pozitave. Në 70% të rasteve njëra pozitë është një kulm me shkallë maksimale, d.m.th. aty ku "dhemb".
- **Pranimi:** fqinji më i keq pranohet me probabilitet `exp(−Δ/T)`, ku `T` ulet gjeometrikisht nga 2.0 në 0.05.
- **Kostoja:** `width + (pjesë < 1)`. Pjesa e vogël numëron sa kulme e kanë shkallën maksimale dhe shumën e katrorëve të shkallëve. Kështu algoritmi ka "drejtim" edhe kur width-i nuk ndryshon.

### Vlerësuesi i shpejtë (`vleresues.py`)

Çdo pozitë ruan fqinjët si **bitset** (numër i plotë Python), kështu që fill-in bëhet me operacione bitësh në C. Rezultati është identik me versionin me `set` (`torso.shkallet_dalese`), i verifikuar në grafë të rastësishëm:

| Grafi | me `set` | me bitset | Shpejtimi |
|---|---|---|---|
| easy | 3 ms | 0.7 ms | 4× |
| medium | 30 ms | 0.9 ms | 33× |
| hard | 190 ms | 1.0 ms | **190×** |

## 4. Rezultatet

Score-i i ESA-s (−hypervolume, pika referuese (n, n)) i 20 zgjidhjeve pas çdo faze (`results/rezultatet.csv`). Sa më negativ, aq më mirë:

| Faza | easy | medium | hard |
|---|---|---|---|
| 0. Hill Climbing (nga e rastësishmja) | −1 795 067 | −1 256 302 | −4 670 050 |
| 1. Greedy (min-degree / min-fill) | −1 816 420 | −1 608 572 | −4 793 112 |
| 2. Peeling i pengesës | −1 824 344 | −1 630 581 | −5 461 962 |
| 3. Min-fill në torso | −1 824 344 | −1 634 649 | – |
| 4. Simulated Annealing | −1 824 360 | −1 634 649 | −5 473 296 |
| **5. Finale** (bashkimi, me 22 seed të min-fill) | **−1 824 360** | **−1 640 309** | **−5 473 582** |

**Verifikimi:** këto score janë konfirmuar me **kodin zyrtar të vlerësimit të ESA-s** (folderi [`vleresimi_esa/`](vleresimi_esa/), ekzekutohet edhe në Kaggle), i cili jep saktësisht të njëjtat numra.

**Krahasimi me leaderboard-in zyrtar të ESA-s** (gjendja më 3 dhjetor 2026):

| Grafi | Score-i ynë | Vendi i përafërt | Më i miri në leaderboard |
|---|---|---|---|
| easy (`small-graph`) | −1 824 360 | i 7-ti nga 14 | −1 829 919 |
| medium (`medium-graph`) | −1 640 309 | i 8-ti nga 10 | −1 745 122 |
| hard (`large-graph`) | −5 473 582 | **i 4-ti nga 11** | −5 493 062 |

Width-i i torsos së plotë (`t = 0`):

| Grafi | Hill Climbing | Greedy | Finale |
|---|---|---|---|
| easy | 39 | 19 | **19** |
| medium | 501 (> 500) | 275 | **261** |
| hard | 501 (> 500) | 499 | **499** (optimale, për shkak të K500) |

Shembuj nga 20 zgjidhjet finale (`results/zgjidhjet_*.csv`):

| easy (madhësia, width) | medium | hard |
|---|---|---|
| (1357, **19**) | (1399, **261**) | (2426, **499**) |
| (959, 17) | (608, 259) | (2326, 399) |
| (644, 14) | (318, 242) | (2024, 307) |
| (426, 11) | (229, 153) | (1565, 168) |
| (293, 8) | (142, 85) | (1091, 102) |
| (261, **1**) | (24, 9) | (569, 61) |

**Grafikët** (`results/`):
- `pareto_<grafi>.png`: frontet e Hill Climbing, Greedy dhe zgjidhjes finale;
- `fazat_<grafi>.png`: si përmirësohet score-i me çdo fazë;
- `konvergjenca_<grafi>.png`: width-i më i mirë sipas iterimeve për HC dhe SA.

**Skedarët për dorëzim në ESA:** `results/submission_easy.json`, `submission_medium.json`, `submission_hard.json` (`small-graph`, `medium-graph`, `large-graph`), secili me 20 vektorë `[p₁ … pₙ, t]`.

## 5. Interpretimi

1. **Hill Climbing nga e rastësishmja është i dobët.** Te `medium` dhe `hard`, width-i i çdo permutacioni të rastësishëm është > 500, kështu që objektivi është i sheshtë (501) dhe algoritmi nuk ka ku të ngjitet. Grafiku i konvergjencës është praktikisht vijë horizontale.
2. **Zgjidhja fillestare është vendimtare.** Greedy (min-degree / min-fill) jep për sekonda atë që local search nga e rastësishmja nuk e arrin kurrë: `easy` 19 kundrejt 39.
3. **Struktura e problemit vlen më shumë se iterimet.** Peeling e shfrytëzon faktin që kulmet simplicial mund të nxirren pa kosto. Te `hard` kjo e çon score-in nga −4.79 milion në −5.46 milion për rreth 1 minutë.
4. **Simulated Annealing jep përmirësime të vogla, por reale.** Te `hard` e përmirëson score-in me 11 334. Te `easy` dhe `medium` zgjidhjet greedy janë tashmë afër optimumit lokal të fqinjësisë me swap: width-i 19 dhe 261 nuk u ul më as me dhjetëra mijë iterime (30 000–60 000).
5. **Mësimi kryesor:** local search funksionon mirë kur fillon nga një zgjidhje e mirë dhe kur vlerësimi është i shpejtë. Kombinimi *heuristikë konstruktive + metaheuristikë* është shumë më i fortë se secila veç e veç.

## 6. Si ekzekutohet

```bash
pip install matplotlib
python main.py                         # easy, ~30 sekonda
python main.py --instanca medium       # ~4 minuta
python main.py --instanca hard         # ~2.5 minuta
python main.py --instanca te_gjitha    # të tre grafët, ~7 minuta
python main.py --instanca medium --shpejt               # pa fazën 3, më shpejt
python main.py --instanca medium --seeds_minfill 22     # kërkim më i gjerë (~15 min)
python main.py --sa_iterime 5000 --hc_iterime 5000      # më shumë iterime
```

Nuk ke nevojë ta ekzekutosh që t'i kesh rezultatet, sepse ato janë tashmë te `results/`. Nëse e ekzekuton, faza 5 i ruan zgjidhjet më të mira të mëparshme, kështu që rezultati nuk përkeqësohet.

## 7. Struktura e kodit

```
TorsoDecompositions/
├── data/                    easy.gr, medium.gr, hard.gr (nga ESA)
├── torso.py                 leximi i grafit, width (versioni me set), fronti Pareto, hypervolume, zgjedhja e 20 pikave
├── vleresues.py             vlerësuesi i shpejtë me bitset + swap
├── hill_climbing.py         Hill Climbing + Arkiva (width më i mirë për çdo t)
├── greedy.py                min-degree dhe min-fill (me bashkësi S jashtë torsos)
├── peeling.py               peeling i pengesës (ndërtimi i frontit)
├── simulated_annealing.py   Simulated Annealing
├── main.py                  pipeline-i me 5 faza, grafikët, CSV, submission
├── vleresimi_esa/           skripti që shkarkon kodin zyrtar të ESA-s dhe vlerëson zgjidhjet tona
└── results/                 rezultatet finale
```

## 8. Kufizimet

- Score-et janë verifikuar me kodin zyrtar të ESA-s (`vleresimi_esa/`). Vendet në leaderboard janë të përafërta, sepse zgjidhjet nuk u ngarkuan në platformë.
- Për `easy` dhe `medium` nuk dimë optimumin. 19 dhe 261 janë kufij të sipërm (*upper bounds*) të gjetur nga ne. Për `hard`, 499 për torson e plotë është optimal.
- Rezultati 261 i `medium` u gjet me 22 seed të min-fill (`--seeds_minfill 22`). Me parametrat standardë `main.py` arrin 266, kurse faza 5 e ruan 261.
