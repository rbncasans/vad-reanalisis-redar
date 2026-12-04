# Material suplementario S1. Código y datos para reproducir el análisis

Contenido:

- `code/ecoaerea.csv`: base de datos anonimizada (400 pacientes), idéntica a la publicada con el estudio original (convertida de .ods a .csv).
- `code/folds.csv`: las 100 × 4 particiones estratificadas fijadas de antemano y comunes a todos los modelos.
- `code/00_folds.py`: genera `folds.csv`.
- `code/01_replicate_caret.R`: reproduce el random forest publicado (caret/randomForest) con la semilla original y con las particiones compartidas.
- `code/02_nested_models.py`: validación cruzada anidada de los modelos candidatos y del procedimiento AUTO (selección de algoritmo, hiperparámetros y umbral dentro de la validación).
- `code/04_ordinal_models.py`: modelos que usan el grado Cormack-Lehane (1-4) como señal auxiliar de entrenamiento.
- `code/03_evaluate.py`: AUC (IC de DeLong), comparación pareada con el modelo de referencia (DeLong y bootstrap), sensibilidad/especificidad con umbral fijado en el bucle interno, calibración y Brier.
- `code/05_figures.py`: curvas ROC y de calibración.
- `code/06_learning_curve.py`: curva de aprendizaje. Llama a `code/06b_learning_curve_rf.R`, que ajusta en R el random forest clásico publicado (mtry = 2) sobre las mismas submuestras que los demás modelos.
- `code/07_matched_operating_point.py`: especificidad a sensibilidad fija (0,84 y 0,90).
- `code/08_roc_bands.py`: bandas de confianza al 95 % de las curvas ROC (bootstrap).
- `code/09_figuras_apendice.py`: figura S1 (ΔAUC de todos los modelos) del material suplementario S2, una versión de trabajo de la curva de aprendizaje, y versiones versiones de trabajo de las bandas ROC y de la calibración.
- `code/10_figura_forest_tabla.py`: Figura 2 del artículo (tabla de resultados de todos los modelos + forest plot de ΔAUC).
- `code/11_figura_roc_bandas.py`: Figura 1 del artículo (curvas ROC con bandas IC 95 % de los 12 modelos).
- `code/12_figura_calibracion.py`: Figura 3 del artículo (calibración por quintiles de los 12 modelos).
- `code/13_figura_literatura.py`: Figura 5 del artículo (AUC publicadas en la literatura). Los datos de cada estudio, con su DOI, están escritos en el script y se exportan a `results/figura_articulo_literatura_datos.csv`.
- `code/15_figura_curva_aprendizaje.py`: Figura 4 del artículo (curva de aprendizaje y diferencia pareada frente al random forest clásico).
- `results/*.csv`, `results/*.png` y `results/figura_articulo_*`: tablas y figuras generadas por los scripts (las cinco figuras del artículo en PDF y PNG, con su pie en .txt; los TIFF y EPS para la revista se regeneran con los scripts 10-13 y 15).

La explicación detallada de cada paso, las fórmulas, los hiperparámetros y los resultados completos están en el material suplementario S2 (`Material_suplementario_S2_metodos_y_codigo.pdf`).

Requisitos: Python ≥ 3.10 (numpy, pandas, scipy, scikit-learn ≥ 1.4, statsmodels, joblib, matplotlib, Pillow; las figuras del artículo usan la fuente Liberation Sans) y R ≥ 4.0 (caret, randomForest). Versiones usadas: Python 3.13, scikit-learn 1.9.1, statsmodels 0.15.0, scipy 1.18.1; R 4.3.3, caret 6.0-94, randomForest 4.7-1.1.

Orden de ejecución, desde `code/`: 00 → 01 → 02 → 04 → 03 → 05 → 06 → 07 → 08 → 09 → 10 → 11 → 12 → 13 → 15. El paso 06 necesita R (caret y randomForest), porque ajusta también el random forest clásico. El paso 02 tarda unos 40 min con 4 núcleos y se puede reanudar (guarda bloques de 10 repeticiones en `results/parts/`).
