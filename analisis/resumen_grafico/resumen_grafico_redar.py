"""Resumen gráfico en el formato de REDAR (graphical abstract: mínimo 1328 × 531 px, ≈2,5:1; legible a 13 × 5 cm).
Misma información que resumen_grafico.py (16:9), con los 5 paneles en una fila.
Versión 16:9: del reanálisis del modelo de laringoscopia difícil.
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
OUT = HERE / "Resumen_grafico_VAD_REDAR"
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


W, H = 13.28, 5.31                      # 1328 × 531 px a 100 ppp; se exporta a 300 ppp (3984 × 1593)
fig = plt.figure(figsize=(W, H))
txt = lambda x, y, s, **k: fig.text(x, y, s, **k)
L = 0.03
txt(L, 0.915, "¿Mejora el aprendizaje automático un modelo publicado de laringoscopia difícil?",
    fontsize=18, fontweight="medium", color=NE, va="center")
txt(L, 0.845, "400 pacientes  ·  50 con Cormack-Lehane ≥ III  ·  11 modelos frente al random forest publicado"
              "  ·  validación cruzada anidada (4 particiones × 100)", fontsize=10.5, color=SEC, va="center")
fig.add_artist(plt.Line2D([L, 1 - L], [0.795, 0.795], color=GC, lw=0.8))

YL, YB, YH = 0.735, 0.19, 0.355         # etiqueta de panel, base y altura de los gráficos
def cabecera(x, etiqueta, mensaje):
    txt(x, YL, etiqueta, fontsize=10, color=SEC, va="bottom")
    txt(x, YL - 0.012, mensaje, fontsize=12, fontweight="medium", color=NE, va="top", linespacing=1.2)

def eje_x(a, lo, hi, ticks, lab, d=1):
    a.set_xlim(lo, hi); a.set_xticks(ticks); a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: c(v, d)))
    a.tick_params(axis="x", labelsize=9); a.grid(axis="x", color=LIN, lw=0.6, zorder=0)
    a.set_xlabel(lab, fontsize=9, color=SEC, labelpad=3)

def eje_y_visible(a):
    a.spines["left"].set_visible(True)
    a.tick_params(axis="y", length=3, labelsize=9, colors="#888888", labelcolor="#444444")

def filas(a, F, xval, ms=7, fs=10):
    for i, (m, lab, col) in enumerate(F):
        v, lo, hi = auc(m)
        a.plot([lo, hi], [i, i], color=col, lw=1.6, solid_capstyle="butt", zorder=2)
        a.plot(v, i, marker="D" if i == 0 else "o", ms=ms, color=col, mec="white", mew=1.1, zorder=3)
        a.text(xval, i, c(v), ha="left", va="center", fontsize=fs, color=col if col != GR else NE,
               fontweight="medium" if col != GR else "regular")
    a.set_yticks(range(len(F))); a.set_yticklabels([f[1] for f in F], fontsize=fs)
    for t, (_, _, col) in zip(a.get_yticklabels(), F):
        t.set_color(col if col != GR else NE)
    a.set_ylim(len(F) - 0.45, -0.55)

C = [0.03, 0.30, 0.49, 0.685, 0.84]     # inicio de cada columna
ref = auc("R_shared_clasico")[0]

# 1. Discriminación
FILAS = [("R_shared_clasico", "RF publicado", AZ), ("LR_clasico", "Logística, 4 var.", VE),
         ("EN_todas", "Elastic-net, 11 var.", GR), ("ORD_todas", "Ordinal, 11 var.", GR),
         ("AUTO", "Selección automática", GR), ("GBM_todas", "Boosting, 11 var.", GR),
         ("RF_todas", "RF, 11 var.", GR)]
cabecera(C[0], "Discriminación (todas las diferencias, p > 0,30)", "Ningún modelo supera al publicado")
a1 = fig.add_axes([C[0] + 0.105, YB, 0.115, YH + 0.04])
a1.axvline(ref, color=AZ, lw=0.9, ls=(0, (3, 2.5)), zorder=1)
filas(a1, FILAS, 0.91)
eje_x(a1, 0.60, 0.90, [0.6, 0.7, 0.8, 0.9], "AUC-ROC (IC 95%)")

# 2. Ecografía
cabecera(C[1], "Ecografía cervical", "No añade a la\nexploración física")
a2 = fig.add_axes([C[1] + 0.06, YB, 0.085, YH - 0.03])
EC = [("R_shared_clasico", "Clínico", AZ), ("R_original_combinado", "+ eco", GR), ("R_original_eco_abc", "Solo eco", GR)]
a2.axvline(ref, color=AZ, lw=0.9, ls=(0, (3, 2.5)), zorder=1)
filas(a2, EC, 0.915)
eje_x(a2, 0.5, 0.9, [0.5, 0.7, 0.9], "AUC-ROC (IC 95%)")

# 3. Calibración
def quintiles(p):
    q = pd.qcut(pd.Series(p).rank(method="first"), 5, labels=False)
    return pd.DataFrame({"p": p, "y": y, "q": q}).groupby("q").agg(p=("p", "mean"), obs=("y", "mean"))
cabecera(C[2], "Calibración (quintiles)", "La logística estima\nmejor el riesgo")
a3 = fig.add_axes([C[2] + 0.035, YB, (YH - 0.03) * H / W, YH - 0.03]); eje_y_visible(a3)
a3.plot([0, 0.4], [0, 0.4], color=GC, lw=0.9, ls=(0, (3, 2.5)))
for m, col in [("R_shared_clasico", AZ), ("LR_clasico", VE)]:
    g = quintiles(P[m].values)
    a3.plot(g.p, g.obs, color=col, lw=1.6, marker="o", ms=5, mec="white", mew=0.8, zorder=3)
f1 = FuncFormatter(lambda v, _: "0" if v == 0 else c(v, 1))
a3.set_xlim(0, 0.4); a3.set_ylim(0, 0.4); a3.set_xticks([0, 0.2, 0.4]); a3.set_yticks([0, 0.2, 0.4])
a3.xaxis.set_major_formatter(f1); a3.yaxis.set_major_formatter(f1); a3.tick_params(axis="x", labelsize=9)
a3.grid(color=LIN, lw=0.6, zorder=0)
a3.set_xlabel("Predicho", fontsize=9, color=SEC, labelpad=3); a3.set_ylabel("Observado", fontsize=9, color=SEC, labelpad=2)
pen = lambda m: c(float(T.loc[m, "Pendiente calib."]))
a3.text(0.02, 0.385, f"RF: pendiente {pen('R_shared_clasico')}", color=AZ, fontsize=9, va="top", ha="left")
a3.text(0.39, 0.035, f"Logística: pendiente {pen('LR_clasico')}", color=VE, fontsize=9, va="bottom", ha="right")

# 4. Punto de corte
cabecera(C[3], "Punto de corte del RF", "Detecta menos VAD\nde lo publicado")
a4 = fig.add_axes([C[3] + 0.045, YB, 0.095, YH - 0.12])
pub = {"Sens.": 0.84, "Esp.": 0.60}                                     # publicadas (Madrid-Vázquez 2024)
ani = {"Sens.": num(T.loc["RF_clasico", "Sens B (honesta)"])[0], "Esp.": num(T.loc["RF_clasico", "Esp B (honesta)"])[0]}
for i, k in enumerate(pub):
    a4.plot([pub[k], ani[k]], [i, i], color=AZ, lw=1.3, alpha=0.4, solid_capstyle="butt")
    a4.plot(pub[k], i, marker="o", ms=7, mfc="white", mec=AZ, mew=1.4, zorder=3)
    a4.plot(ani[k], i, marker="o", ms=7, color=AZ, mec="white", mew=1.0, zorder=3)
a4.set_yticks([0, 1]); a4.set_yticklabels(list(pub), fontsize=10); a4.set_ylim(1.6, -0.6)
eje_x(a4, 0.5, 0.9, [0.5, 0.7, 0.9], "")
a4.text(pub["Sens."], -0.95, f"publicada\n{c(pub['Sens.'])}", ha="center", va="bottom", fontsize=9, color=SEC, linespacing=1.15)
a4.text(ani["Sens."], -0.95, f"anidada\n{c(ani['Sens.'])}", ha="center", va="bottom", fontsize=9, color=AZ, linespacing=1.15)

# 5. Curva de aprendizaje
cabecera(C[4], "Curva de aprendizaje", "El techo está en\nlos predictores")
a5 = fig.add_axes([C[4] + 0.035, YB, 0.095, YH - 0.03]); eje_y_visible(a5)
for m, col, lab, xy in [("LR ridge todas (C=0,1)", GR, "Ridge, 11 var.", (190, 0.781)),
                        ("LR 4 variables clásicas", VE, "Logística, 4 var.", (215, 0.734))]:
    d = LC[LC.modelo == m]
    a5.plot(d.n_entreno, d["mean"], color=col, lw=1.6, marker="o", ms=4, mec="white", mew=0.7, zorder=3)
    a5.text(*xy, lab, color=col if col != GR else NE, fontsize=9, va="center", ha="center")
a5.set_xlim(60, 310); a5.set_ylim(0.70, 0.80); a5.set_xticks([75, 300]); a5.set_yticks([0.70, 0.75, 0.80])
a5.yaxis.set_major_formatter(fmt2); a5.tick_params(axis="x", labelsize=9); a5.grid(color=LIN, lw=0.6, zorder=0)
a5.set_xlabel("Pacientes de entrenamiento", fontsize=9, color=SEC, labelpad=3)

fig.add_artist(plt.Line2D([L, 1 - L], [0.085, 0.085], color=GC, lw=0.8))
txt(L, 0.045, "RF: random forest; VAD: vía aérea difícil. AUC-ROC con IC 95% de DeLong; probabilidades promediadas en "
              "100 repeticiones; curva de aprendizaje: AUC-ROC. Modelo publicado: Madrid-Vázquez et al. Rev Esp Anestesiol Reanim. 2024.",
    fontsize=8, color=SEC, va="center")

for ext, kw in [("png", dict(dpi=300)), ("pdf", {}), ("tiff", dict(dpi=300, pil_kwargs={"compression": "tiff_lzw"}))]:
    fig.savefig(f"{OUT}.{ext}", facecolor="white", **kw)
from PIL import Image                     # TIFF en RGB (sin canal alfa), LZW, 300 ppp
Image.open(f"{OUT}.tiff").convert("RGB").save(f"{OUT}.tiff", compression="tiff_lzw", dpi=(300, 300))
print("ok")
