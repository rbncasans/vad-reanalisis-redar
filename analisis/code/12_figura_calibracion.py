"""Figura 3 del artículo: calibración por quintiles de todos los modelos (12 paneles), mismo orden y estilo
que la Figura 1. Normas REDAR: 190 mm de ancho, Liberation Sans (métrica de Arial) >= 7 pt, PDF/EPS con
fuentes incrustadas y TIFF RGB a 1000 ppp. Lee code/ecoaerea.csv, results/pred_promediadas.csv (03_evaluate.py)
y results/tabla_resultados.csv (pendiente y calibración en conjunto, media de las 100 repeticiones)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scipy.stats import beta

HERE = Path(__file__).parent; RES = HERE.parent / "results"
OUT = RES / "figura_articulo_calibracion"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False})
AZ, VE, GR, NE, SEC = "#257de0", "#00a888", "#999999", "#000000", "#444444"
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(RES / "pred_promediadas.csv")
T = pd.read_csv(RES / "tabla_resultados.csv").set_index("Modelo")
coma = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")

PANELES = [("LR_clasico", "Logística, 4 variables clásicas"), ("EN_todas", "Elastic-net, 11 predictores"),
           ("ORD_todas", "Ordinal auxiliar, 11 predictores"), ("AUTO", "AUTO (elige el algoritmo)"),
           ("EN_splines", "Elastic-net con splines, 11 predictores"), ("ORD_clasico", "Ordinal auxiliar, 4 variables clásicas"),
           ("RF_clasico", "RF clásico, mtry y umbral anidados"), ("RF_todas", "Random forest, 11 predictores"),
           ("GBM_todas", "Gradient boosting, 11 predictores"), ("R_shared_combinado", "RF combinado (clásico + eco A+B+C)"),
           ("R_shared_eco_abc", "RF solo ecografía A+B+C"), ("R_shared_clasico", "RF clásico publicado (referencia)")]

def quintiles(p):
    q = pd.qcut(pd.Series(p).rank(method="first"), 5, labels=False)
    g = pd.DataFrame({"p": p, "y": y, "q": q}).groupby("q").agg(p=("p", "mean"), k=("y", "sum"), n=("y", "size"))
    g["obs"] = g.k / g.n
    g["lo"] = [beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0 for k, n in zip(g.k, g.n)]   # Clopper-Pearson
    g["hi"] = [beta.ppf(0.975, k + 1, n - k) if k < n else 1.0 for k, n in zip(g.k, g.n)]
    return g

MM = 1 / 25.4; LIM = 0.5
fig, axs = plt.subplots(3, 4, figsize=(190 * MM, 150 * MM), sharex=True, sharey=True)
fmt = FuncFormatter(lambda v, _: "0" if v == 0 else coma(v, 1))
ref = quintiles(P["R_shared_clasico"].values)
for a, (m, lab) in zip(axs.ravel(), PANELES):
    es_ref = m == "R_shared_clasico"; col = AZ if es_ref else VE
    g = quintiles(P[m].values)
    a.plot([0, LIM], [0, LIM], color=GR, lw=0.5, ls="--")
    if not es_ref:
        a.plot(ref.p, ref.obs, color=AZ, lw=0.9, ls=(0, (1.5, 1.2)), marker="o", ms=2, mfc="white", mew=0.6)
    a.errorbar(g.p, g.obs, yerr=[g.obs - g.lo, g.hi - g.obs], color=col, lw=1.3, marker="o", ms=3,
               elinewidth=0.7, capsize=1.5, capthick=0.7)
    a.set_title(lab, fontsize=7, color=NE, pad=3)
    r = T.loc[m]
    a.text(0.04, 0.97, f"Pendiente {coma(float(r['Pendiente calib.']))}\nEn conjunto {coma(float(r['Intercepto calib.']) + 0.0).replace('−0,00', '0,00')}",
           ha="left", va="top", transform=a.transAxes, color=SEC, linespacing=1.15)
    a.set_xlim(0, LIM); a.set_ylim(0, LIM); a.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5]); a.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
    a.xaxis.set_major_formatter(fmt); a.yaxis.set_major_formatter(fmt)
    a.set_aspect("equal"); a.tick_params(colors=SEC, labelcolor=NE); a.grid(color="#e6e6e6", lw=0.4)
for a in axs[-1]: a.set_xlabel("Probabilidad predicha")
for a in axs[:, 0]: a.set_ylabel("Proporción observada")
fig.tight_layout(pad=0.4, w_pad=0.6, h_pad=0.8)

PIE = ("Calibración de todos los modelos. Cada punto es un quintil de la probabilidad promediada por paciente en las 100 repeticiones "
       "de validación cruzada de 4 particiones (80 pacientes por quintil): en el eje horizontal, la probabilidad predicha media del "
       "quintil; en el vertical, la proporción observada de Cormack-Lehane ≥ III, con su intervalo de confianza al 95 % exacto de "
       "Clopper-Pearson. La línea discontinua gris es la calibración perfecta y la línea punteada azul, el random forest clásico publicado "
       "(referencia, último panel). La pendiente de calibración (ideal 1; < 1, predicciones demasiado extremas; > 1, demasiado moderadas) "
       "y la calibración en conjunto («En conjunto»; ideal 0; > 0, el modelo infraestima el riesgo global) son la media de las 100 repeticiones, calculadas "
       "sobre las probabilidades de cada repetición; por eso no tienen por qué coincidir con la forma de la curva por quintiles, que usa la "
       "probabilidad promediada y por tanto más suavizada. Modelo clásico: edad, Mallampati, distancia tiromentoniana > 6 cm y test de la mordida.")
(RES / "figura_articulo_calibracion_pie.txt").write_text(PIE + "\n")
for ext, kw in (("pdf", {}), ("eps", {}), ("png", {"dpi": 300})):
    fig.savefig(f"{OUT}.{ext}", facecolor="white", **kw)
fig.savefig(f"{OUT}_rgba.tiff", dpi=1000, facecolor="white")
from PIL import Image
Image.open(f"{OUT}_rgba.tiff").convert("RGB").save(f"{OUT}.tiff", compression="tiff_lzw", dpi=(1000, 1000))
Path(f"{OUT}_rgba.tiff").unlink()
print("ok", fig.get_size_inches() / MM)
