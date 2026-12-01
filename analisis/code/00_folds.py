"""Genera las particiones compartidas: 100 repeticiones de CV estratificada 4-fold.
Todas las comparaciones (R/caret y Python) usan EXACTAMENTE estas particiones,
de modo que las diferencias entre modelos son pareadas (mismo paciente, mismo fold)."""
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedKFold
from pathlib import Path

HERE = Path(__file__).parent
d = pd.read_csv(HERE / "ecoaerea.csv")
y = (d["Cormack_3_o_Mayor"] == "Si").astype(int).values
N_REP, K = 100, 4
rows = []
for r in range(N_REP):
    skf = StratifiedKFold(n_splits=K, shuffle=True, random_state=1000 + r)
    for f, (_, te) in enumerate(skf.split(np.zeros(len(y)), y)):
        for i in te:
            rows.append((r, f, i))
pd.DataFrame(rows, columns=["rep", "fold", "row"]).to_csv(HERE / "folds.csv", index=False)
print("ok", len(rows))
