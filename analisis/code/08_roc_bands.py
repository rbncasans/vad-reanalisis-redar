"""Bandas de confianza al 95 % de las curvas ROC: bootstrap de pacientes (2000 réplicas,
estratificado por clase), sensibilidad interpolada en una rejilla fija de 1-especificidad
(promediado vertical), percentiles 2,5 y 97,5 punto a punto."""
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import roc_curve

HERE = Path(__file__).parent; RES = HERE.parent / "results"
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(RES / "pred_promediadas.csv")
MODELS = [c for c in P.columns if not c.startswith("R_original")]   # todos los modelos evaluados con las particiones comunes
grid = np.round(np.linspace(0, 1, 51), 2)
def tpr_at(yv, p):
    f, t, _ = roc_curve(yv, p)
    return np.interp(grid, f, t, left=0, right=1)   # escalón: toma la sensibilidad máxima alcanzada
rng = np.random.default_rng(11)
pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
boot_idx = [np.r_[rng.choice(pos, len(pos)), rng.choice(neg, len(neg))] for _ in range(2000)]
rows = []
for m in MODELS:
    p = P[m].values
    est = tpr_at(y, p)
    B = np.array([tpr_at(y[i], p[i]) for i in boot_idx])
    lo, hi = np.percentile(B, [2.5, 97.5], axis=0)
    for g, e, l, h in zip(grid, est, lo, hi):
        rows.append((m, g, round(e, 3), round(l, 3), round(h, 3)))
out = pd.DataFrame(rows, columns=["modelo", "fpr", "tpr", "tpr_lo", "tpr_hi"])
out.to_csv(RES / "roc_bandas_ic95.csv", index=False)
print(out[out.fpr.isin([0.2, 0.4, 0.6])].to_string(index=False))
