"""Resumen gráfico (16:9) del reanálisis del modelo de laringoscopia difícil.
Una sola imagen con casi nada de texto: discriminación, ecografía, calibración, punto de corte y curva
de aprendizaje. Roboto. Mismos colores que las figuras del artículo (azul = RF publicado, verde = logística).
Lee results/tabla_resultados.csv, results/pred_promediadas.csv, results/curva_aprendizaje.csv y code/ecoaerea.csv."""
from pathlib import Path
import re
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).parent; BASE = HERE.parent; RES = BASE / "results"
OUT = HERE / "Resumen_grafico_VAD"
plt.rcParams.update({"font.family": "Roboto", "font.size": 10, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7,
                     "xtick.major.size": 3, "ytick.major.size": 0, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False,
                     "axes.edgecolor": "#888888", "xtick.color": "#888888", "xtick.labelcolor": "#444444",
                     "ytick.labelcolor": "#1a1a1a"})
AZ, VE, GR, GC, NE, SEC, LIN = "#257de0", "#00a888", "#6e6e6e", "#b5b5b5", "#1a1a1a", "#555555", "#e8e8e8"

T = pd.read_csv(RES / "tabla_resultados.csv").set_index("Modelo")
P = pd.read_csv(RES / "pred_promediadas.csv")
LC = pd.read_csv(RES / "curva_aprendizaje.csv")
y = (pd.read_csv(BASE / "code" / "ecoaerea.csv").Cormack_3_o_Mayor == "Si").astype(int).values
num = lambda s: [float(x) for x in re.findall(r"\d+\.\d+", str(s))]
c = lambda v, d=2: f"{v:.{d}f}".replace(".", ",")
fmt2 = FuncFormatter(lambda v, _: c(v, 2))

def auc(m):  # AUC promediada [DeLong]
    return num(T.loc[m, "AUC promediada [DeLong]"])

W, H = 13.333, 7.5
fig = plt.figure(figsize=(W, H))
txt = lambda x, y, s, **k: fig.text(x, y, s, **k)

# --- cabecera -----------------------------------------------------------------------------------------
L = 0.045
txt(L, 0.925, "¿Mejora el aprendizaje automático un modelo publicado de laringoscopia difícil?",
    fontsize=21, fontweight="medium", color=NE, va="center")
txt(L, 0.872, "400 pacientes  ·  50 con Cormack-Lehane ≥ III  ·  11 modelos frente al random forest publicado"
              "  ·  validación cruzada anidada (4 particiones × 100)", fontsize=11.5, color=SEC, va="center")
fig.add_artist(plt.Line2D([L, 1 - L], [0.835, 0.835], color=GC, lw=0.8))

def cabecera(x, y, etiqueta, mensaje):
    """Etiqueta del panel (gris) y, debajo, su mensaje (negro): lo que hay que llevarse."""
    txt(x, y, etiqueta, fontsize=11, color=SEC, va="bottom")
    txt(x, y - 0.012, mensaje, fontsize=13, fontweight="medium", color=NE, va="top")

def eje_x(a, lo, hi, ticks, lab, d=1):
    a.set_xlim(lo, hi); a.set_xticks(ticks); a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: c(v, d)))
    a.tick_params(axis="x", labelsize=9.5); a.grid(axis="x", color=LIN, lw=0.6, zorder=0)
    a.set_xlabel(lab, fontsize=9.5, color=SEC, labelpad=3)

def eje_y_visible(a):
    a.spines["left"].set_visible(True)
    a.tick_params(axis="y", length=3, labelsize=9.5, colors="#888888", labelcolor="#444444")

def filas(a, F, xval, ms=8, fs=11):
    for i, (m, lab, col) in enumerate(F):
        v, lo, hi = auc(m)
        a.plot([lo, hi], [i, i], color=col, lw=1.8, solid_capstyle="butt", zorder=2)
        a.plot(v, i, marker="D" if i == 0 else "o", ms=ms, color=col, mec="white", mew=1.2, zorder=3)
        a.text(xval, i, c(v), ha="left", va="center", fontsize=fs, color=col if col != GR else NE,
               fontweight="medium" if col != GR else "regular")
    a.set_yticks(range(len(F))); a.set_yticklabels([f[1] for f in F], fontsize=fs)
    for t, (_, _, col) in zip(a.get_yticklabels(), F):
        t.set_color(col if col != GR else NE)
    a.set_ylim(len(F) - 0.45, -0.55)

