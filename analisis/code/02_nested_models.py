"""Validación cruzada ANIDADA de modelos candidatos, sobre las mismas 100x4 particiones
externas que la réplica en R (folds.csv).

Para cada partición externa (rep, fold):
  * Bucle interno: CV estratificada 5-fold x 2 SOLO sobre la parte de entrenamiento.
    Se evalúa cada combinación (modelo, hiperparámetros) por AUC interna.
  * Para cada familia se elige su mejor configuración interna; además el pipeline
    "AUTO" elige la mejor configuración entre TODAS las familias (selección de
    algoritmo también dentro de la CV -> sin sesgo de 'quedarse con el ganador').
  * El umbral de clasificación se elige (índice de Youden) sobre las predicciones OOF
    internas de la configuración elegida, y se aplica al fold externo.
  * Se reajusta la configuración elegida en toda la parte de entrenamiento y se predice
    el fold externo (pacientes nunca vistos ni para entrenar, ni para tunear, ni para el umbral).
Salida: results/oof_py.csv con prob y umbral por (modelo, rep, fila).
"""
import warnings, itertools, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, SplineTransformer, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, roc_curve

warnings.filterwarnings("ignore")
import os; os.environ["PYTHONWARNINGS"] = "ignore"  # también en los procesos hijos de joblib
HERE = Path(__file__).parent
OUT = HERE.parent / "results"

# ---------------- datos ----------------
d = pd.read_csv(HERE / "ecoaerea.csv")
y = (d["Cormack_3_o_Mayor"] == "Si").astype(int).values
X = pd.DataFrame({
    "Edad": d.Edad, "Sexo": (d.Sexo == "Varon").astype(int), "BMI": d.BMI,
    "SAOS": (d.SAOS == "Si").astype(int), "Mallampati": d.Mallampati,
    "DTM6CM": (d.DTM6CM.str.strip() == "Si").astype(int),   # corrige el nivel "Si " duplicado
    "Circunferencia": d.Circunferencia,
    "Mordida": d.Mordida.map({"I": 1, "II": 2, "III": 3}),
    "ECO_a": d.ECO_a_mm, "ECO_b": d.ECO_b_mm, "ECO_c": d.ECO_c_mm,
})
CLASICO = ["Edad", "Mallampati", "DTM6CM", "Mordida"]
ALL = list(X.columns)
CONT = ["Edad", "BMI", "Circunferencia", "ECO_a", "ECO_b", "ECO_c"]
BIN_ORD = [c for c in ALL if c not in CONT]

def lr(C=None, l1_ratio=0.0):
    if C is None:
        return LogisticRegression(penalty=None, max_iter=5000)
    return LogisticRegression(penalty="elasticnet", solver="saga", C=C, l1_ratio=l1_ratio, max_iter=20000)

def sel(cols):  # selecciona columnas y estandariza
    return ColumnTransformer([("s", StandardScaler(), cols)])

CANDIDATES = {
    # Réplica en Python del RF "clásico" (one-hot como caret), mtry tuneado DENTRO
    "RF_clasico": [make_pipeline(ColumnTransformer([("oh", OneHotEncoder(handle_unknown="ignore"), ["Mallampati", "DTM6CM", "Mordida"]),
                                                    ("n", "passthrough", ["Edad"])]),
                                 RandomForestClassifier(n_estimators=300, max_features=m, random_state=0))
                   for m in (1, 2, 4)],
    # Regresión logística sin penalizar con las MISMAS 4 variables del modelo clásico (sin tuning)
    "LR_clasico": [make_pipeline(sel(CLASICO), lr())],
    # Elastic-net con todas las variables: selección de variables embebida (L1) dentro de la CV
    "EN_todas": [make_pipeline(sel(ALL), lr(C, a)) for C in (0.01, 0.03, 0.1, 0.3, 1, 3) for a in (0.0, 0.5, 1.0)],
    # Elastic-net con splines cúbicos (3 nodos) en las continuas: no linealidad
    "EN_splines": [make_pipeline(ColumnTransformer([("sp", make_pipeline(StandardScaler(), SplineTransformer(n_knots=3, degree=3)), CONT),
                                                    ("o", StandardScaler(), BIN_ORD)]), lr(C, a))
                   for C in (0.01, 0.03, 0.1, 0.3, 1) for a in (0.0, 1.0)],
    # Random forest con todas las variables
    "RF_todas": [RandomForestClassifier(n_estimators=300, max_features=m, min_samples_leaf=l, random_state=0)
                 for m in (2, 4) for l in (1, 5, 15)],
    # Gradient boosting (árboles poco profundos, fuerte regularización)
    "GBM_todas": [HistGradientBoostingClassifier(learning_rate=0.05, max_depth=dp, max_iter=it, min_samples_leaf=10,
                                                 l2_regularization=1.0, random_state=0)
                  for dp in (1, 2) for it in (50, 150)],
}
FEATS = {"RF_todas": ALL, "GBM_todas": ALL}   # el resto selecciona columnas en su pipeline

