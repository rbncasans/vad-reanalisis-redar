"""Figuras del material suplementario S2 (el nombre del archivo coincide con la numeración de S2):
  figS1_delta_auc.png         Figura S1. Diferencia de AUC frente al RF clásico (IC bootstrap) de todos los modelos.
  figS2_curva_aprendizaje.png Figura S2. Curva de aprendizaje.
  apoyo_calibracion.png       Versión de trabajo de la calibración; la versión del artículo es la Figura 3 (12_figura_calibracion.py).
  apoyo_roc_bandas.png        Versión de trabajo de las bandas ROC; la versión del artículo es la Figura 1 (11_figura_roc_bandas.py).
Lee los CSV de results/ generados por 03, 06 y 08."""
from pathlib import Path
import re
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent; RES = HERE.parent / "results"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})
NOMBRE = {"R_shared_combinado": "RF combinado (clásico + eco)", "R_shared_eco_abc": "RF solo eco A+B+C",
          "AUTO": "AUTO", "EN_splines": "Elastic-net con splines", "EN_todas": "Elastic-net, 11 predictores",
          "GBM_todas": "Gradient boosting, 11 predictores", "LR_clasico": "Logística, 4 variables clásicas",
          "ORD_clasico": "Ordinal auxiliar, 4 variables", "ORD_todas": "Ordinal auxiliar, 11 predictores",
          "RF_clasico": "RF clásico (mtry anidado)", "RF_todas": "RF, 11 predictores"}

# ---- S1: forest de ΔAUC ----
t = pd.read_csv(RES / "tabla_resultados.csv")
t = t[t["ΔAUC vs RF clásico [bootstrap]"].notna()].copy()
num = lambda s: [float(x) for x in re.findall(r"[+-]?\d+\.\d+", s)]
t[["d", "lo", "hi"]] = pd.DataFrame(t["ΔAUC vs RF clásico [bootstrap]"].map(num).tolist(), index=t.index)
t = t.sort_values("d")
fp = lambda p: f"{p:.3f}" if p < 0.01 else f"{p:.2f}"
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=200)
yy = np.arange(len(t))
ax.hlines(yy, t.lo, t.hi, color="#257de0", lw=2)
ax.plot(t.d, yy, "o", color="#257de0", ms=6)
ax.axvline(0, color=TXT2, lw=1, ls="--")
ax.set_yticks(yy, [NOMBRE.get(m, m) for m in t.Modelo])
for yi, (_, r) in zip(yy, t.iterrows()):
    ax.text(0.20, yi, f"{r.d:+.3f}  (p = {fp(float(r['p DeLong']))})", va="center", fontsize=8, color=TXT)
ax.set_xlim(-0.30, 0.32); ax.set_xlabel("ΔAUC frente al RF clásico publicado (IC 95 % bootstrap)")
ax.grid(axis="x", color=GRID, lw=0.6); fig.tight_layout(); fig.savefig(RES / "figS1_delta_auc.png", facecolor="white")

# ---- Figura S2: curva de aprendizaje ----
c = pd.read_csv(RES / "curva_aprendizaje.csv")
ETQ = {"LR 4 variables clásicas": "Logística, 4 variables clásicas", "LR ridge todas (C=0,1)": "Logística ridge, 11 predictores (C = 0,1)",
       "Ridge ordinal todas (α=30)": "Ordinal auxiliar, 11 predictores (α = 30)",
       "RF clásico publicado (mtry=2)": "RF clásico publicado (mtry = 2)"}
fig, ax = plt.subplots(figsize=(6, 3.6), dpi=200)
for (m, g), col in zip(c.groupby("modelo", sort=False), ["#f47230", "#00b894", "#6a4ce2", "#257de0"]):
    ax.errorbar(g.n_entreno, g["mean"], yerr=g["std"], fmt="-o", ms=4, lw=2, capsize=3, color=col, label=ETQ.get(m, m))
