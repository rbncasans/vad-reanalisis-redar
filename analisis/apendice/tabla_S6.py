import pandas as pd
import pathlib
d = pd.read_csv(pathlib.Path(__file__).resolve().parent.parent / "results" / "figura_articulo_literatura_datos.csv", dtype=str)
c = lambda v: f"{float(v):.3f}".rstrip("0").rstrip(",") if False else f"{float(v):.3f}".replace(".", ",")
def auc(r):
    nd = len(r["auc"].split(".")[1])
    f = lambda v: f"{float(v):.{nd}f}".replace(".", ",")
    return f"{f(r['auc'])} ({f(r['ic_inf'])}-{f(r['ic_sup'])})" + (" \\*" if r["ic_aproximado_hanley_mcneil"] == "sí" else "")
N = {  # observaciones; fuente: tablas de la revisión de la literatura (lectura de los artículos o de sus resúmenes)
 ("Madrid-Vázquez 2024", "RF clásico"): "Réplica exacta con el código y la semilla originales (protocolo A). El artículo eligió el umbral de Youden con los mismos datos y no evaluó la calibración",
 ("Madrid-Vázquez 2024", "RF clínico + eco"): "El artículo publicó 0,59 para este modelo por un error en el código (la fórmula omitía las variables clínicas); 0,756 es su AUC con la fórmula corregida",
 ("Madrid-Vázquez 2024", "RF solo eco"): "Es el AUC que el artículo atribuyó al modelo combinado",
 ("Este estudio", "Elastic net, 11 var."): "Validación cruzada anidada. ΔAUC frente al RF clásico +0,035; p 0,32",
 ("Este estudio", "Ordinal ridge, 11 var."): "Validación cruzada anidada. ΔAUC +0,031; p 0,38. Modelo añadido tras diseñar AUTO",
 ("Este estudio", "AUTO"): "Elige algoritmo e hiperparámetros dentro de la validación. ΔAUC +0,024; p 0,45",
 ("Wang B 2023", None): "Análisis secundario de una cohorte de 2014-2018 ya publicada; CV 5 × 5 repetida; sin modelo sin ecografía para comparar; sin calibración",
 ("Demir Şenoğlu 2025", None): "Partición 80/20, unos 12 eventos en test; SVM, RF y logística con AUC 0,83-0,85 (p 0,95); sin IC ni calibración",
 ("Sun 2026 (preprint)", None): "Sin revisión por pares. Resultado dominado por la ventilación con mascarilla difícil (62 eventos); 24 eventos en test; logística 0,771 y RF 0,777",
 ("Fu 2026", None): "Amplió la muestra tras un análisis intermedio con AUC < 0,75; test temporal de 151 pacientes; sin modelo solo clínico para comparar",
 ("Jin 2026", None): "Solo videolaringoscopia; la DTM sola da AUC 0,74; partición aleatoria 6:2:2",
 ("Wang B 2022", None): "AUC en la misma muestra con la que se construyó el nomograma",
 ("Xu 2022", None): "Diseño caso-cohorte; AUC en la misma muestra de desarrollo",
 ("Xia 2023", None): "Casos y controles (posible sesgo de espectro); la patología de la vía aérea es uno de los predictores",
 ("De Luis-Cabezón 2024", None): "12 eventos; AUC en la misma muestra de desarrollo",
 ("Martínez-García 2021", "Piel-epiglotis"): "16 eventos en 50 pacientes; Mallampati solo, AUC 0,78",
 ("Martínez-García 2021", "Piel-glotis"): "Misma muestra; medida al nivel de la glotis, la más cercana a las nuestras",
 ("Kim 2021", None): "AUPRC 0,32",
 ("Srivilaithon 2025", None): "Urgencias; logística 0,76 en el mismo conjunto de test",
 ("Jin 2023", None): "Casos y controles anidado; videolaringoscopia",
 ("Yamanaka 2022", None): "Urgencias; la escala LEMON da 0,62 en la misma muestra",
 ("Abosamak 2025", None): "13 estudios con y sin ecografía y definiciones distintas; protocolo no registrado; no incluye Madrid-Vázquez 2024",
 ("Soni 2025", "Piel-cuerdas"): "Solo 4 estudios, pequeños; Komatsu 2007 y Martínez-García 2021 no encuentran utilidad a medidas a este nivel",
 ("Soni 2025", "Piel-epiglotis"): "14 estudios observacionales",
}
def nota(r):
    for k in ((r.estudio, r.ecografia), (r.estudio, r.modelo), (r.estudio, None)):
        if k in N: return N[k]
    raise KeyError(r.estudio)
import html as H
e=H.escape
W=[13,7,9,8,10,10,8.5,11,23.5]
hd=["Estudio","Diseño","n / eventos (%)","Resultado","Ecografía","Modelo","Validación","AUC (IC 95%)","Observaciones"]
out=['<table class="s6">','<colgroup>'+''.join(f'<col style="width:{w}%">' for w in W)+'</colgroup>',
     '<thead><tr>'+''.join(f'<th>{e(h)}</th>' for h in hd)+'</tr></thead>','<tbody>']
for g, sub in d.groupby("grupo", sort=False):
    out.append(f'<tr class="grupo"><td colspan="9"><strong>{e(g)}</strong></td></tr>')
    for r in sub.itertuples():
        doi = f'<br><span class="doi">doi: {e(r.doi)}</span>' if isinstance(r.doi, str) and r.doi else ""
        a = auc(r._asdict()).replace(" \\*", "&nbsp;*")
        nc=lambda v: e(v).replace('n. c.','n.&nbsp;c.')
        cells=[e(r.estudio)+doi, nc(r.diseno), nc(r.n_eventos_pct), e(r.resultado), e(r.ecografia), e(r.modelo), e(r.validacion), a, e(nota(r))]
        out.append('<tr>'+''.join(f'<td>{c}</td>' for c in cells)+'</tr>')
out.append('</tbody></table>')
print("\n".join(out))
