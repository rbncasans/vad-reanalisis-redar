"""Idea alternativa: aprovechar el Cormack ORDINAL (1-4) en vez del binario.
Hay 164 pacientes con Cormack >= 2 frente a 50 con >= 3: el grado completo contiene más
información sobre la 'dificultad' que la etiqueta binaria. Se entrena una regresión ridge
sobre el grado (puntuación continua de dificultad) y se transforma en P(Cormack >= III)
con una regresión logística sobre esa puntuación (ajustada solo en entrenamiento).
Se evalúa con exactamente la misma CV anidada (alpha tuneado dentro) y particiones que 02.
"""
import sys, time
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, LogisticRegression
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("nm", HERE / "02_nested_models.py")
nm = importlib.util.module_from_spec(spec); spec.loader.exec_module(nm)
GRADE = nm.d["Cormack"].astype(float).values

class GradeRidge(BaseEstimator, ClassifierMixin):
    """Ridge sobre el grado Cormack (recuperado por el índice de fila) + logística sobre la puntuación."""
    def __init__(self, cols=None, alpha=10.0):
        self.cols, self.alpha = cols, alpha
    def fit(self, X, y):
        Xs = X[self.cols]
        self.r_ = make_pipeline(StandardScaler(), Ridge(alpha=self.alpha)).fit(Xs, GRADE[X.index.values])
        s = self.r_.predict(Xs).reshape(-1, 1)
        self.l_ = LogisticRegression(penalty=None).fit(s, y)
        self.classes_ = np.array([0, 1]); return self
    def predict_proba(self, X):
        return self.l_.predict_proba(self.r_.predict(X[self.cols]).reshape(-1, 1))

nm.CANDIDATES = {
    "ORD_todas":   [GradeRidge(nm.ALL, a) for a in (1, 3, 10, 30, 100, 300)],
    "ORD_clasico": [GradeRidge(nm.CLASICO, a) for a in (1, 10, 100)],
}
nm.FEATS = {}

if __name__ == "__main__":
    fo = pd.read_csv(HERE / "folds.csv")
    jobs = [(r, f, g.row.values) for (r, f), g in fo.groupby(["rep", "fold"])]
    t0 = time.time()
    out = Parallel(n_jobs=4)(delayed(nm.one_split)(*j) for j in jobs)
    df = pd.DataFrame([x for o in out for x in o],
                      columns=["model", "rep", "fold", "row", "prob", "thr", "cfg", "family", "inner_auc"])
    df = df[df.model != "AUTO"]
    df.to_csv(HERE.parent / "results" / "oof_py_ord.csv", index=False)
    print(f"done in {time.time()-t0:.0f}s")
