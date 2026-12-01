"""Comparación de igual a igual en el punto de trabajo: especificidad de cada modelo
cuando se fija la MISMA sensibilidad que el artículo (0,84) y una más exigente (0,90),
sobre las probabilidades OOF promediadas. Bootstrap de pacientes (2000) para la diferencia
frente al RF clásico (réplica caret con las mismas particiones)."""
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent; RES = HERE.parent / "results"
d = pd.read_csv(HERE / "ecoaerea.csv"); y = (d.Cormack_3_o_Mayor == "Si").astype(int).values
P = pd.read_csv(RES / "pred_promediadas.csv")
REF = "R_shared_clasico"

def spec_at_sens(yv, p, s):
    pos = np.sort(p[yv == 1])[::-1]
    k = int(np.ceil(s * len(pos)))            # nº de positivos que hay que captar
    thr = pos[k - 1]
    return np.mean(p[yv == 0] < thr)

rng = np.random.default_rng(3); B = 2000
idx = [rng.integers(0, len(y), len(y)) for _ in range(B)]
rows = []
for s in (0.84, 0.90):
    ref = spec_at_sens(y, P[REF].values, s)
    ref_b = np.array([spec_at_sens(y[i], P[REF].values[i], s) for i in idx])
    for m in P.columns:
        if m.startswith("R_original"): continue
        e = spec_at_sens(y, P[m].values, s)
        eb = np.array([spec_at_sens(y[i], P[m].values[i], s) for i in idx])
        dd = eb - ref_b
        rows.append(dict(sens_fijada=s, modelo=m, especificidad=round(e, 3),
                         esp_IC=f"{np.percentile(eb,2.5):.2f}-{np.percentile(eb,97.5):.2f}",
                         dif_vs_RF=round(e - ref, 3), dif_IC=f"{np.percentile(dd,2.5):+.2f} a {np.percentile(dd,97.5):+.2f}"))
t = pd.DataFrame(rows); t.to_csv(RES / "especificidad_a_sensibilidad_fija.csv", index=False)
print(t.to_string(index=False))
