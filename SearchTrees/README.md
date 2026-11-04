# Detyra 4 – Search Trees
**8-Puzzle · Missionaries and Cannibals · Rotating Workforce Scheduling**

Detyra kërkon konstruktimin e pemës së kërkimit (search tree) për tri probleme. Pemët janë vizatuar me dorë në fletë A4, dhe fotot e fletëve janë në fund të këtij dokumenti.

## Si lexohet pema

- **Rrënja** është gjendja fillestare.
- Çdo **nyje** është një gjendje, dhe çdo **degë** është një veprim.
- **✗ e pavlefshme:** gjendja shkel rregullat e problemit, prandaj nuk zgjerohet.
- **✗ përsëritje:** gjendja është parë më herët në pemë, prandaj nuk zgjerohet.
- **✓ qëllimi:** gjendja e zgjidhjes. Rruga nga rrënja deri këtu është zgjidhja.

## 1. 8-Puzzle

| | |
|---|---|
| **Gjendja** | Rrjeta 3×3 me pllakat 1–8 dhe një vend bosh |
| **Gjendja fillestare** | `1 2 3 / _ 4 6 / 7 5 8` |
| **Gjendja e qëllimit** | `1 2 3 / 4 5 6 / 7 8 _` |
| **Veprimet** | Vendi bosh lëviz Lart, Poshtë, Majtas, Djathtas (2–4 fëmijë për nyje) |
| **Zgjidhja** | Djathtas → Poshtë → Djathtas (3 hapa) |


## 2. Missionaries and Cannibals

| | |
|---|---|
| **Gjendja** | `(M, K, B)`: misionarët dhe kanibalët në bregun e majtë, B = barka (1 majtas, 0 djathtas) |
| **Gjendja fillestare** | `(3, 3, 1)` |
| **Gjendja e qëllimit** | `(0, 0, 0)` |
| **Veprimet** | Barka çon 1M, 2M, 1K, 2K ose 1M1K |
| **Kufizimi** | Në asnjë breg kanibalët s'janë më shumë se misionarët, kur aty ka misionarë |
| **Zgjidhja** | 11 kalime |

```
(3,3,1) →2K→ (3,1,0) →1K→ (3,2,1) →2K→ (3,0,0) →1K→ (3,1,1) →2M→ (1,1,0)
→1M1K→ (2,2,1) →2M→ (0,2,0) →1K→ (0,3,1) →2K→ (0,1,0) →1K→ (0,2,1) →2K→ (0,0,0)
```


## 3. Rotating Workforce Scheduling

Instancë e thjeshtuar: 3 punëtorë × 7 ditë. Ndërrimet janë **D** (ditë), **N** (natë) dhe **O** (pushim). Orari rrotullohet: çdo javë punëtori kalon në rreshtin tjetër.

| | |
|---|---|
| **Rregullat** | Çdo ditë saktësisht 1 D, 1 N, 1 O · pas N s'vjen D · maksimum 3 ditë pune rresht |
| **Gjendja** | Tabela 3×7 e mbushur pjesërisht |
| **Gjendja fillestare** | Tabela bosh |
| **Gjendja e qëllimit** | Tabela e plotë që i plotëson të gjitha rregullat |
| **Veprimet** | Vendos D, N ose O në qelizën e ardhshme (rresht pas rreshti), maksimum 3 fëmijë |
| **Thellësia** | 21 nivele |

Zgjidhja:

| | H | M | M | E | P | S | D |
|---|---|---|---|---|---|---|---|
| Punëtori 1 | D | D | N | O | D | D | D |
| Punëtori 2 | O | N | O | D | N | O | N |
| Punëtori 3 | N | O | D | N | O | N | O |


## Fletët e vizatuara me dorë

### 1. 8-Puzzle
![8-Puzzle](8puzzle.png)

### 2. Missionaries and Cannibals
![Missionaries and Cannibals](missionariesandcannibals.png)

### 3. Rotating Workforce Scheduling
![Rotating Workforce Scheduling](rotatingworkforcescheduling.png)