TOP, BOT = 0.79, 0.435          # altura de las etiquetas de fila
# --- 1. Discriminación ---------------------------------------------------------------------------------
FILAS = [("R_shared_clasico", "RF publicado (referencia)", AZ),
         ("LR_clasico", "Logística, 4 variables", VE),
         ("EN_todas", "Elastic-net, 11 variables", GR),
         ("ORD_todas", "Ordinal, 11 variables", GR),
         ("AUTO", "Selección automática", GR),
         ("GBM_todas", "Gradient boosting, 11 var.", GR),
         ("RF_todas", "Random forest, 11 var.", GR)]
cabecera(L, TOP, "Discriminación", "Ningún modelo supera al publicado")
txt(L, TOP - 0.052, "todas las diferencias con p > 0,30", fontsize=11, color=SEC, va="top")
a1 = fig.add_axes([0.215, 0.17, 0.215, 0.50])
ref = auc("R_shared_clasico")[0]
a1.axvline(ref, color=AZ, lw=0.9, ls=(0, (3, 2.5)), zorder=1)
filas(a1, FILAS, 0.905)
eje_x(a1, 0.60, 0.90, [0.6, 0.7, 0.8, 0.9], "AUC-ROC (IC 95%)")

# --- rejilla 2 × 2 -------------------------------------------------------------------------------------
X0, X1 = 0.51, 0.765; CH = 0.165; Y0, Y1 = TOP - 0.09 - CH, BOT - 0.09 - CH

# 2. Ecografía
cabecera(X0, TOP, "Ecografía cervical", "No añade a la exploración física")
a2 = fig.add_axes([X0 + 0.07, Y0, 0.135, CH])
EC = [("R_shared_clasico", "Exploración", AZ), ("R_original_combinado", "+ ecografía", GR),
      ("R_original_eco_abc", "Solo ecografía", GR)]
a2.axvline(ref, color=AZ, lw=0.9, ls=(0, (3, 2.5)), zorder=1)
filas(a2, EC, 0.915, ms=7.5, fs=10.5)
eje_x(a2, 0.5, 0.9, [0.5, 0.7, 0.9], "AUC-ROC (IC 95%)")

# 3. Calibración (quintiles, RF publicado vs. logística)
def quintiles(p):
    q = pd.qcut(pd.Series(p).rank(method="first"), 5, labels=False)
    return pd.DataFrame({"p": p, "y": y, "q": q}).groupby("q").agg(p=("p", "mean"), obs=("y", "mean"))
cabecera(X1, TOP, "Calibración (quintiles de riesgo)", "La logística estima mejor el riesgo")
a3 = fig.add_axes([X1 + 0.035, Y0, CH * H / W, CH]); eje_y_visible(a3)
a3.plot([0, 0.4], [0, 0.4], color=GC, lw=0.9, ls=(0, (3, 2.5)))
for m, col in [("R_shared_clasico", AZ), ("LR_clasico", VE)]:
    g = quintiles(P[m].values)
    a3.plot(g.p, g.obs, color=col, lw=1.8, marker="o", ms=5.5, mec="white", mew=0.9, zorder=3)
f1 = FuncFormatter(lambda v, _: "0" if v == 0 else c(v, 1))
a3.set_xlim(0, 0.4); a3.set_ylim(0, 0.4); a3.set_xticks([0, 0.2, 0.4]); a3.set_yticks([0, 0.2, 0.4])
a3.xaxis.set_major_formatter(f1); a3.yaxis.set_major_formatter(f1); a3.tick_params(axis="x", labelsize=9.5)
a3.grid(color=LIN, lw=0.6, zorder=0)
a3.set_xlabel("Predicho", fontsize=9.5, color=SEC, labelpad=3)
a3.set_ylabel("Observado", fontsize=9.5, color=SEC, labelpad=3)
pen = lambda m: c(float(T.loc[m, "Pendiente calib."]))
a3.text(1.08, 0.72, "RF", transform=a3.transAxes, color=AZ, fontsize=10.5, fontweight="medium", va="center")
a3.text(1.08, 0.60, f"pendiente {pen('R_shared_clasico')}", transform=a3.transAxes, color=AZ, fontsize=10, va="center")
a3.text(1.08, 0.36, "Logística", transform=a3.transAxes, color=VE, fontsize=10.5, fontweight="medium", va="center")
a3.text(1.08, 0.24, f"pendiente {pen('LR_clasico')}", transform=a3.transAxes, color=VE, fontsize=10, va="center")
a3.text(1.08, 0.04, "ideal 1", transform=a3.transAxes, color=SEC, fontsize=9.5, va="center")

