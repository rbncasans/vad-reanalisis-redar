"""Panel D corregido de la Figura 2 de Madrid-Vázquez et al. 2024 (fe de errores): curvas ROC del modelo clásico,
de la suma ecográfica A + B + C y del modelo combinado real (clásico + A + B + C), con las probabilidades
promediadas de la réplica con el código y la semilla originales (results/pred_promediadas.csv, columnas R_original_*).
AUC con IC 95 % de Hanley y McNeil calculado sobre el AUC redondeado a 2 decimales, como hace MLeval
(así se reproducen los IC publicados, p. ej. 0,61 (0,52-0,7) para la edad)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score
HERE = Path(__file__).parent; OUT = HERE.parent / "fe_de_errores" / "Figura2D_corregida"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False})
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(HERE.parent / "results" / "pred_promediadas.csv")
def hm(a, n1=int(y.sum()), n0=int((1 - y).sum())):
    q1, q2 = a / (2 - a), 2 * a * a / (1 + a)
    se = np.sqrt((a * (1 - a) + (n1 - 1) * (q1 - a * a) + (n0 - 1) * (q2 - a * a)) / (n1 * n0)); return a - 1.96 * se, a + 1.96 * se
coma = lambda v: f"{v:.2f}".replace(".", ",")
MOD = [("R_original_clasico", "Modelo clásico", "#333333", "-"), ("R_original_eco_abc", "Distancia A+B+C", "#999999", "--"),
       ("R_original_combinado", "Modelo combinado", "#000000", ":")]
fig = plt.figure(figsize=(130 / 25.4, 70 / 25.4)); ax = fig.add_axes([0.10, 0.15, 0.80 * 70 / 130, 0.80])
ax.plot([0, 1], [0, 1], color="#cccccc", lw=0.6)
for c, lab, col, ls in MOD:
    a = round(roc_auc_score(y, P[c]), 2); lo, hi = hm(a); f, t, _ = roc_curve(y, P[c])  # MLeval redondea el AUC antes del IC
    ax.plot(f, t, color=col, lw=1.4, ls=ls, label=f"{lab}\nAUC-ROC = {coma(a)} ({coma(lo)}-{coma(hi)})")
ax.set_xlabel("1 − especificidad"); ax.set_ylabel("Sensibilidad"); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
ax.xaxis.set_major_formatter(lambda v, _: coma(v).replace(",00", "") if v in (0, 1) else coma(v))
ax.yaxis.set_major_formatter(lambda v, _: coma(v).replace(",00", "") if v in (0, 1) else coma(v))
ax.legend(loc="center left", bbox_to_anchor=(1.03, 0.5), frameon=False, labelspacing=1.0, handlelength=2.6)
for ext, kw in (("pdf", {}), ("png", {"dpi": 300}), ("tiff", {"dpi": 1000})):
    fig.savefig(f"{OUT}.{ext}", facecolor="white", bbox_inches="tight", pad_inches=0.04, **kw)
print("ok")
