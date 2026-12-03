# Detyra 2 – SAT Problem: Ulja e mysafirëve në aheng

## 1. Problemi

Në një aheng janë ftuar **100 mysafirë** (`M1 … M100`) që duhet të ulen në **10 tavolina** me nga **10 karrige**. Kushtet:

| # | Kushti |
|---|---|
| K1 | Çdo mysafir ulet në **saktësisht një** tavolinë |
| K2 | Çdo tavolinë ka **saktësisht 10** mysafirë |
| K3 | Çiftet në listën **"nuk mund të ulen bashkë"** (p.sh. `(M1, M5)`) nuk janë në të njëjtën tavolinë |
| K4 | Çiftet në listën **"duhet të ulen bashkë"** janë në të njëjtën tavolinë |
| K5 | Në çdo tavolinë dallimi mes meshkujve dhe femrave është **të shumtën ±3** |

Kërkesa: **të definohet formula SAT** për këtë problem. Programi e ndërton formulën, e ruan në formatin standard DIMACS, e zgjidh me SAT solver dhe e verifikon zgjidhjen.

## 2. Variablat logjike

Për çdo mysafir `g ∈ {1,…,100}` dhe tavolinë `t ∈ {1,…,10}`:

```
x(g,t) = TRUE  ⇔  mysafiri g ulet në tavolinën t
```

Gjithsej **100 × 10 = 1 000 variabla kryesore**. Në kod: `x(g,t) = (g−1)·10 + t`, pra numrat 1 … 1000 në DIMACS.

> **Pse jo variabla për karriget**, `y(g,t,k)`? Asnjë kusht nuk varet nga karrigia e saktë brenda tavolinës. Me `y` do të kishim 10 000 variabla dhe 10! herë më shumë zgjidhje simetrike, pa asnjë përfitim. Pasi dihet tavolina, mysafirët ulen në karriget 1–10 sipas radhës.

## 3. Formula SAT

Formula është konjunksion (∧) i pesë grupeve të kushteve. Çdo kusht shkruhet në **CNF**: AND i klauzolave, ku çdo klauzolë është OR i literaleve.

### K1 – Çdo mysafir në saktësisht një tavolinë

**Të paktën një:** për çdo `g`:
```
x(g,1) ∨ x(g,2) ∨ … ∨ x(g,10)
```
**Të shumtën një:** për çdo `g` dhe çdo çift tavolinash `t₁ < t₂`:
```
¬x(g,t₁) ∨ ¬x(g,t₂)
```
Gjithsej 100 + 100·C(10,2) = 100 + 4 500 klauzola.

### K2 – Çdo tavolinë ka saktësisht 10 mysafirë

```
∑_g x(g,t) ≤ 10        për çdo tavolinë t
```

**Mjafton "të shumtën 10", jo "saktësisht 10".** Sipas K1, të 100 mysafirët janë ulur. Nëse çdo tavolinë ka ≤ 10 dhe gjithsej janë 100 = 10 × 10, atëherë çdo tavolinë ka **saktësisht** 10 (parimi i kafazit, *pigeonhole*). Kjo e përgjysmon kodimin.

### K3 – Çiftet që NUK mund të ulen bashkë

Për çdo çift `(a, b)` në listë dhe çdo tavolinë `t`:
```
¬x(a,t) ∨ ¬x(b,t)
```
pra "jo të dy në tavolinën t".

### K4 – Çiftet që DUHET të ulen bashkë

Për çdo çift `(a, b)` në listë dhe çdo `t`: `x(a,t) ↔ x(b,t)`, që në CNF bëhet:
```
(¬x(a,t) ∨ x(b,t))  ∧  (x(a,t) ∨ ¬x(b,t))
```
Transitiviteti vjen vetvetiu: nëse `(M1,M2)` dhe `(M2,M3)` duhet të jenë bashkë, edhe M1 e M3 përfundojnë bashkë.

### K5 – Gjinia: |meshkuj − femra| ≤ 3

Në çdo tavolinë ka 10 mysafirë, pra `M_t + F_t = 10`. Atëherë:
```
|M_t − F_t| ≤ 3  ⇔  |2·M_t − 10| ≤ 3  ⇔  3.5 ≤ M_t ≤ 6.5  ⇔  M_t ∈ {4, 5, 6}
```
Pra në çdo tavolinë ka **4 deri 6 meshkuj** dhe **4 deri 6 femra**. Meqë `M_t + F_t = 10`, kemi `M_t ≥ 4 ⇔ F_t ≤ 6`, kështu që mjaftojnë dy kufizime "të shumtën":
```
∑_{g mashkull} x(g,t) ≤ 6     dhe     ∑_{g femër} x(g,t) ≤ 6        për çdo t
```

