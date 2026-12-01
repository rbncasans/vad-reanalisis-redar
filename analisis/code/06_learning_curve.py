"""Curva de aprendizaje: ¿sigue subiendo la AUC al aumentar el tamaño de entrenamiento?
Mismas particiones externas (50 primeras repeticiones). En cada fold externo se submuestrea
(estratificado) una fracción del entrenamiento; el fold de test es siempre completo.
Modelos sin tuning (hiperparámetros fijos razonables) para aislar el efecto del tamaño."""
from pathlib import Path
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, importlib.util
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("o", HERE / "04_ordinal_models.py")
o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
nm = o.nm; X, y = nm.X, nm.y
MODELS = {
    "LR 4 variables clásicas": (nm.CLASICO, make_pipeline(StandardScaler(), LogisticRegression(C=np.inf, max_iter=5000))),
    "LR ridge todas (C=0,1)": (nm.ALL, make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=5000))),
    "Ridge ordinal todas (α=30)": (nm.ALL, o.GradeRidge(nm.ALL, 30)),
}
fo = pd.read_csv(HERE / "folds.csv"); rng = np.random.default_rng(7)
rows = []
for frac in (0.25, 0.4, 0.55, 0.7, 0.85, 1.0):
    for r in range(50):
        P = {k: np.zeros(len(y)) for k in MODELS}
        for f in range(4):
            te = fo[(fo.rep == r) & (fo.fold == f)].row.values
            tr = np.setdiff1d(np.arange(len(y)), te)
            sub = np.concatenate([rng.choice(tr[y[tr] == c], int(round(frac * (y[tr] == c).sum())), replace=False) for c in (0, 1)])
            for k, (cols, est) in MODELS.items():
                Xtr = X.iloc[sub] if isinstance(est, o.GradeRidge) else X.iloc[sub][cols]
                Xte = X.iloc[te] if isinstance(est, o.GradeRidge) else X.iloc[te][cols]
                P[k][te] = clone(est).fit(Xtr, y[sub]).predict_proba(Xte)[:, 1]
        for k in MODELS:
            rows.append((frac, round(frac * 300), round(frac * 37.5, 1), k, roc_auc_score(y, P[k])))
df = pd.DataFrame(rows, columns=["fraccion", "n_entreno", "eventos_entreno", "modelo", "auc"])
s = df.groupby(["modelo", "fraccion", "n_entreno", "eventos_entreno"]).auc.agg(["mean", "std"]).round(3).reset_index()
s.to_csv(HERE.parent / "results" / "curva_aprendizaje.csv", index=False)
print(s.to_string(index=False))
