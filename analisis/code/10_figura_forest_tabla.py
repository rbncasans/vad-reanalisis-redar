"""Figura del artículo: tabla de resultados anidada (izquierda) + forest plot de ΔAUC (derecha).
Normas REDAR: 190 mm de ancho, fuente tipo Arial (Liberation Sans, métricamente idéntica) >= 7 pt,
PDF/EPS vectorial y TIFF a 1000 ppp. Lee results/tabla_resultados.csv (generado por 03_evaluate.py)."""
from pathlib import Path
import re
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent; RES = HERE.parent / "results"
OUT = RES / "figura_articulo_forest_tabla"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42})
T = pd.read_csv(RES / "tabla_resultados.csv").set_index("Modelo")

num = lambda s: [float(x) for x in re.findall(r"[+-]?\d+\.\d+", str(s))]
c = lambda v, d=2: f"{v:.{d}f}".replace(".", ",")
cs = lambda v, d=3: (("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.{d}f}").replace(".", ",")

GRUPOS = [
    ("Random forest del estudio original [1]", [
        ("R_shared_clasico", "Clásico (referencia)", True),
        ("R_shared_combinado", "Combinado (clásico + eco A+B+C)", True),
        ("R_shared_eco_abc", "Solo ecografía A+B+C", True),
        ("RF_clasico", "Clásico, mtry y umbral anidados", False)]),
    ("Modelos nuevos (validación anidada)", [
        ("LR_clasico", "Logística, 4 variables clásicas", False),
        ("ORD_clasico", "Ordinal auxiliar, 4 variables clásicas", False),
        ("EN_todas", "Elastic-net, 11 predictores", False),
        ("EN_splines", "Elastic-net con splines, 11 predictores", False),
        ("ORD_todas", "Ordinal auxiliar, 11 predictores", False),
        ("RF_todas", "Random forest, 11 predictores", False),
        ("GBM_todas", "Gradient boosting, 11 predictores", False),
        ("AUTO", "AUTO (elige el algoritmo)", False)]),
]
# columnas (fracción del ancho de la figura) y escala del forest
X = dict(mod=0.005, auc=0.35, sen=0.445, esp=0.49, pen=0.538, dauc=0.645, p=0.757)
F0, F1, LO, HI = 0.79, 0.985, -0.30, 0.20
fx = lambda v: F0 + (v - LO) / (HI - LO) * (F1 - F0)

rows = []
for g, items in GRUPOS:
    rows.append(("grupo", g))
    rows += [("modelo", it) for it in items]
n = len(rows) + 1.6
W = 190 / 25.4
fig = plt.figure(figsize=(W, 0.205 * n + 0.25))
ax = fig.add_axes([0, 0.0, 1, 1.0]); ax.set_xlim(0, 1); ax.set_ylim(n + 0.75, -1.2); ax.axis("off")
AZ, GR, NE, SEC = "#257de0", "#555555", "#000000", "#444444"

# cabecera
hdr = [("mod", "Modelo", "left"), ("auc", "AUC (IC 95 %)", "center"), ("sen", "Sens.", "center"), ("esp", "Esp.", "center"),
       ("pen", "Pendiente\ncalib.", "center"), ("dauc", "ΔAUC (IC 95 %)", "center"), ("p", "p", "center")]
for k, t, ha in hdr:
    ax.text(X[k], -0.55, t, ha=ha, va="center", fontweight="bold", color=NE, linespacing=0.95)
ax.text((F0 + F1) / 2, -0.55, "ΔAUC frente a la referencia", ha="center", va="center", fontweight="bold", color=NE)
ax.plot([0, 1], [0.0, 0.0], color=NE, lw=0.6)

for i, (kind, val) in enumerate(rows, start=1):
    y = i
    if kind == "grupo":
        ax.text(X["mod"], y, val, ha="left", va="center", fontweight="bold", color=NE, fontsize=7.5); continue
    key, lab, protA = val; r = T.loc[key]
    auc, lo, hi = [float(x) for x in re.findall(r"\d+\.\d+", r["AUC promediada [DeLong]"])]
    ax.text(X["mod"] + 0.012, y, lab, ha="left", va="center", color=NE)
    ax.text(X["auc"], y, f"{c(auc, 3)} ({c(lo, 3)}-{c(hi, 3)})", ha="center", va="center")
    if protA:
        se, es = num(r["Sens A"])[0], num(r["Esp A"])[0]; mk = "*"
    else:
        se, es = num(r["Sens B (honesta)"])[0], num(r["Esp B (honesta)"])[0]; mk = ""
    ax.text(X["sen"], y, c(se) + mk, ha="center", va="center"); ax.text(X["esp"], y, c(es) + mk, ha="center", va="center")
    ax.text(X["pen"], y, c(float(r["Pendiente calib."])), ha="center", va="center")
    if key == "R_shared_clasico":
        ax.text(X["dauc"], y, "Referencia", ha="center", va="center", color=SEC, style="italic")
        ax.plot(fx(0), y, marker="D", ms=3.5, color=GR, mec=GR)
        continue
    d, dl, dh = num(r["ΔAUC vs RF clásico [bootstrap]"])
    pv = float(r["p DeLong"])
    ax.text(X["dauc"], y, f"{cs(d)} ({cs(dl)} a {cs(dh)})", ha="center", va="center")
    ax.text(X["p"], y, c(pv, 3) if pv < 0.01 else c(pv), ha="center", va="center")
    ax.plot([fx(max(dl, LO)), fx(min(dh, HI))], [y, y], color=AZ, lw=1.1, solid_capstyle="butt")
    ax.plot(fx(d), y, marker="s", ms=3.6, color=AZ)

# eje del forest
yb = len(rows) + 0.75
ax.plot([F0, F1], [yb, yb], color=NE, lw=0.6)
ax.plot([fx(0), fx(0)], [0.3, yb], color=GR, lw=0.6, ls="--")
for t in (-0.3, -0.2, -0.1, 0.0, 0.1):
    ax.plot([fx(t), fx(t)], [yb, yb + 0.12], color=NE, lw=0.6)
    ax.text(fx(t), yb + 0.42, cs(t, 1) if t else "0", ha="center", va="center")
ax.text(fx(-0.01), yb + 1.0, "Mejor referencia", ha="right", va="center", color=GR)
ax.text(fx(0.01), yb + 1.0, "Mejor modelo", ha="left", va="center", color=GR)
ax.plot([0, F0 - 0.01], [yb, yb], color=NE, lw=0.6)

PIE = ("Discriminación, clasificación y calibración de los modelos, y diferencia de AUC frente al random forest clásico publicado. "
       "AUC: área bajo la curva ROC de la probabilidad promediada por paciente en 100 repeticiones de validación cruzada de 4 particiones, comunes a todos los modelos (IC 95 % de DeLong). "
       "Sens./Esp.: sensibilidad y especificidad con el umbral elegido en el bucle interno de la validación anidada (media de 100 repeticiones). "
       "* Umbral de Youden elegido sobre los mismos datos, como en el estudio original (estimación optimista). "
       "Pendiente de calibración: ideal 1; < 1, predicciones demasiado extremas; > 1, demasiado moderadas. "
       "ΔAUC: IC 95 % por bootstrap de pacientes (2000 réplicas); p: test de DeLong pareado. Modelo clásico: edad, Mallampati, distancia tiromentoniana > 6 cm y test de la mordida.")
(RES / "figura_articulo_forest_tabla_pie.txt").write_text(PIE + "\n")
for ext, kw in (("pdf", {}), ("eps", {}), ("png", {"dpi": 300})):
    fig.savefig(f"{OUT}.{ext}", facecolor="white", **kw)
fig.savefig(f"{OUT}_rgba.tiff", dpi=1000, facecolor="white")
from PIL import Image
im = Image.open(f"{OUT}_rgba.tiff").convert("RGB"); im.save(f"{OUT}.tiff", compression="tiff_lzw", dpi=(1000, 1000))
Path(f"{OUT}_rgba.tiff").unlink()
print("ok", fig.get_size_inches() * 25.4)