### Formula e plotë

```
Φ = ⋀_g [ ⋁_t x(g,t) ]                                   (K1a)
  ∧ ⋀_g ⋀_{t₁<t₂} [ ¬x(g,t₁) ∨ ¬x(g,t₂) ]                (K1b)
  ∧ ⋀_t AtMost₁₀( x(1,t), …, x(100,t) )                  (K2)
  ∧ ⋀_{(a,b)∈JoBashkë} ⋀_t [ ¬x(a,t) ∨ ¬x(b,t) ]         (K3)
  ∧ ⋀_{(a,b)∈Bashkë} ⋀_t [ (¬x(a,t) ∨ x(b,t)) ∧ (x(a,t) ∨ ¬x(b,t)) ]   (K4)
  ∧ ⋀_t AtMost₆( x(g,t) : g mashkull )                   (K5a)
  ∧ ⋀_t AtMost₆( x(g,t) : g femër )                      (K5b)
```

**Φ është e plotësueshme (SAT) ⇔ ekziston një ulje që i plotëson të gjitha kushtet.** Nga modeli lexohet ulja: mysafiri `g` ulet në tavolinën `t` për të cilën `x(g,t) = TRUE`.

## 4. Kodimi i kufizimeve "të shumtën k" (AtMostₖ)

Kodimi naiv i `AtMost_k(x₁…x_n)` kërkon një klauzolë për çdo nënbashkësi me `k+1` variabla: `¬x_{i₁} ∨ … ∨ ¬x_{i_{k+1}}`, pra `C(n, k+1)` klauzola:

| Kufizimi | Kodimi naiv |
|---|---|
| AtMost₁₀ mbi 100 mysafirë (K2) | C(100, 11) ≈ **1.4 × 10¹⁴** klauzola për tavolinë |
| AtMost₆ mbi 54 femra (K5) | C(54, 7) ≈ **1.8 × 10⁸** klauzola për tavolinë |

Kjo është e pamundur në praktikë. Prandaj përdoret **Sequential Counter** (Sinz, 2005), që shton variabla ndihmëse:

```
s(i,j) = "ndërmjet x₁ … x_i janë të vërteta të paktën j"     (i = 1…n−1, j = 1…k)
```

Klauzolat:
```
¬x₁ ∨ s(1,1)
¬s(1,j)                                   për j = 2…k
për i = 2 … n−1:
    ¬x_i ∨ s(i,1)
    ¬s(i−1,1) ∨ s(i,1)
    ¬x_i ∨ ¬s(i−1,j−1) ∨ s(i,j)           për j = 2…k     (numëruesi rritet)
    ¬s(i−1,j) ∨ s(i,j)                    për j = 2…k     (numëruesi nuk zbret)
    ¬x_i ∨ ¬s(i−1,k)                      (nuk lejohet e (k+1)-ta)
¬x_n ∨ ¬s(n−1,k)
```

Kjo jep vetëm `O(n·k)` klauzola dhe variabla. Kodimi është testuar me forcë brutale për të gjitha `n ≤ 7` dhe çdo `k`: për çdo vlerësim të `x`, formula është e plotësueshme saktësisht kur `∑x ≤ k`.

## 5. Thyerja e simetrisë

Tavolinat janë identike: çdo zgjidhje mund të kthehet në 10! = 3 628 800 zgjidhje të tjera duke i ndërruar emrat e tavolinave. Pa humbur asnjë zgjidhje thelbësore, fiksojmë mysafirin e parë në tavolinën e parë:
```
x(1,1)
```
Kjo e ndihmon solver-in të mos eksplorojë degë simetrike. Opsioni `--pa_simetri` e çaktivizon.

## 6. Madhësia e formulës dhe landscape

**Hapësira e kërkimit:** numri i mënyrave për t'i ndarë 100 mysafirë në 10 tavolina me nga 10:
```
100! / (10!)¹⁰ ≈ 2.4 × 10⁹²        (≈ 6.5 × 10⁸⁵ nëse tavolinat nuk dallohen)
```
Për variablat boolean, hapësira teorike është 2¹⁰⁰⁰ ≈ 10³⁰¹ vlerësime.

