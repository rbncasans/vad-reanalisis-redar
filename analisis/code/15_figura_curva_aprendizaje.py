"""Figura 5 del artículo: curva de aprendizaje de los 4 modelos con hiperparámetros fijos, incluido el random forest
clásico publicado (referencia). Mismo estilo que las Figuras 1-4. Normas REDAR: 190 mm de ancho, Liberation Sans
(métrica de Arial) >= 7 pt, PDF/EPS con fuentes incrustadas y TIFF RGB a 1000 ppp.
(A) AUC-ROC media ± DE de las 50 repeticiones según el tamaño de entrenamiento.
(B) Diferencia pareada de AUC-ROC de cada modelo frente a la referencia (mismas submuestras y particiones):
    media e intervalo de percentiles 2,5-97,5 de las 50 repeticiones.
Lee results/curva_aprendizaje_por_repeticion.csv (06_learning_curve.py)."""
from pathlib import Path
import shutil
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).parent; RES = HERE.parent / "results"; FIG = HERE.parent / "figuras_articulo"
OUT = RES / "figura_articulo_curva_aprendizaje"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False})
AZ, VE, NA, MO, GR, NE, SEC = "#257de0", "#00a888", "#e07b25", "#7a4fb5", "#999999", "#000000", "#444444"
coma = lambda v, d=2: ("0" if v == 0 else f"{v:.{d}f}".replace(".", ",").replace("-", "−"))

RF = "RF clásico publicado (mtry=2)"
# (clave en el CSV, etiqueta, color, marcador, desplazamiento horizontal en pacientes)
MOD = [(RF, "RF clásico publicado (referencia; mtry = 2)", AZ, "o", -4.5),
       ("LR 4 variables clásicas", "Logística, 4 variables clásicas", VE, "s", -1.5),
       ("Ridge ordinal todas (α=30)", "Ordinal auxiliar, 11 predictores (α = 30)", MO, "^", 1.5),
       ("LR ridge todas (C=0,1)", "Logística ridge, 11 predictores (C = 0,1)", NA, "D", 4.5)]
d = pd.read_csv(RES / "curva_aprendizaje_por_repeticion.csv")
w = d.pivot_table(index=["n_entreno", "rep"], columns="modelo", values="auc")
N = sorted(d.n_entreno.unique()); EV = {n: e for n, e in zip(d.n_entreno, d.eventos_entreno)}
xt = [f"{n}\n({coma(EV[n], 1) if EV[n] % 1 else int(EV[n])})" for n in N]
xt = [t.replace(",0)", ")") for t in xt]

MM = 1 / 25.4
fig, (a, b) = plt.subplots(1, 2, figsize=(190 * MM, 80 * MM), gridspec_kw={"width_ratios": [1.15, 1]})
for k, lab, col, mk, dx in MOD:
    g = w[k].groupby("n_entreno"); m, s = g.mean(), g.std()
    ref = k == RF
    a.errorbar(np.array(N) + dx, m.values, yerr=s.values, color=col, lw=1.3 if not ref else 1.1,
               ls=(0, (1.5, 1.2)) if ref else "-", marker=mk, ms=3.2, mfc="white" if ref else col, mew=0.7,
               elinewidth=0.6, capsize=1.5, capthick=0.6, label=lab, zorder=3)
a.set_ylim(0.64, 0.80); a.set_yticks(np.arange(0.64, 0.801, 0.02))
a.set_ylabel("AUC-ROC (media ± DE, 50 repeticiones)")
h, l = a.get_legend_handles_labels()
a.legend(h[::-1], l[::-1], loc="lower right", frameon=False, handlelength=2.6, borderaxespad=0.2)
a.set_title("A. Discriminación según el tamaño de entrenamiento", loc="left", fontsize=7, fontweight="bold", color=NE, pad=4)

