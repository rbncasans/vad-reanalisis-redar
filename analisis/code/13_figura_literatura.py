# Figura 4 del artículo (REDAR): AUC publicadas en la literatura, con características de cada estudio.
# 190 mm de ancho (doble columna), Liberation Sans (métrica Arial) >= 7 pt, sin título en la imagen.
# Salidas en results/: PDF y EPS (fuentes incrustadas), TIFF 1000 ppp RGB, PNG y CSV con los datos y DOI de cada estudio.
# Los datos de cada estudio están escritos en el propio script (función add) y se exportan a figura_articulo_literatura_datos.csv.
import csv, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import blended_transform_factory

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / "results") + "/"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42})
MM = 1/25.4

from decimal import Decimal, ROUND_HALF_UP
def r2(x):  # redondeo a 2 decimales, mitad hacia arriba (0,715 -> 0,72)
    return str(Decimal(repr(round(x, 6))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def hanley(auc, npos, nneg):
    q1, q2 = auc/(2-auc), 2*auc**2/(1+auc)
    se = math.sqrt((auc*(1-auc) + (npos-1)*(q1-auc**2) + (nneg-1)*(q2-auc**2))/(npos*nneg))
    return max(0, auc-1.96*se), min(1, auc+1.96*se)

R = []
def add(g, est, dis, n, res, eco, mod, val, auc, lo=None, hi=None, approx=None, ours=False, doi=""):
    a = lo is None
    if a: lo, hi = hanley(auc, *approx)
    R.append(dict(g=g, est=est, dis=dis, n=n, res=res, eco=eco, mod=mod, val=val, auc=auc, lo=lo, hi=hi, aprox=a, ours=ours, doi=doi))

g = "Madrid-Vázquez 2024 (modelos publicados)"
d = "10.1016/j.redar.2023.12.002"
add(g, "Madrid-Vázquez 2024", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "—", "RF clásico", "CV", 0.751, 0.679, 0.824, ours=True, doi=d)
add(g, "Madrid-Vázquez 2024", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "Cuerdas (A, B, C)", "RF clínico + eco", "CV", 0.756, 0.691, 0.820, ours=True, doi=d)
add(g, "Madrid-Vázquez 2024", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "Cuerdas (A, B, C)", "RF solo eco", "CV", 0.587, 0.511, 0.663, ours=True, doi=d)
g = "Este estudio (re-análisis con validación cruzada anidada)"
add(g, "Este estudio", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "Cuerdas (A, B, C)", "Elastic net, 11 var.", "CV", 0.786, 0.728, 0.845, ours=True)
add(g, "Este estudio", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "Cuerdas (A, B, C)", "Ordinal ridge, 11 var.", "CV", 0.783, 0.722, 0.843, ours=True)
add(g, "Este estudio", "Prosp.", "400 / 50 (12,5)", "CL ≥ III", "Cuerdas (A, B, C)", "AUTO", "CV", 0.776, 0.715, 0.837, ours=True)
g = "Aprendizaje automático con ecografía"
add(g, "Wang B 2023", "Secund.", "3958 / 270 (6,8)", "CL ≥ III", "ATM, lengua", "RF", "CV", 0.903, 0.895, 0.911, doi="10.58888/2957-3912-2023-03-03")
add(g, "Demir Şenoğlu 2025", "Prosp.", "329 / 62 (18,8)", "Intub. difícil", "Hioides-tráquea, lengua", "SVM", "Test", 0.85, approx=(12, 54), doi="10.1186/s12871-025-03370-x")
add(g, "Sun 2026 (preprint)", "Prosp.", "1000 / 127 (12,7)", "VAD compuesta", "Epiglotis, lengua, DHM", "GAM", "Test", 0.802, approx=(24, 176), doi="10.21203/rs.3.rs-11402308/v1")
add(g, "Fu 2026", "n. c.", "903 / 189 (20,9)", "CL ≥ III", "Imagen, 4 planos", "CNN", "Test", 0.86, 0.79, 0.91, doi="10.1371/journal.pone.0342339")
add(g, "Jin 2026", "Prosp.", "1474 / 95 (6,4)", "CL ≥ III vídeo", "Imagen hioides, lengua", "CNN + LightGBM", "Test", 0.804, 0.71, 0.89, doi="10.1186/s12871-026-03948-z")
g = "Regresión con ecografía, sin aprendizaje automático"
add(g, "Wang B 2022", "Prosp.", "2254 / 142 (6,3)", "CL ≥ III", "ATM, lengua", "Nomograma", "Aparente", 0.933, 0.912, 0.954, doi="10.1186/s12871-022-01567-y")
add(g, "Xu 2022", "Caso-cohorte", "1000 / 51 (5,1)", "CL ≥ III", "DHM, lengua, ATM", "Logística", "Aparente", 0.84, 0.82, 0.87, doi="10.1186/s12871-022-01840-0")
add(g, "Xia 2023", "Casos-contr.", "456 / n. c.", "CL ≥ III vídeo", "Raíz lingual", "Nomograma", "Test", 0.956, 0.915, 0.997, doi="10.21037/qims-23-95")
add(g, "De Luis-Cabezón 2024", "Prosp.", "102 / 12 (11,8)", "CL ≥ III", "Tirohioidea, tiroides", "Puntuación", "Aparente", 0.84, 0.74, 0.95, doi="10.3389/fmed.2024.1334595")
add(g, "Martínez-García 2021", "Prosp.", "50 / 16 (32)", "CL ≥ III", "Piel-epiglotis", "Una medida", "Aparente", 0.79, 0.66, 0.92, doi="10.1007/s10877-020-00467-1")
add(g, "Martínez-García 2021", "Prosp.", "50 / 16 (32)", "CL ≥ III", "Piel-glotis", "Una medida", "Aparente", 0.47, 0.31, 0.64, doi="10.1007/s10877-020-00467-1")
g = "Sin ecografía"
add(g, "Kim 2021", "n. c.", "1677 / n. c.", "CL ≥ III", "—", "RF", "Test", 0.79, 0.72, 0.86, doi="10.1186/s12871-021-01343-4")
add(g, "Srivilaithon 2025", "Retrosp.", "4370 / n. c.", "CL ≥ III (urg.)", "—", "RF", "Test", 0.82, 0.78, 0.85, doi="10.1186/s12873-025-01185-0")
add(g, "Jin 2023", "Casos-contr.", "8375 / 699 (8,3)", "CL ≥ III vídeo", "—", "Nomograma", "Test", 0.829, 0.800, 0.857, doi="10.3389/fmed.2023.1197536")
add(g, "Yamanaka 2022", "Prosp.", "10741 / 543 (5,1)", "VAD (urg.)", "—", "Ensemble", "Test", 0.74, approx=(109, 2039), doi="10.2196/28366")
g = "Metaanálisis"
add(g, "Abosamak 2025", "Mixto", "47.044 / n. c. (13 est.)", "VAD (varias)", "Mixta", "RF agrupado", "Meta", 0.76, 0.67, 0.85, doi="10.1016/j.accpm.2025.101589")
add(g, "Abosamak 2025", "Mixto", "47.044 / n. c. (13 est.)", "VAD (varias)", "Mixta", "RL agrupada", "Meta", 0.77, 0.69, 0.86, doi="10.1016/j.accpm.2025.101589")
add(g, "Soni 2025", "Observ.", "854 / n. c. (4 est.)", "Lar. difícil", "Piel-cuerdas", "Una medida", "Meta", 0.87, 0.78, 0.89, doi="10.1111/anae.16751")
add(g, "Soni 2025", "Observ.", "2820 / n. c. (14 est.)", "Lar. difícil", "Piel-epiglotis", "Una medida", "Meta", 0.81, 0.69, 0.87, doi="10.1111/anae.16751")

with open(OUT + "figura_articulo_literatura_datos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["grupo", "estudio", "diseno", "n_eventos_pct", "resultado", "ecografia", "modelo", "validacion",
                "auc", "ic_inf", "ic_sup", "ic_aproximado_hanley_mcneil", "doi"])
    for r in R:
        w.writerow([r["g"], r["est"], r["dis"], r["n"], r["res"], r["eco"], r["mod"], r["val"], r["auc"],
                    round(r["lo"], 3), round(r["hi"], 3), "sí" if r["aprox"] else "no", r["doi"]])

COL = {"CV": "#257de0", "Test": "#00a888", "Aparente": "#f47230", "Meta": "#555555"}
MRK = {"CV": "o", "Test": "D", "Aparente": "s", "Meta": "^"}
TXT, TXT2 = "#000000", "#444444"

rows, last = [], None
for r in R:
    if r["g"] != last:
        rows.append(("H", r["g"])); last = r["g"]
    rows.append(("R", r))
n = len(rows)
row_mm, top_mm, bot_mm = 4.0, 8.0, 17.0
W, H = 190, n*row_mm + top_mm + bot_mm
fig = plt.figure(figsize=(W*MM, H*MM))
x0, x1 = 0.698, 0.858
ax = fig.add_axes([x0, bot_mm/H, x1-x0, n*row_mm/H])
ax.set_xlim(0.3, 1.0); ax.set_ylim(n-0.5, -0.5)
tr = blended_transform_factory(fig.transFigure, ax.transData)
def ft(x, y, s, **kw): ax.text(x, y, s, transform=tr, va="center", clip_on=False, **kw)

C = dict(est=0.010, dis=0.155, n=0.338, res=0.346, eco=0.447, mod=0.590)
ax.axvline(0.5, color="#999999", lw=0.6, ls=":", zorder=0)
ax.axvspan(0.679, 0.824, color="#e3eefc", lw=0, zorder=0)
ax.axvline(0.751, color="#7fb3ee", lw=0.6, ls="--", zorder=0)
for i, (k, r) in enumerate(rows):
    if k == "H":
        ft(0.004, i, r, fontweight="bold", color=TXT, fontsize=7.5); continue
    c = COL[r["val"]]
    ax.plot([r["lo"], r["hi"]], [i, i], color=c, lw=1.2, ls=(0, (2.5, 1.5)) if r["aprox"] else "-")
    ax.plot(r["auc"], i, marker=MRK[r["val"]], ms=4.2, color=c, mec="white", mew=0.6, zorder=3)
    wt = "bold" if r["ours"] else "normal"
    ft(C["est"], i, r["est"], color=TXT, fontweight=wt)
    ft(C["dis"], i, r["dis"], color=TXT2)
    ft(C["n"], i, r["n"], color=TXT2, ha="right")
    ft(C["res"], i, r["res"], color=TXT2)
    ft(C["eco"], i, r["eco"], color=TXT2)
    ft(C["mod"], i, r["mod"], color=TXT2)
    lab = f"{r2(r['auc'])} ({r2(r['lo'])}-{r2(r['hi'])})".replace(".", ",") + ("*" if r["aprox"] else "")
    ft(0.868, i, lab, color=TXT, fontweight=wt)
hy = -1.1
for x, t, ha in [(C["est"], "Estudio", "left"), (C["dis"], "Diseño", "left"), (C["n"], "n / eventos (%)", "right"),
                 (C["res"], "Resultado", "left"), (C["eco"], "Ecografía", "left"), (C["mod"], "Modelo", "left"),
                 (0.868, "AUC (IC 95%)", "left")]:
    ft(x, hy, t, fontweight="bold", color=TXT, ha=ha)
ax.set_yticks([])
for s in ("left", "right", "top"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_linewidth(0.6)
ax.tick_params(axis="x", width=0.6, length=2.5, pad=1.5)
ax.set_xticks([0.3, 0.5, 0.7, 0.9])
ax.set_xticks([0.4, 0.6, 0.8, 1.0], minor=True)
ax.tick_params(axis="x", which="minor", width=0.5, length=1.5)
ax.set_xticklabels([f"{v:.1f}".replace(".", ",") for v in ax.get_xticks()])
ax.set_xlabel("AUC", labelpad=1.5)
handles = [Line2D([0], [0], color=COL[k], marker=MRK[k], lw=1.2, ms=4.2, mec="white", mew=0.6, label=l) for k, l in
           [("CV", "Validación cruzada"), ("Test", "Test interno"), ("Aparente", "Aparente (misma muestra)"), ("Meta", "Metaanálisis")]]
handles.append(Line2D([0], [0], color="#555555", lw=1.2, ls=(0, (2.5, 1.5)), label="* IC aproximado (Hanley-McNeil)"))
from matplotlib.patches import Patch
handles.append(Patch(facecolor="#e3eefc", edgecolor="#7fb3ee", linestyle="--", linewidth=0.6, label="RF clásico publicado: AUC 0,75 e IC 95%"))
fig.legend(handles=handles, loc="lower left", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.004, 0.0),
           handlelength=2.2, columnspacing=1.5)
fig.savefig(OUT + "figura_articulo_literatura.pdf", facecolor="white")
fig.savefig(OUT + "figura_articulo_literatura.eps", facecolor="white")
fig.savefig(OUT + "figura_articulo_literatura.tif", dpi=1000, facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
from PIL import Image
Image.open(OUT + "figura_articulo_literatura.tif").convert("RGB").save(OUT + "figura_articulo_literatura.tif", dpi=(1000, 1000), compression="tiff_lzw")
fig.savefig(OUT + "figura_articulo_literatura.png", dpi=200, facecolor="white")
print(W, round(H, 1), "mm")
