# Detyra 1 – Social Golfers Problem
**Teknikat e Painformuara të Kërkimit – Depth First Search me Backtracking**

## 1. Modelimi i problemit

Kemi `n = g × p` lojtarë. Çdo javë ata ndahen në `g` grupe me nga `p` lojtarë. Duam të gjejmë një orar për `w` javë ku **asnjë çift lojtarësh nuk luan bashkë në të njëjtin grup më shumë se një herë**.

Rasti i detyrës: `g = 8`, `p = 4`, pra `n = 32` lojtarë.

E modelojmë si **problem me kufizime (CSP)** dhe e zgjidhim si problem kërkimi në hapësirën e gjendjeve:

| Elementi | Përkufizimi |
|---|---|
| **Gjendja** | Orar i pjesshëm: slotet e mbushura deri tani (në rendin java → grupi → pozita) |
| **Gjendja fillestare** | Orar bosh (praktikisht java 1 e fiksuar, shih simetrinë) |
| **Veprimi / operatori** | Vendos një lojtar në slotin e ardhshëm të lirë |
| **Testi i qëllimit** | Të gjitha `w·g·p` slotet janë mbushur dhe të gjitha kufizimet plotësohen |
| **Kostoja** | Çdo veprim ka kosto 1 (nuk ka rëndësi, kërkojmë vetëm zgjidhje valide) |

## 2. Reprezentimi i problemit

**Variablat:** `X[w][k][s]` = lojtari që ndodhet në javën `w`, grupin `k`, pozitën `s`
- `w ∈ {0, …, W−1}`, `k ∈ {0, …, g−1}`, `s ∈ {0, …, p−1}`
- Gjithsej `W · g · p` variabla (për 8-4-5: 160 variabla)

**Domeni:** `D(X[w][k][s]) = {0, 1, …, n−1}` (për n = 32: 32 vlera)

**Kufizimet:**
- **C1 – ndarje (partition):** Në çdo javë, çdo lojtar shfaqet saktësisht një herë: `AllDifferent(X[w][*][*])`.
- **C2 – socializimi:** Për çdo çift `(a, b)`, numri i javëve ku `a` dhe `b` janë në të njëjtin grup është `≤ 1`.

**Struktura e të dhënave në kod:**
- `schedule[week][group]` – lista e lojtarëve
- `met[i]` – bitmask i lojtarëve që i ka takuar lojtari `i` (kontroll C2 në O(p))
- `used[week]` – bitmask i lojtarëve të vendosur në javë (kontroll C1 në O(1))

**Thyerja e simetrisë** (zvogëlon hapësirën pa humbur zgjidhje):
1. Java 1 fiksohet: `{0,1,2,3}, {4,5,6,7}, …` (çdo orar mund të riemërtohet kështu).
2. Brenda grupit, lojtarët janë në rend rritës.
3. Lojtari i parë i çdo grupi = lojtari më i vogël i pavendosur në atë javë, pra grupet renditen sipas elementit të parë.

## 3. Funksioni objektiv (Objective function)

Për një orar `S` me `W` javë:

```
takime(a, b) = numri i javëve ku a dhe b janë në të njëjtin grup

f(S) = Σ_{a<b} max(0, takime(a, b) − 1)
```

- `f(S)` numëron sa herë **përsëritet** një çift.
- Orari është valid **⇔ f(S) = 0**.
- Qëllimi i plotë i problemit: **maksimizo W** ashtu që ekziston `S` me `f(S) = 0`.

Në kod: metoda `objective()`.

## 4. Landscape (madhësia e hapësirës së kërkimit)

Për `g = 8, p = 4, n = 32`:

- Çifte gjithsej: `C(32, 2) = 496`
- Çdo javë "konsumon" `g · C(p, 2) = 8 · 6 = 48` çifte
- Çdo lojtar takon `p − 1 = 3` lojtarë të rinj në javë, dhe ka vetëm `n − 1 = 31` të tjerë
- **Kufiri i sipërm:** `W ≤ ⌊(n−1)/(p−1)⌋ = ⌊31/3⌋ = 10` javë (vlera optimale e njohur në literaturë është pikërisht 10)

Numri i ndarjeve të ndryshme të një jave (grupet dhe lojtarët brenda grupit të parenditur):

```
P = n! / ((p!)^g · g!) = 32! / (24^8 · 8!) = 59 287 247 761 257 140 625 ≈ 5.9 × 10^19
```

Madhësia e hapësirës për `W` javë sipas reprezentimit:

