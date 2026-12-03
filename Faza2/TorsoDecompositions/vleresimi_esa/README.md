# Verifikimi me kodin zyrtar të ESA-s

Ngarkimi në platformën e ESA-s nuk funksionon, prandaj zgjidhjet tona i vlerësojmë **me vetë kodin zyrtar të vlerësimit** që ESA e ka publik në faqen e problemit ([Small graph](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/p/small-graph) → *Evaluation code*).

**Në këtë repo nuk ka asnjë rresht të kodit të ESA-s.** Skripti `vlereso_esa.py` (i yni) e **shkarkon** skedarin origjinal kur ekzekutohet, i jep zgjidhjet tona (`results/submission_*.json`) dhe printon score-in:

- kodi i ESA-s = "gjyqtari": vetëm i noton zgjidhjet;
- zgjidhjet i gjejnë algoritmet tona (`greedy.py`, `peeling.py`, `simulated_annealing.py`, …).

**Formula zyrtare:** `fitness = [width, t]`, pika referuese `(n, n)`, `score = −hypervolume` (pygmo).

## Rezultati

| Grafi | Score zyrtar ESA |
|---|---|
| easy (`small-graph`) | **−1 824 360** |
| medium (`medium-graph`) | **−1 640 309** |
| hard (`large-graph`) | **−5 473 582** |

Këto janë identike me score-et që llogarit `main.py` me kodin tonë.

## Si ekzekutohet në Kaggle

1. Kyçu në [kaggle.com](https://www.kaggle.com) → **Create → New Notebook**. Te paneli djathtas: **Internet: On** (kërkon verifikim të telefonit një herë).
2. Në qelizën e parë:
   ```
   !git clone https://github.com/semiinemuharremi/inteligjenca-artificiale
   !pip install -q pygmo loguru
   !python inteligjenca-artificiale/Faza2/TorsoDecompositions/vleresimi_esa/vlereso_esa.py
   ```
3. Pas rreth 1–2 minutash del:
   ```
   easy  : 20 zgjidhje | score zyrtar ESA = -1,824,360
   medium: 20 zgjidhje | score zyrtar ESA = -1,640,309
   hard  : 20 zgjidhje | score zyrtar ESA = -5,473,582
   ```
