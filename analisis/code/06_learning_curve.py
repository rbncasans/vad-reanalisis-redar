"""Curva de aprendizaje: ¿sigue subiendo la AUC al aumentar el tamaño de entrenamiento?
Mismas particiones externas (50 primeras repeticiones). En cada fold externo se submuestrea
(estratificado) una fracción del entrenamiento; el fold de test es siempre completo.
Modelos sin tuning (hiperparámetros fijos razonables) para aislar el efecto del tamaño.
El random forest clásico publicado (referencia) se ajusta en R con caret + randomForest, como en
01_replicate_caret.R, con mtry fijo = 2 (el que eligió caret en el modelo publicado), sobre EXACTAMENTE
las mismas submuestras que los demás modelos: este script las guarda en results/curva_aprendizaje_submuestras.csv
y llama a 06b_learning_curve_rf.R (requiere Rscript con caret y randomForest)."""
from pathlib import Path
import subprocess
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, importlib.util
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).parent; RES = HERE.parent / "results"
spec = importlib.util.spec_from_file_location("o", HERE / "04_ordinal_models.py")
o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
nm = o.nm; X, y = nm.X, nm.y
MODELS = {
    "LR 4 variables clásicas": (nm.CLASICO, make_pipeline(StandardScaler(), LogisticRegression(C=np.inf, max_iter=5000))),
    "LR ridge todas (C=0,1)": (nm.ALL, make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=5000))),
    "Ridge ordinal todas (α=30)": (nm.ALL, o.GradeRidge(nm.ALL, 30)),
}
RF = "RF clásico publicado (mtry=2)"
FRACS = (0.25, 0.4, 0.55, 0.7, 0.85, 1.0)
fo = pd.read_csv(HERE / "folds.csv"); rng = np.random.default_rng(7)
rows, subs = [], []
for frac in FRACS:
    for r in range(50):
        P = {k: np.zeros(len(y)) for k in MODELS}
        for f in range(4):
            te = fo[(fo.rep == r) & (fo.fold == f)].row.values
            tr = np.setdiff1d(np.arange(len(y)), te)
            sub = np.concatenate([rng.choice(tr[y[tr] == c], int(round(frac * (y[tr] == c).sum())), replace=False) for c in (0, 1)])
            subs += [(frac, r, f, "entreno", i) for i in sub] + [(frac, r, f, "test", i) for i in te]
            for k, (cols, est) in MODELS.items():
                Xtr = X.iloc[sub] if isinstance(est, o.GradeRidge) else X.iloc[sub][cols]
                Xte = X.iloc[te] if isinstance(est, o.GradeRidge) else X.iloc[te][cols]
                P[k][te] = clone(est).fit(Xtr, y[sub]).predict_proba(Xte)[:, 1]
        for k in MODELS:
            rows.append((frac, r, k, roc_auc_score(y, P[k])))

# Random forest clásico publicado, en R, sobre las mismas submuestras
pd.DataFrame(subs, columns=["fraccion", "rep", "fold", "conjunto", "row"]).to_csv(RES / "curva_aprendizaje_submuestras.csv", index=False)
subprocess.run(["Rscript", str(HERE / "06b_learning_curve_rf.R")], check=True)
rf = pd.read_csv(RES / "curva_aprendizaje_rf_oof.csv")
for (frac, r), g in rf.groupby(["fraccion", "rep"]):
    assert len(g) == len(y) and g.row.nunique() == len(y)
    rows.append((frac, r, RF, roc_auc_score(y[g.row.values], g.prob.values)))

df = pd.DataFrame(rows, columns=["fraccion", "rep", "modelo", "auc"])
df["n_entreno"] = (df.fraccion * 300).round().astype(int); df["eventos_entreno"] = (df.fraccion * 37.5).round(1)
df.to_csv(RES / "curva_aprendizaje_por_repeticion.csv", index=False)
orden = list(MODELS) + [RF]
s = (df.groupby(["modelo", "fraccion", "n_entreno", "eventos_entreno"]).auc.agg(["mean", "std"]).round(3).reset_index()
       .sort_values(["modelo", "fraccion"], key=lambda c: c.map(orden.index) if c.name == "modelo" else c))
s.to_csv(RES / "curva_aprendizaje.csv", index=False)
print(s.to_string(index=False))
