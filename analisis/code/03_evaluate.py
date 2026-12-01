"""Evaluación y comparación de todos los modelos.

Dos protocolos de métricas:
 A) "Protocolo MLeval" (el del artículo): se promedia, para cada paciente, la probabilidad
    OOF de las 100 repeticiones; sobre esas 400 probabilidades se calcula AUC (IC DeLong) y
    se elige el umbral que maximiza Youden SOBRE LOS MISMOS DATOS -> sens/esp/VPP/VPN (IC Wilson).
    Sirve para comparar de igual a igual con la Tabla 2, pero sens/esp son optimistas.
 B) "Protocolo honesto": el umbral se fijó dentro de cada fold de entrenamiento (bucle interno)
    y se aplica al fold externo; métricas por repetición y promediadas. AUC por repetición.
Comparación pareada frente al RF clásico (réplica caret con las mismas particiones):
 DeLong pareado sobre probabilidades promediadas + bootstrap de pacientes (2000) de la ΔAUC
 + proporción de repeticiones en las que gana el modelo nuevo.
Calibración: intercepto (calibration-in-the-large) y pendiente por repetición, Brier.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss, average_precision_score
import statsmodels.api as sm

HERE = Path(__file__).parent
RES = HERE.parent / "results"
d = pd.read_csv(HERE / "ecoaerea.csv")
y = (d["Cormack_3_o_Mayor"] == "Si").astype(int).values
N = len(y)

# ---------- DeLong (Sun & Xu 2014) ----------
def _midrank(x):
    return stats.rankdata(x)
def delong(y, preds):
    preds = np.atleast_2d(preds)
    pos, neg = preds[:, y == 1], preds[:, y == 0]
    m, n = pos.shape[1], neg.shape[1]
    tx = np.array([_midrank(p) for p in pos]); ty = np.array([_midrank(p) for p in neg])
    tz = np.array([_midrank(p) for p in preds[:, np.r_[np.where(y == 1)[0], np.where(y == 0)[0]]]])
    auc = (tz[:, :m].sum(1) / m - (m + 1) / 2) / n
    v01 = (tz[:, :m] - tx) / n; v10 = 1 - (tz[:, m:] - ty) / m
    S = np.atleast_2d(np.cov(v01)) / m + np.atleast_2d(np.cov(v10)) / n
    return auc, S
def auc_ci(y, p):
    a, S = delong(y, p); se = np.sqrt(S[0, 0])
    return a[0], a[0] - 1.96 * se, a[0] + 1.96 * se
def delong_paired(y, p1, p2):
    a, S = delong(y, np.vstack([p1, p2]))
    var = S[0, 0] + S[1, 1] - 2 * S[0, 1]
    z = (a[0] - a[1]) / np.sqrt(var)
    return a[0] - a[1], 2 * stats.norm.sf(abs(z))

def wilson(k, n):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; z = 1.96; den = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return p, c - h, c + h

def cls_metrics(yv, pred):
    tp = int(((pred == 1) & (yv == 1)).sum()); fn = int(((pred == 0) & (yv == 1)).sum())
    tn = int(((pred == 0) & (yv == 0)).sum()); fp = int(((pred == 1) & (yv == 0)).sum())
    return dict(sens=wilson(tp, tp + fn), spec=wilson(tn, tn + fp), ppv=wilson(tp, tp + fp), npv=wilson(tn, tn + fn))

def calib(yv, p):
    lp = np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
    slope = sm.GLM(yv, sm.add_constant(lp), family=sm.families.Binomial()).fit().params[1]
    citl = sm.GLM(yv, np.ones((len(yv), 1)), family=sm.families.Binomial(), offset=lp).fit().params[0]
    return slope, citl

# ---------- carga de predicciones ----------
models = {}   # nombre -> DataFrame(rep,row,prob[,thr])
for f in sorted(RES.glob("oof_R_*.csv")):
    models["R_" + f.stem.replace("oof_R_", "")] = pd.read_csv(f)
py = pd.concat([pd.read_csv(f) for f in sorted(RES.glob("oof_py*.csv"))])
for m, g in py.groupby("model"):
    models[m] = g

def wide(df):
    return df.pivot_table(index="row", columns="rep", values="prob").reindex(range(N))

rows, extra = [], {}
REF = "R_shared_clasico"
ref_w = wide(models[REF]) if REF in models else None
for name, df in models.items():
    W = wide(df); pavg = W.mean(1).values
    a, lo, hi = auc_ci(y, pavg)
    thr = roc_curve(y, pavg)[2][np.argmax(np.subtract(*roc_curve(y, pavg)[1::-1]))]
    cm = cls_metrics(y, (pavg >= thr).astype(int))
    rep_auc = np.array([roc_auc_score(y, W[r].values) for r in W.columns])
    r = dict(modelo=name, AUC=a, AUC_lo=lo, AUC_hi=hi,
             sens_A=cm["sens"], spec_A=cm["spec"], ppv_A=cm["ppv"], npv_A=cm["npv"],
             AUC_rep_mean=rep_auc.mean(), AUC_rep_p2_5=np.percentile(rep_auc, 2.5), AUC_rep_p97_5=np.percentile(rep_auc, 97.5),
             AUPRC=average_precision_score(y, pavg))
    # calibración y Brier (por repetición)
    cal = np.array([calib(y, W[c].values) for c in W.columns])
    r["cal_slope"], r["cal_intercept"] = cal.mean(0)
    r["brier"] = np.mean([brier_score_loss(y, W[c].values) for c in W.columns])
    # protocolo honesto (umbral del bucle interno)
    if "thr" in df.columns:
        dd = df.assign(yv=y[df.row.values]); dd["pred"] = (dd.prob >= dd.thr).astype(int)
        per = []
        for _, g in dd.groupby("rep"):
            per.append(((g.pred & g.yv).sum() / g.yv.sum(), ((1 - g.pred) & (1 - g.yv)).sum() / (1 - g.yv).sum(),
                        (g.pred & g.yv).sum() / max(g.pred.sum(), 1), ((1 - g.pred) & (1 - g.yv)).sum() / max((1 - g.pred).sum(), 1)))
        per = np.array(per)
        for k, nm in enumerate(["sens_B", "spec_B", "ppv_B", "npv_B"]):
            r[nm] = (per[:, k].mean(), np.percentile(per[:, k], 2.5), np.percentile(per[:, k], 97.5))
    # comparación pareada con el RF clásico (mismas particiones)
    if ref_w is not None and name != REF and not name.startswith("R_original"):
        pref = ref_w.mean(1).values
        dlt, pval = delong_paired(y, pavg, pref)
        rng = np.random.default_rng(1); bs = []
        for _ in range(2000):
            i = rng.integers(0, N, N)
            if y[i].sum() in (0, N): continue
            bs.append(roc_auc_score(y[i], pavg[i]) - roc_auc_score(y[i], pref[i]))
        ref_rep = np.array([roc_auc_score(y, ref_w[c].values) for c in ref_w.columns])
        common = [c for c in W.columns if c in ref_w.columns]
        r.update(dAUC=dlt, dAUC_lo=np.percentile(bs, 2.5), dAUC_hi=np.percentile(bs, 97.5), p_delong=pval,
                 pct_rep_gana=np.mean(rep_auc[:len(common)] > ref_rep[:len(common)]))
    rows.append(r)
    extra[name] = pavg

tab = pd.DataFrame(rows)
for c in ["dAUC","dAUC_lo","dAUC_hi","p_delong","pct_rep_gana"]:
    if c not in tab: tab[c] = np.nan
for c in ["sens_B","spec_B","ppv_B","npv_B"]:
    if c not in tab: tab[c] = ""
tab.to_pickle(RES / "summary.pkl")
pd.DataFrame(extra).to_csv(RES / "pred_promediadas.csv", index=False)

def f3(t): return f"{t[0]:.2f} ({t[1]:.2f}-{t[2]:.2f})" if isinstance(t, tuple) else ""
out = pd.DataFrame({
    "Modelo": tab.modelo,
    "AUC promediada [DeLong]": [f"{a:.3f} ({l:.3f}-{h:.3f})" for a, l, h in zip(tab.AUC, tab.AUC_lo, tab.AUC_hi)],
    "AUC por repetición [P2.5-P97.5]": [f"{a:.3f} ({l:.3f}-{h:.3f})" for a, l, h in zip(tab.AUC_rep_mean, tab.AUC_rep_p2_5, tab.AUC_rep_p97_5)],
    "Sens A": tab.sens_A.map(f3), "Esp A": tab.spec_A.map(f3), "VPP A": tab.ppv_A.map(f3), "VPN A": tab.npv_A.map(f3),
    "Sens B (honesta)": tab.get("sens_B", pd.Series([""] * len(tab))).map(f3),
    "Esp B (honesta)": tab.get("spec_B", pd.Series([""] * len(tab))).map(f3),
    "VPP B": tab.get("ppv_B", pd.Series([""] * len(tab))).map(f3),
    "VPN B": tab.get("npv_B", pd.Series([""] * len(tab))).map(f3),
    "AUPRC": tab.AUPRC.round(3), "Brier": tab.brier.round(4),
    "Pendiente calib.": tab.cal_slope.round(2), "Intercepto calib.": tab.cal_intercept.round(2),
    "ΔAUC vs RF clásico [bootstrap]": [f"{a:+.3f} ({l:+.3f} a {h:+.3f})" if pd.notna(a) else "" for a, l, h in
                                       zip(tab.get("dAUC"), tab.get("dAUC_lo"), tab.get("dAUC_hi"))],
    "p DeLong": tab.get("p_delong").map(lambda v: f"{v:.3f}" if pd.notna(v) else ""),
    "% rep. gana": tab.get("pct_rep_gana").map(lambda v: f"{100*v:.0f}%" if pd.notna(v) else ""),
})
out.to_csv(RES / "tabla_resultados.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(out.to_string(index=False))
# selección de AUTO
if "AUTO" in models:
    print("\nFamilia elegida por AUTO en los 400 folds externos:\n", models["AUTO"].groupby(["rep", "fold"]).family.first().value_counts())