b.axhline(0, color=GR, lw=0.6, ls="--", zorder=1)
for k, lab, col, mk, dx in MOD[1:]:
    df = (w[k] - w[RF]).groupby("n_entreno")
    m, lo, hi = df.mean(), df.quantile(0.025), df.quantile(0.975)
    b.errorbar(np.array(N) + dx * 1.3, m.values, yerr=[m - lo, hi - m], color=col, lw=1.3, marker=mk, ms=3.2,
               mfc=col, mew=0.7, elinewidth=0.6, capsize=1.5, capthick=0.6, zorder=3)
b.set_ylim(-0.06, 0.12); b.set_yticks(np.arange(-0.06, 0.121, 0.02))
b.set_ylabel("ΔAUC-ROC frente a la referencia (media y P2,5-P97,5)")
b.set_title("B. Diferencia pareada frente al RF clásico publicado", loc="left", fontsize=7, fontweight="bold", color=NE, pad=4)

for ax in (a, b):
    ax.set_xlim(55, 320); ax.set_xticks(N, xt)
    ax.set_xlabel("Pacientes de entrenamiento (eventos)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: coma(round(v, 2))))
    ax.tick_params(colors=SEC, labelcolor=NE); ax.grid(axis="y", color="#e6e6e6", lw=0.4, zorder=0)
b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if abs(v) < 1e-9 else (("+" if v > 0 else "") + coma(round(v, 2)))))
fig.tight_layout(pad=0.4, w_pad=2.0)

PIE = ("Curva de aprendizaje. Con las particiones externas de las 50 primeras repeticiones de la validación cruzada de 4 particiones, "
       "cada modelo se entrenó con una submuestra estratificada del 25, 40, 55, 70, 85 o 100 % de los pacientes de entrenamiento "
       "(entre paréntesis, los eventos) y se evaluó siempre en la partición de evaluación completa. Todos los modelos se ajustaron "
       "con las mismas submuestras y con hiperparámetros fijos, sin bucle interno: el random forest clásico publicado con mtry = 2, "
       "el valor elegido en el modelo original; la regresión logística sin penalizar con las 4 variables clásicas; el modelo ordinal "
       "auxiliar con los 11 predictores (α = 30), y la regresión logística ridge con los 11 predictores (C = 0,1). "
       "(A) AUC-ROC de cada repetición, calculada con sus 400 predicciones fuera de partición (media ± desviación estándar de las 50 repeticiones). "
       "Es algo menor que la AUC-ROC de la probabilidad promediada de las figuras 1 y 2. "
       "(B) Diferencia pareada de AUC-ROC de cada modelo frente al random forest clásico publicado en las mismas submuestras "
       "(media e intervalo de los percentiles 2,5 y 97,5 de las 50 repeticiones). Los puntos se han desplazado ligeramente en "
       "horizontal para que no se solapen. Modelo clásico: edad, Mallampati, distancia tiromentoniana > 6 cm y test de la mordida.")
(RES / "figura_articulo_curva_aprendizaje_pie.txt").write_text(PIE + "\n")
for ext, kw in (("pdf", {}), ("eps", {}), ("png", {"dpi": 300})):
    fig.savefig(f"{OUT}.{ext}", facecolor="white", **kw)
fig.savefig(f"{OUT}_rgba.tiff", dpi=1000, facecolor="white")
from PIL import Image
Image.open(f"{OUT}_rgba.tiff").convert("RGB").save(f"{OUT}.tiff", compression="tiff_lzw", dpi=(1000, 1000))
Path(f"{OUT}_rgba.tiff").unlink()
if FIG.is_dir():  # carpeta de trabajo con las figuras finales (no está en el repositorio)
    for ext in ("pdf", "eps", "png", "tiff"):
        shutil.copy(f"{OUT}.{ext}", FIG / f"Figura5_curva_aprendizaje.{ext}")
    shutil.copy(RES / "figura_articulo_curva_aprendizaje_pie.txt", FIG / "Figura5_pie.txt")
print("ok", fig.get_size_inches() / MM)