ax.set(xlabel="Pacientes de entrenamiento (eventos = 12,5 %)", ylabel="AUC (media ± DE, 50 repeticiones)")
ax.grid(color=GRID, lw=0.6); ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(RES / "figS2_curva_aprendizaje.png", facecolor="white")

# ---- apoyo: bandas ROC (la del artículo es la Figura 1) ----
b = pd.read_csv(RES / "roc_bandas_ic95.csv")
ORDEN = ["LR_clasico", "EN_todas", "ORD_todas", "AUTO", "EN_splines", "ORD_clasico", "RF_clasico", "RF_todas",
         "GBM_todas", "R_shared_combinado", "R_shared_eco_abc"]
COLS = ["#f47230", "#00b894", "#6a4ce2", "#ec4647", "#0f9d8a", "#8e6bd8", "#2b6cb0", "#c05621", "#b7791f", "#4a5568", "#a0aec0"]
ref = b[b.modelo == "R_shared_clasico"]
fig, axs = plt.subplots(3, 4, figsize=(12, 9), dpi=200, sharex=True, sharey=True)
for a, m, col in zip(axs.ravel(), ORDEN, COLS):
    g = b[b.modelo == m]; lab = NOMBRE.get(m, m)
    a.fill_between(ref.fpr, ref.tpr_lo, ref.tpr_hi, color="#257de0", alpha=0.15, lw=0)
    a.plot(ref.fpr, ref.tpr, color="#257de0", lw=1.5, ls=":")
    a.fill_between(g.fpr, g.tpr_lo, g.tpr_hi, color=col, alpha=0.25, lw=0)
    a.plot(g.fpr, g.tpr, color=col, lw=2)
    a.plot([0, 1], [0, 1], color=GRID, lw=1, ls="--")
    a.set_title(lab, fontsize=9, color=TXT); a.grid(color=GRID, lw=0.6)
last = axs.ravel()[-1]
last.fill_between(ref.fpr, ref.tpr_lo, ref.tpr_hi, color="#257de0", alpha=0.25, lw=0)
last.plot(ref.fpr, ref.tpr, color="#257de0", lw=2); last.plot([0, 1], [0, 1], color=GRID, lw=1, ls="--")
last.set_title("Referencia: RF clásico publicado", fontsize=9, color=TXT); last.grid(color=GRID, lw=0.6)
for a in axs[-1]: a.set_xlabel("1 − especificidad")
for a in axs[:, 0]: a.set_ylabel("Sensibilidad")
fig.tight_layout(); fig.savefig(RES / "apoyo_roc_bandas.png", facecolor="white")
print("ok")

# ---- apoyo: calibración de todos los modelos (la del artículo es la Figura 3) (quintiles de probabilidad promediada) ----
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(RES / "pred_promediadas.csv")
tab = pd.read_csv(RES / "tabla_resultados.csv").set_index("Modelo")
fig, axs = plt.subplots(3, 4, figsize=(12, 9), dpi=200, sharex=True, sharey=True)
for a, m, col in zip(axs.ravel(), ORDEN + ["R_shared_clasico"], COLS + ["#257de0"]):
    q = pd.qcut(P[m].rank(method="first"), 5, labels=False)
    g = pd.DataFrame({"p": P[m], "y": y, "q": q}).groupby("q").mean()
    a.plot([0, 0.6], [0, 0.6], color=GRID, lw=1, ls="--")
    a.plot(g.p, g.y, "-o", color=col, lw=2, ms=5)
    lab = "Referencia: RF clásico publicado" if m == "R_shared_clasico" else NOMBRE.get(m, m)
    a.set_title(f"{lab}\npendiente {tab.loc[m, 'Pendiente calib.']:.2f}", fontsize=8.5, color=TXT)
    a.grid(color=GRID, lw=0.6); a.set_xlim(0, 0.6); a.set_ylim(0, 0.6)
for a in axs[-1]: a.set_xlabel("Probabilidad predicha (media del quintil)")
for a in axs[:, 0]: a.set_ylabel("Proporción observada")
fig.tight_layout(); fig.savefig(RES / "apoyo_calibracion.png", facecolor="white")
print("ok calibración")
