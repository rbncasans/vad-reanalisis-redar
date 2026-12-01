"""Figuras: curvas ROC y curvas de calibración (probabilidades OOF promediadas por paciente)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score

HERE = Path(__file__).parent; RES = HERE.parent / "results"
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(RES / "pred_promediadas.csv")
SHOW = [("R_shared_clasico", "RF clásico (publicado)"), ("LR_clasico", "Logística, 4 var. clásicas"),
        ("EN_todas", "Elastic-net, todas"), ("ORD_todas", "Ridge ordinal, todas"), ("AUTO", "AUTO (elige algoritmo)")]
SHOW = [(k, v) for k, v in SHOW if k in P]
COL = ["#257de0", "#f47230", "#00b894", "#6a4ce2", "#ec4647"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(11, 5), dpi=200)
for (k, lab), c in zip(SHOW, COL):
    fpr, tpr, _ = roc_curve(y, P[k]); ax[0].plot(fpr, tpr, lw=2, color=c, label=f"{lab} (AUC {roc_auc_score(y, P[k]):.3f})")
    q = pd.qcut(P[k].rank(method="first"), 5, labels=False)
    g = pd.DataFrame({"p": P[k], "y": y, "q": q}).groupby("q").mean()
    ax[1].plot(g.p, g.y, "-o", lw=2, ms=6, color=c, label=lab)
ax[0].plot([0, 1], [0, 1], color=GRID, lw=1, ls="--")
ax[0].set(xlabel="1 − especificidad", ylabel="Sensibilidad", title="Curvas ROC (Cormack ≥ III)")
lim = max(0.6, ax[1].get_xlim()[1])
ax[1].plot([0, lim], [0, lim], color=GRID, lw=1, ls="--")
ax[1].set(xlabel="Probabilidad predicha (media del quintil)", ylabel="Proporción observada de Cormack ≥ III",
          title="Calibración (quintiles)")
for a in ax:
    a.grid(color=GRID, lw=0.6); a.legend(frameon=False, fontsize=8, labelcolor=TXT)
    a.title.set_color(TXT)
fig.tight_layout(); fig.savefig(RES / "figura_roc_calibracion.png", facecolor="white")
print("ok")