# 4. Punto de corte (RF publicado: Youden sobre los mismos datos vs. umbral anidado)
cabecera(X0, BOT, "Punto de corte del RF publicado", "Detecta menos VAD de lo publicado")
a4 = fig.add_axes([X0 + 0.07, Y1, 0.135, CH * 0.62])
pub = {"Sensibilidad": 0.84, "Especificidad": 0.60}                     # publicadas (Madrid-Vázquez 2024)
ani = {"Sensibilidad": num(T.loc["RF_clasico", "Sens B (honesta)"])[0],
       "Especificidad": num(T.loc["RF_clasico", "Esp B (honesta)"])[0]}
for i, k in enumerate(pub):
    a4.plot([pub[k], ani[k]], [i, i], color=AZ, lw=1.4, alpha=0.4, solid_capstyle="butt")
    a4.plot(pub[k], i, marker="o", ms=8, mfc="white", mec=AZ, mew=1.5, zorder=3)
    a4.plot(ani[k], i, marker="o", ms=8, color=AZ, mec="white", mew=1.1, zorder=3)
a4.set_yticks([0, 1]); a4.set_yticklabels(list(pub), fontsize=10.5); a4.set_ylim(1.5, -0.5)
eje_x(a4, 0.5, 0.9, [0.5, 0.7, 0.9], "")
a4.text(pub["Sensibilidad"], -0.75, f"publicada\n{c(pub['Sensibilidad'])}", ha="center", va="bottom", fontsize=9.5,
        color=SEC, linespacing=1.15)
a4.text(ani["Sensibilidad"], -0.75, f"umbral anidado\n{c(ani['Sensibilidad'])}", ha="center", va="bottom",
        fontsize=9.5, color=AZ, linespacing=1.15)

# 5. Curva de aprendizaje
cabecera(X1, BOT, "Curva de aprendizaje", "El techo está en los predictores")
a5 = fig.add_axes([X1 + 0.035, Y1, 0.15, CH]); eje_y_visible(a5)
for m, col, lab, xy in [("LR ridge todas (C=0,1)", GR, "Ridge, 11 variables", (190, 0.779)),
                        ("LR 4 variables clásicas", VE, "Logística, 4 variables", (235, 0.7355))]:
    d = LC[LC.modelo == m]
    a5.plot(d.n_entreno, d["mean"], color=col, lw=1.8, marker="o", ms=4.5, mec="white", mew=0.8, zorder=3)
    a5.text(*xy, lab, color=col if col != GR else NE, fontsize=9.5, va="center", ha="center")
a5.set_xlim(60, 310); a5.set_ylim(0.70, 0.80); a5.set_xticks([75, 150, 225, 300]); a5.set_yticks([0.70, 0.75, 0.80])
a5.yaxis.set_major_formatter(fmt2); a5.tick_params(axis="x", labelsize=9.5); a5.grid(color=LIN, lw=0.6, zorder=0)
a5.set_xlabel("Pacientes de entrenamiento", fontsize=9.5, color=SEC, labelpad=3)
a5.set_ylabel("AUC-ROC", fontsize=9.5, color=SEC, labelpad=3)

# --- conclusión y pie ----------------------------------------------------------------------------------
fig.add_artist(plt.Line2D([L, 1 - L], [0.075, 0.075], color=GC, lw=0.8))
txt(L, 0.04, "RF: random forest; VAD: vía aérea difícil. AUC-ROC con IC 95% de DeLong; probabilidades promediadas en "
             "100 repeticiones. Modelo publicado: Madrid-Vázquez et al. Rev Esp Anestesiol Reanim. 2024.",
    fontsize=8.5, color=SEC, va="center")

for ext, kw in [("png", dict(dpi=300)), ("pdf", {})]:
    fig.savefig(f"{OUT}.{ext}", facecolor="white", **kw)
print("ok")