def Xf(name, idx):
    return X.iloc[idx][FEATS[name]] if name in FEATS else X.iloc[idx]

def youden(yv, p):
    fpr, tpr, thr = roc_curve(yv, p)
    j = np.argmax(tpr - fpr)
    return thr[j]

def one_split(rep, fold, te):
    tr = np.setdiff1d(np.arange(len(y)), te)
    ytr = y[tr]
    inner = []
    for ir in range(2):
        inner += list(StratifiedKFold(5, shuffle=True, random_state=10_000 * rep + 100 * fold + ir).split(tr, ytr))
    res, best_inner = [], {}
    for name, cfgs in CANDIDATES.items():
        best = None
        for k, est in enumerate(cfgs):
            oof = np.zeros((2, len(tr)))
            for j, (a, b) in enumerate(inner):
                m = clone(est).fit(Xf(name, tr[a]), ytr[a])
                oof[j // 5, b] = m.predict_proba(Xf(name, tr[b]))[:, 1]
            auc = np.mean([roc_auc_score(ytr, oof[r]) for r in range(2)])
            if best is None or auc > best[0]:
                best = (auc, k, oof.mean(0))
        best_inner[name] = best
    best_inner["AUTO"] = max(best_inner.values(), key=lambda b: b[0])
    auto_family = max(CANDIDATES, key=lambda n: best_inner[n][0])
    for name in list(CANDIDATES) + ["AUTO"]:
        fam = auto_family if name == "AUTO" else name
        auc_in, k, oof_in = best_inner[name]
        thr = youden(ytr, oof_in)
        m = clone(CANDIDATES[fam][k]).fit(Xf(fam, tr), ytr)
        p = m.predict_proba(Xf(fam, te))[:, 1]
        for i, pi in zip(te, p):
            res.append((name, rep, fold, i, pi, thr, k, fam, auc_in))
    return res

if __name__ == "__main__":
    # Se procesa por bloques de 10 repeticiones y se guarda cada bloque (reanudable).
    fo = pd.read_csv(HERE / "folds.csv")
    n_rep = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    part = OUT / "parts"; part.mkdir(exist_ok=True)
    cols = ["model", "rep", "fold", "row", "prob", "thr", "cfg", "family", "inner_auc"]
    t0 = time.time()
    for b in range(0, n_rep, 10):
        f = part / f"oof_py_{b:03d}.csv"
        if f.exists():
            continue
        sub = fo[(fo.rep >= b) & (fo.rep < min(b + 10, n_rep))]
        jobs = [(r, k, g.row.values) for (r, k), g in sub.groupby(["rep", "fold"])]
        out = Parallel(n_jobs=4)(delayed(one_split)(*j) for j in jobs)
        pd.DataFrame([x for o in out for x in o], columns=cols).to_csv(f, index=False)
        print(f"bloque {b} listo ({time.time()-t0:.0f}s)", flush=True)
    pd.concat([pd.read_csv(f) for f in sorted(part.glob("oof_py_*.csv"))]).to_csv(OUT / "oof_py.csv", index=False)
    print(f"done in {time.time()-t0:.0f}s")