**Formula për instancën e dhënë** (`instanca_aheng.json`):

| Grupi | Klauzola |
|---|---|
| K1 të paktën një tavolinë | 100 |
| K1 të shumtën një tavolinë | 4 500 |
| K2 kapaciteti (sequential counter) | 20 690 |
| K3 jo bashkë (200 çifte × 10) | 2 000 |
| K4 bashkë (20 çifte × 10 × 2) | 400 |
| K5 meshkuj ≤ 6 | 5 790 |
| K5 femra ≤ 6 | 6 830 |
| Simetria | 1 |
| **Gjithsej** | **40 311 klauzola, 16 780 variabla** (1 000 kryesore + 15 780 ndihmëse) |

## 7. Instancat dhe rezultatet

Detyra nuk jep lista konkrete, prandaj programi përdor instanca në formatin JSON:
```json
{
  "gjinia":    ["F", "M", "F", ...],        // 100 elemente, M = mashkull, F = femër
  "jo_bashke": [[1, 5], [12, 40], ...],     // çiftet që nuk mund të ulen bashkë
  "bashke":    [[3, 17], ...]               // çiftet që duhet të ulen bashkë
}
```
Mund ta zëvendësoni me listat e profesorit në të njëjtin format.

| Instanca | Përmbajtja | Rezultati |
|---|---|---|
| `instanca_aheng.json` | 100 mysafirë (46 M, 54 F), 200 çifte "jo bashkë", 20 çifte "bashkë" | **SATISFIABLE** për ~0.3 s, verifikuar ✔ |
| `instanca_unsat.json` | M1–M2 bashkë, M2–M3 bashkë, **por M1–M3 jo bashkë** | **UNSATISFIABLE** për ~0.02 s |

Shembull i zgjidhjes (pjesë):
```
T1  (meshkuj 6, femra 4): M1[F], M5[M], M20[F], M32[F], M37[M], M44[M], M45[M], M56[F], M72[M], M85[M]
T2  (meshkuj 5, femra 5): M12[F], M30[M], M40[M], M62[M], M73[F], M75[F], M81[M], M82[M], M83[F], M94[F]
...
```

**Verifikimi i pavarur:** pas zgjidhjes, funksioni `verifiko()` i kontrollon të gjitha kushtet direkt mbi uljen (pa SAT): 10 mysafirë për tavolinë, gjinia, çiftet "jo bashkë" dhe çiftet "bashkë". Kështu konfirmohet që formula është e saktë.

Instanca `unsat` tregon që formula zbulon edhe kontradiktat e fshehura: transitiviteti i K4 e detyron M1 me M3, kurse K3 e ndalon.

## 8. Si ekzekutohet

```bash
pip install python-sat                      # SAT solver-i (Glucose); nuk nevojitet për ndërtimin e formulës
python aheng_sat.py                         # instanca kryesore
python aheng_sat.py -i instanca_unsat.json  # shembulli pa zgjidhje
python aheng_sat.py --gjenero --seed 5      # instancë e re e rastësishme
python aheng_sat.py --pa_simetri            # pa thyerje simetrie
```

**Skedarët që krijohen:**
- `instanca_aheng.cnf`: formula në **DIMACS** (`p cnf 16780 40311`). Mund të jepet çdo SAT solver-i (minisat, glucose, kissat …). Në krye ka komente që shpjegojnë kuptimin e variablave.
- `instanca_aheng_zgjidhja.json`: ulja (tavolina → karrigia → mysafiri).

## 9. Përfundime

- Problemi kodohet natyrshëm me **1 000 variabla boolean** `x(g,t)`.
- Kushtet e thjeshta (K1b, K3, K4) janë klauzola me 2 literale. Kushtet e numërimit (K2, K5) kërkojnë **kodim të kardinalitetit**: kodimi naiv do të kishte 10¹⁴ klauzola, kurse sequential counter vetëm rreth 33 000.
- Dy thjeshtime e zvogëlojnë formulën pa e ndryshuar kuptimin:
  1. "saktësisht 10" → "të shumtën 10" (pigeonhole);
  2. `|M − F| ≤ 3` → "të shumtën 6 meshkuj dhe të shumtën 6 femra".
- SAT solver-i modern e zgjidh instancën në nën 1 sekondë, edhe pse hapësira e kërkimit ka ~10⁹² mundësi.