| Reprezentimi | Formula | W = 5 | W = 10 |
|---|---|---|---|
| Çdo slot merr çdo vlerë | `n^(n·W)` | ≈ 10^240.8 | ≈ 10^481.6 |
| Çdo javë një permutacion | `(n!)^W` | ≈ 10^177.1 | ≈ 10^354.2 |
| Ndarje të parenditura | `P^W` | ≈ 10^98.9 | ≈ 10^197.7 |
| + java 1 e fiksuar | `P^(W−1)` | ≈ 10^79.1 | ≈ 10^177.9 |

Landscape-i është jashtëzakonisht i madh, dhe zgjidhjet valide janë shumë të rralla. Kjo tregon pse reprezentimi dhe thyerja e simetrisë kanë kaq rëndësi. Ekzekuto `python social_golfers_dfs.py --landscape -w 10` për t'i parë vlerat.

## 5. DFS me Backtracking

Algoritmi (`_dfs` në kod):
1. Merr slotin e ardhshëm `(java, grupi, pozita)`.
2. Për çdo lojtar kandidat në rend rritës (pa heuristikë, pra kërkim i **painformuar**):
   - kontrollo C1 dhe C2 (`_consistent`);
   - nëse plotësohen, vendose lojtarin dhe thirr rekursivisht DFS për slotin e ardhshëm;
   - nëse rekursioni dështon, **hiq lojtarin (backtrack)** dhe provo kandidatin tjetër.
3. Nëse nuk mbetet asnjë kandidat, kthe `False` (dështim, kthehu një nivel prapa).
4. Nëse janë mbushur të gjitha javët, kthe `True` (u gjet zgjidhja).

Krasitje shtesë: nëse nuk mbeten mjaft lojtarë më të mëdhenj për ta mbushur grupin, ndërpritet cikli.

## 6. Rezultatet (8-4, limit 20–240 s për çdo w)

| w | Rezultati | Nyje të vizituara | Koha |
|---|---|---|---|
| 1–5 | U gjet | ≤ 128 | < 0.01 s |
| 6 | Nuk u gjet brenda 240 s | ~73.5 milion | 240 s |

Orari i gjetur për 5 javë (f(S) = 0, i verifikuar):

```
        Group 1     Group 2     Group 3     Group 4     Group 5     Group 6     Group 7     Group 8
Week 1  0,1,2,3     4,5,6,7     8,9,10,11   12,13,14,15 16,17,18,19 20,21,22,23 24,25,26,27 28,29,30,31
Week 2  0,4,8,12    1,5,9,13    2,6,10,14   3,7,11,15   16,20,24,28 17,21,25,29 18,22,26,30 19,23,27,31
Week 3  0,5,10,15   1,4,11,14   2,7,8,13    3,6,9,12    16,21,26,31 17,20,27,30 18,23,24,29 19,22,25,28
Week 4  0,6,11,13   1,7,10,12   2,4,9,15    3,5,8,14    16,22,27,29 17,23,26,28 18,20,25,31 19,21,24,30
Week 5  0,7,9,14    1,6,8,15    2,5,11,12   3,4,10,13   16,23,25,30 17,22,24,31 18,21,27,28 19,20,26,29
```

**Analiza:** DFS-i i painformuar i gjen menjëherë 5 javë, sepse në rendin rritës ndan lojtarët në dy "gjysma" (0–15 dhe 16–31) që zgjidhen veçmas. Por kjo zgjedhje e hershme e bën javën e 6-të shumë të vështirë: brenda çdo gjysme të gjitha çiftet janë përdorur pothuajse plotësisht, dhe DFS duhet të kthehet shumë thellë për ta ndryshuar këtë. Prandaj harxhon miliona nyje pa gjetur zgjidhje. Kjo tregon kufizimin kryesor të kërkimit të painformuar në landscape të madh: pa heuristikë, gabimet në nivelet e sipërme të pemës kushtojnë eksponencialisht. Optimumi i njohur (10 javë) arrihet vetëm me teknika më të avancuara (heuristika, propagim kufizimesh, kërkim lokal), që do të trajtohen në detyrat e ardhshme.

Verifikim në instanca të vogla ku dihet optimumi:
- `g=2, p=2` (n=4): 3 javë ✔ (= kufiri i sipërm)
- `g=3, p=3` (n=9): 4 javë ✔ (= kufiri i sipërm)
- `g=4, p=4` (n=16): 5 javë ✔ (= kufiri i sipërm)

## 7. Ekzekutimi

```bash
python social_golfers_dfs.py                  # 8-4, kërkon w maksimal (60 s për çdo w)
python social_golfers_dfs.py -w 5             # orar për saktësisht 5 javë
python social_golfers_dfs.py -g 3 -p 3        # instancë e vogël
python social_golfers_dfs.py -w 6 -t 300      # provo 6 javë me limit 300 s
python social_golfers_dfs.py --landscape -w 10
```

Kërkon vetëm Python 3 (pa librari të jashtme).
