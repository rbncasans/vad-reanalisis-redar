"""Figura 1 del artículo: curvas ROC con bandas de confianza al 95 % de todos los modelos frente al
random forest clásico publicado (12 paneles). Normas REDAR: 190 mm de ancho, Liberation Sans (métrica
de Arial) >= 7 pt, PDF/EPS con fuentes incrustadas y TIFF RGB a 1000 ppp. Las bandas se rasterizan a
1000 ppp dentro del PDF (300 ppp en el EPS) para conservar la transparencia; líneas y texto siguen siendo vectoriales.
Lee results/roc_bandas_ic95.csv (08_roc_bands.py) y results/tabla_resultados.csv (03_evaluate.py)."""
from pathlib import Path
import re
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).parent; RES = HERE.parent / "results"
OUT = RES / "figura_articulo_roc_bandas"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False})
AZ, VE, GR, NE, SEC = "#257de0", "#00a888", "#999999", "#000000", "#444444"
b = pd.read_csv(RES / "roc_bandas_ic95.csv")
T = pd.read_csv(RES / "tabla_resultados.csv").set_index("Modelo")
auc = lambda m: float(re.findall(r"\d+\.\d+", T.loc[m, "AUC promediada [DeLong]"])[0])
coma = lambda v, d=3: f"{v:.{d}f}".replace(".", ",")

PANELES = [("LR_clasico", "Logística, 4 variables clásicas"), ("EN_todas", "Elastic-net, 11 predictores"),
           ("ORD_todas", "Ordinal auxiliar, 11 predictores"), ("AUTO", "AUTO (elige el algoritmo)"),
           ("EN_splines", "Elastic-net con splines, 11 predictores"), ("ORD_clasico", "Ordinal auxiliar, 4 variables clásicas"),
           ("RF_clasico", "RF clásico, mtry y umbral anidados"), ("RF_todas", "Random forest, 11 predictores"),
           ("GBM_todas", "Gradient boosting, 11 predictores"), ("R_shared_combinado", "RF combinado (clásico + eco A+B+C)"),
           ("R_shared_eco_abc", "RF solo ecografía A+B+C"), ("R_shared_clasico", "RF clásico publicado (referencia)")]
ref = b[b.modelo == "R_shared_clasico"]
MM = 1 / 25.4
fig, axs = plt.subplots(3, 4, figsize=(190 * MM, 150 * MM), sharex=True, sharey=True)
fmt = FuncFormatter(lambda v, _: coma(v, 1) if v not in (0, 1) else f"{int(v)}")
for (i, a), (m, lab) in zip(enumerate(axs.ravel()), PANELES):
    g = b[b.modelo == m]; es_ref = m == "R_shared_clasico"
    a.plot([0, 1], [0, 1], color=GR, lw=0.5, ls="--")
    if not es_ref:
        a.fill_between(ref.fpr, ref.tpr_lo, ref.tpr_hi, color=AZ, alpha=0.13, lw=0, rasterized=True)
        a.plot(ref.fpr, ref.tpr, color=AZ, lw=0.9, ls=(0, (1.5, 1.2)))
    col = AZ if es_ref else VE
    a.fill_between(g.fpr, g.tpr_lo, g.tpr_hi, color=col, alpha=0.25, lw=0, rasterized=True)
    a.plot(g.fpr, g.tpr, color=col, lw=1.3)
    a.set_title(lab, fontsize=7, color=NE, pad=3)
    a.text(0.97, 0.05, f"AUC {coma(auc(m))}", ha="right", va="bottom", transform=a.transAxes, color=SEC)
    a.set_xlim(0, 1); a.set_ylim(0, 1.02); a.set_xticks([0, 0.5, 1]); a.set_yticks([0, 0.5, 1])
    a.xaxis.set_major_formatter(fmt); a.yaxis.set_major_formatter(fmt)
    a.set_aspect("equal"); a.tick_params(colors=SEC, labelcolor=NE)
    a.grid(color="#e6e6e6", lw=0.4)
for a in axs[-1]: a.set_xlabel("1 − especificidad")
for a in axs[:, 0]: a.set_ylabel("Sensibilidad")
fig.tight_layout(pad=0.4, w_pad=0.6, h_pad=0.8)

PIE = ("Curvas ROC de todos los modelos evaluados con las mismas 100 repeticiones de validación cruzada de 4 particiones "
       "(probabilidad promediada por paciente). Las bandas son intervalos de confianza al 95 % puntuales obtenidos por bootstrap "
       "de pacientes estratificado por clase (2000 réplicas, promediado vertical). En cada panel, la línea punteada azul y su banda "
       "corresponden al random forest clásico publicado (referencia, último panel). Las bandas se solapan con la de la referencia "
       "en todo su recorrido salvo en el modelo de solo ecografía (inferior entre 0,18 y 0,38 de 1 − especificidad) y en un tramo "
       "corto del random forest con 11 predictores (superior entre 0,66 y 0,70); al ser bandas puntuales, no equivalen a un contraste formal. Modelo clásico: edad, Mallampati, distancia tiromentoniana > 6 cm y test de la mordida.")
(RES / "figura_articulo_roc_bandas_pie.txt").write_text(PIE + "\n")
fig.savefig(f"{OUT}.pdf", facecolor="white", dpi=1000)
fig.savefig(f"{OUT}.eps", facecolor="white", dpi=300)   # EPS no comprime las bandas rasterizadas: 300 ppp para un tamaño razonable
fig.savefig(f"{OUT}.png", facecolor="white", dpi=300)
fig.savefig(f"{OUT}_rgba.tiff", dpi=1000, facecolor="white")
from PIL import Image
Image.open(f"{OUT}_rgba.tiff").convert("RGB").save(f"{OUT}.tiff", compression="tiff_lzw", dpi=(1000, 1000))
Path(f"{OUT}_rgba.tiff").unlink()
print("ok", fig.get_size_inches() / MM)
