# Re-análisis del modelo predictivo de vía aérea difícil (Cormack ≥ III)

Requisitos: Python ≥ 3.10 (pandas, numpy, scikit-learn, scipy, statsmodels, joblib, matplotlib) y R ≥ 4 (caret, randomForest).

Orden de ejecución (desde `code/`):

1. `python3 00_folds.py`: 100 × 4 particiones estratificadas compartidas (`folds.csv`).
2. `Rscript 01_replicate_caret.R`: réplica del RF de caret (semilla original y particiones compartidas), unos 8 min.
3. `python3 02_nested_models.py`: CV anidada de todos los candidatos y de AUTO, unos 40 min con 4 núcleos. Se puede reanudar por bloques.
4. `python3 04_ordinal_models.py`: modelos con Cormack ordinal como señal de entrenamiento, unos 2 min.
5. `python3 03_evaluate.py`: tabla de resultados (`results/tabla_resultados.csv`).
6. `python3 05_figures.py`: curvas ROC y de calibración.
7. `python3 06_learning_curve.py`: curva de aprendizaje (llama a `06b_learning_curve_rf.R` para el random forest clásico; necesita R con caret y randomForest).
8. `python3 07_matched_operating_point.py`: especificidad a sensibilidad fija.
9. `python3 08_roc_bands.py`: bandas IC 95 % de las curvas ROC (bootstrap).
10. `python3 09_figuras_apendice.py`: figuras del apéndice S2.
11. `python3 10_figura_forest_tabla.py`: Figura 2 del artículo (tabla anidada + forest plot de ΔAUC).
12. `python3 11_figura_roc_bandas.py`: Figura 1 del artículo (bandas ROC de los 12 modelos).
13. `python3 12_figura_calibracion.py`: Figura 3 del artículo (calibración de los 12 modelos).
14. `python3 13_figura_literatura.py`: Figura 5 del artículo (AUC publicadas en la literatura), copia autocontenida de `forestplot/figura3_literatura.py` que escribe en `results/`.
15. `python3 15_figura_curva_aprendizaje.py`: Figura 4 del artículo (curva de aprendizaje con el random forest clásico).

Las figuras finales del artículo, con sus pies en .txt, están en `figuras_articulo/` (la Figura 5, de la literatura, la genera `code/13_figura_literatura.py`; el original de trabajo está en `forestplot/`).

El apéndice metodológico (`Material_suplementario_S2_metodos_y_codigo.pdf`) se genera con `python3 apendice/build_pdf.py` (pandoc y Playwright para Node).

`ecoaerea.csv` es la conversión directa de `ecoaerea.ods`.
