"""
vlereso_esa.py - Vlereson zgjidhjet tona (results/submission_*.json) me KODIN ZYRTAR
te vleresimit te ESA-s, i cili SHKARKOHET direkt nga platforma Optimise kur ekzekutohet.

Ne repo nuk ruhet asnje rresht i kodit te ESA-s: skripti e merr skedarin origjinal nga
    https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-small-graph-1711380312223.py
(te tre grafet perdorin te njejtin kod vleresimi; ndryshon vetem grafi qe i jepet).

Kodi zyrtar:  fitness = [width, t],  pika referuese (n, n),  score = -hypervolume (pygmo).

Perdorimi (kerkon internet):
    pip install torch pygmo loguru
    python vleresimi_esa/vlereso_esa.py              # te tre grafet
    python vleresimi_esa/vlereso_esa.py easy         # vetem nje
Ne Kaggle: shih README.md ne kete folder.
"""
import importlib.util
import json
import os
import shutil
import sys
import time
import urllib.request

import numpy as np

URL_ESA = ("https://api.optimize.esa.int/media/problems/"
           "spoc-3-torso-decompositions-small-graph-1711380312223.py")

KETU = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(KETU, "..", "results")
DATA = os.path.join(KETU, "..", "data")
PUNA = os.path.join(KETU, "_esa")     # folder i perkohshem (jo ne git)


def pergatit_kodin_esa():
    """Shkarkon kodin zyrtar dhe pergatit strukturen e folderave qe ai pret
    (data/spoc3/torso/<graf>.gr). Kthen modulin e importuar."""
    os.makedirs(os.path.join(PUNA, "data", "spoc3", "torso"), exist_ok=True)
    for g in ("easy", "medium", "hard"):
        shutil.copy(os.path.join(DATA, f"{g}.gr"),
                    os.path.join(PUNA, "data", "spoc3", "torso", f"{g}.gr"))
    skedari = os.environ.get("ESA_UDP_FILE")          # opsionale: kopje lokale e skedarit
    if not skedari:
        skedari = os.path.join(PUNA, "esa_torso_udp.py")
        print("Po shkarkohet kodi zyrtar i ESA-s ...")
        urllib.request.urlretrieve(URL_ESA, skedari)
    sys.path.insert(0, os.path.dirname(os.path.abspath(skedari)))
    spec = importlib.util.spec_from_file_location("esa_torso_udp", skedari)
    modul = importlib.util.module_from_spec(spec)
    sys.modules["esa_torso_udp"] = modul             # qe proceset paralele ta gjejne klasen
    spec.loader.exec_module(modul)                    # krijon modul.udp per grafin easy
    return modul


if __name__ == "__main__":
    grafet = sys.argv[1:] or ["easy", "medium", "hard"]
    esa = pergatit_kodin_esa()
    for g in grafet:
        t0 = time.time()
        # combine_scores() i ESA-s perdor variablen globale `udp` -> e vendosim per kete graf
        esa.udp = esa.graph_torso_udp(f"data/spoc3/torso/{g}.gr")
        xs = json.load(open(os.path.join(RESULTS, f"submission_{g}.json")))[0]["decisionVector"]
        fitness = esa.udp.batch_fitness(np.array(xs).flatten(), max_workers=2)
        pikat = np.array(fitness, dtype=float).reshape(-1, 2)          # [width, t] per zgjidhje
        score = esa.combine_scores(pikat)
        print(f"{g:6s}: {len(xs)} zgjidhje | score zyrtar ESA = {score:,.0f}  ({time.time() - t0:.0f}s)")
