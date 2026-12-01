---
title: "Material suplementario S2. Métodos detallados, resultados completos y código"
subtitle: "Reanálisis del modelo de predicción de laringoscopia difícil (Cormack-Lehane ≥ III) de Madrid-Vázquez et al., Rev Esp Anestesiol Reanim 2024"
lang: es
---

# Cómo usar este documento

Este apéndice recoge todo lo que no cabe en el texto principal: cada decisión de análisis con su justificación, las fórmulas de cada métrica, los hiperparámetros explorados y elegidos, los resultados completos con los 2 protocolos de evaluación y el código íntegro. El objetivo es que cualquier lector pueda auditar el análisis y reproducirlo exactamente con el material suplementario S1 (código, datos y particiones).

Lo hemos escrito pensando en 2 tipos de lectores. Por ello, cada apartado empieza con una explicación en lenguaje clínico y, después, da el detalle técnico que necesitaría un revisor de métodos. En este documento, AUC equivale al AUC-ROC del texto principal.

**Contenido del material suplementario S1** (archivo `Material_suplementario_S1.zip`):

| Carpeta / archivo | Contenido |
|---|---|
| `code/ecoaerea.csv` | Base de datos anonimizada del estudio original, convertida sin cambios desde `ecoaerea.ods` |
| `code/folds.csv` | Las 100 × 4 particiones de validación cruzada comunes a todos los modelos |
| `code/00_folds.py` … `13_figura_literatura.py` | Código del análisis, en el orden en que se ejecuta (apartado 11) |
| `results/` | Tablas de resultados y figuras generadas por el código |

# Datos

## Origen

Se utilizó exclusivamente la base de datos anonimizada publicada como material suplementario del estudio original [1], con 400 pacientes y sin datos ausentes. No se añadieron pacientes ni variables. La hoja de cálculo original (`ecoaerea.ods`) se convirtió a CSV con LibreOffice (`soffice --headless --convert-to csv`), sin ninguna manipulación.

## Variable de resultado

Laringoscopia difícil, definida como un grado ≥ III de la clasificación de Cormack-Lehane (columna `Cormack_3_o_Mayor`), es decir, la no visualización de los cartílagos aritenoides. La distribución de los grados en la cohorte fue la siguiente:

| Grado de Cormack-Lehane | I | II | III | IV |
|---|---|---|---|---|
| Pacientes | 236 | 114 | 48 | 2 |

Hay, por tanto, **50 eventos (12,5%)**. El grado completo (I-IV) solo se utilizó como señal auxiliar de entrenamiento en el modelo «ordinal auxiliar» (apartado 5.7). Todos los modelos, incluido este, se evaluaron frente a la variable binaria Cormack-Lehane ≥ III, que es la que define la vía aérea difícil (VAD).

## Predictores

Se consideraron los 11 predictores preoperatorios primarios de la base de datos. La tabla S1 los describe según la variable de resultado, solo con fines descriptivos, ya que no se usaron contrastes univariantes para seleccionar variables.

**Tabla S1.** Codificación de los predictores en el análisis y su distribución según la presencia de laringoscopia difícil (las mismas cifras, con porcentajes y la columna del total, forman la Tabla 1 del texto principal). Variables continuas: mediana [rango intercuartílico]; categóricas: n.

| Predictor | Codificación en el análisis | Cormack I-II (n = 350) | Cormack III-IV (n = 50) |
|---|---|---|---|
| Edad (años) | Continua | 59,0 [45,0-68,0] | 64,5 [56,0-71,8] |
| Sexo (varón) | Binaria | 146 | 26 |
| Índice de masa corporal (kg/m²) | Continua | 25,6 [22,9-29,0] | 27,8 [24,9-31,0] |
| Apnea obstructiva del sueño | Binaria | 22 | 3 |
| Mallampati I / II / III / IV | Ordinal 1-4 | 220 / 76 / 37 / 17 | 13 / 14 / 14 / 9 |
| Distancia tiromentoniana > 6 cm | Binaria | 305 | 31 |
| Circunferencia cervical (cm) | Continua | 38,0 [35,0-41,5] | 40,0 [38,0-44,0] |
| Test de la mordida I / II / III | Ordinal 1-3 | 267 / 67 / 16 | 30 / 12 / 8 |
| Distancia ecográfica A (mm) | Continua | 3,7 [2,8-5,2] | 4,5 [3,4-6,4] |
| Distancia ecográfica B (mm) | Continua | 8,1 [6,9-10,0] | 9,4 [8,0-10,6] |
| Distancia ecográfica C (mm) | Continua | 8,8 [7,6-10,6] | 10,3 [9,1-12,0] |

Las distancias ecográficas se tomaron de las columnas `ECO_a_mm`, `ECO_b_mm` y `ECO_c_mm` de la base.

**Variables excluidas.** La base contiene además variables ecográficas derivadas: la media de B y C, la suma A + B + C (`ECO_a_b_b`) y el área. Son combinaciones de A, B y C (por ejemplo, la correlación entre `ECO_a_b_b` y A + B + C es prácticamente 1), de modo que incluirlas no añade información y solo introduce colinealidad. Por la misma razón, no se incluyeron las versiones dicotomizadas de Mallampati (≥ III) ni las codificaciones numéricas duplicadas.

**Corrección de codificación.** En la variable distancia tiromentoniana (DTM), 2 registros presentaban el valor `"Si "` (con un espacio final). Al convertir la variable en factor, R la interpretaba como una tercera categoría distinta de `"Si"`. En los modelos nuevos se eliminó el espacio. Sin embargo, en la réplica del modelo publicado (apartado 3) se mantuvo a propósito, para reproducir el análisis original tal como se realizó.

# Réplica del modelo publicado

**En lenguaje clínico.** Antes de intentar mejorar el modelo, comprobamos que podíamos reproducir lo publicado con el mismo código y la misma semilla aleatoria. Después, repetimos el mismo modelo con las particiones comunes que utilizan todos los modelos nuevos, de forma que las comparaciones se hicieran sobre pacientes idénticos.

## Modelo y código

El modelo publicado es un random forest [4] ajustado con el paquete `caret` [3] en R:

- Fórmula del modelo «clásico»: `Cormack_3_o_Mayor ~ MallampatiFactor + DTM6CM + Mordida + Edad`.
- Fórmula del modelo «combinado»: la anterior más `ECO_a_b_b` (suma A + B + C).
- Fórmula del modelo «solo ecografía»: `Cormack_3_o_Mayor ~ ECO_a_b_b`.
- `method = "rf"` (paquete randomForest, 500 árboles por defecto), `preProc = c("center", "scale")`, `metric = "ROC"`.
- `trainControl(method = "repeatedcv", number = 4, repeats = 100, classProbs = TRUE, savePredictions = TRUE)`, con `set.seed(100)`.
- El parámetro `mtry` se eligió con la rejilla por defecto de `caret`. Se eligió `mtry = 2` en todos los modelos.

## Cómo se calcularon las métricas publicadas («protocolo A»)

El análisis original utilizó el paquete MLeval, que realiza los siguientes pasos:

1. Para cada paciente promedia las 100 probabilidades fuera de partición (una por repetición) del valor de `mtry` elegido.
2. Con esas 400 probabilidades calcula la curva ROC y el AUC.
3. Elige el punto de corte que maximiza el índice de Youden (J = sensibilidad + especificidad − 1) [9] **sobre esas mismas 400 probabilidades** y da la sensibilidad y la especificidad en ese punto.

El paso 3 es optimista, ya que el punto de corte se elige con los mismos pacientes con los que se evalúa. Además, `mtry` se eligió con el AUC de las mismas particiones con las que después se evalúa, es decir, sin validación anidada [8]. En el análisis denominamos a esto **protocolo A**, y lo mantenemos solo para comparar con lo publicado.

## Particiones comunes

Para la segunda versión de la réplica, se pasaron a `caret` las particiones del archivo `folds.csv` mediante `trainControl(method = "cv", index = ..., indexOut = ...)`. De esta forma, el random forest publicado y todos los modelos nuevos se evalúan exactamente con los mismos 400 subconjuntos de entrenamiento y de evaluación. Este modelo (`R_shared_clasico` en el código) es la **referencia** de todas las comparaciones.

## El error del código en el modelo combinado

Existen 2 versiones del código original (`estadistica_lucas.Rmd`). En la que generó la figura publicada (figuras en grises, cuya leyenda coincide con la figura 2D del artículo), la fórmula del modelo combinado (`modelC`) era `Cormack_3_o_Mayor ~ ECO_a_b_b`, es decir, se omitieron las variables clínicas (Mallampati, DTM, mordida y edad), y el «modelo combinado» era en realidad otro modelo de solo ecografía. En la otra versión (figuras en color), la fórmula es correcta, pero los nombres que se pasan a MLeval (`gnames`) no siguen el orden de los modelos, de modo que el modelo de solo ecografía queda etiquetado como «Modelo combinado». Con cualquiera de las 2, el AUC de 0,59 publicado para el modelo combinado es el de la ecografía aislada (réplica: 0,587). El modelo combinado real, con la fórmula corregida, presenta un AUC de 0,756, prácticamente igual al del clásico. Hemos comunicado el error a la revista en una fe de errores aparte.

# Esquema de validación

## Particiones externas

**En lenguaje clínico.** Se divide la muestra en 4 partes con la misma proporción de VAD. Se entrena con 3 y se evalúa con la cuarta, rotando hasta que cada paciente se ha evaluado una vez. Como el resultado depende de cómo caiga el reparto, el proceso se repite 100 veces con repartos distintos.

**Detalle.** `00_folds.py` genera 100 repeticiones de `StratifiedKFold(n_splits = 4, shuffle = True)` con semilla `1000 + r` en la repetición r. Cada partición de evaluación tiene 100 pacientes (12-13 eventos), y cada partición de entrenamiento, 300 (37-38 eventos). Las particiones se generaron una sola vez y se guardaron en `folds.csv`. Todos los modelos, en R y en Python, utilizan exactamente estas particiones, de modo que todas las comparaciones son pareadas, es decir, el mismo paciente se predice con la misma partición de entrenamiento en todos los modelos.

## Validación cruzada anidada

**En lenguaje clínico.** Muchos modelos tienen «ajustes» (por ejemplo, cuánto se penalizan los coeficientes o cuántas variables mira cada árbol) y necesitan, además, un punto de corte para clasificar. Si esos ajustes y ese punto de corte se eligen viendo a los pacientes con los que se evalúa, el resultado sale mejor de lo que será con pacientes nuevos. En la validación anidada, todas esas decisiones se toman **solo** con los pacientes de entrenamiento, mediante una segunda validación cruzada interna. Los pacientes de evaluación no intervienen en nada hasta el momento de predecirlos.

**Algoritmo.** Para cada una de las 400 particiones externas (100 repeticiones × 4):

1. Se separan los 300 pacientes de entrenamiento (E) de los 100 de evaluación (T).
2. Sobre E se construye una validación cruzada interna estratificada de 5 particiones × 2 repeticiones (semilla `10000·rep + 100·partición + repetición interna`).
3. Para cada modelo candidato y cada combinación de hiperparámetros se obtienen las predicciones internas fuera de partición sobre E y se calcula su AUC (media de las 2 repeticiones internas).
4. En cada familia de modelos se elige la combinación con mayor AUC interna. El procedimiento **AUTO** elige, además, la familia con mayor AUC interna.
5. El punto de corte se elige con el índice de Youden sobre las predicciones internas (media de las 2 repeticiones) de la configuración elegida.
6. Se reajusta la configuración elegida con los 300 pacientes de E y se predicen los 100 pacientes de T. Se guarda para cada paciente la probabilidad y el punto de corte.

Al terminar, cada paciente tiene 100 predicciones (una por repetición), todas obtenidas con modelos en cuyo entrenamiento, ajuste y elección de umbral no participó.

**Por qué el procedimiento AUTO.** Si un analista prueba varios algoritmos y publica el mejor, el AUC del ganador es optimista, porque también se ha elegido viendo los datos («sesgo del ganador»). AUTO repite esa elección de algoritmo dentro de cada partición de entrenamiento, de modo que su AUC es una estimación honesta de lo que obtiene la estrategia «probar varios métodos y quedarse con el mejor».

# Modelos candidatos

Todos los modelos de este apartado se ajustaron en Python con scikit-learn v1.9.1 [13]. Las variables continuas se estandarizaron (media 0, desviación típica 1) con los parámetros calculados solo en la partición de entrenamiento correspondiente. La tabla S2 resume los hiperparámetros explorados y cuál se eligió con más frecuencia en las 400 particiones externas.

**Tabla S2.** Hiperparámetros explorados y elegidos en el bucle interno.

| Modelo | Predictores | Rejilla explorada | Configuración elegida (n de 400 particiones) |
|---|---|---|---|
| RF clásico reimplementado | 4 clásicos (codificación *one-hot*) | `max_features` 1, 2, 4; 300 árboles | 4 (300); 2 (65); 1 (35) |
| Logística clásica | 4 clásicos | Sin hiperparámetros | (400) |
| Elastic-net | 11 | C: 0,01; 0,03; 0,1; 0,3; 1; 3 × proporción L1: 0; 0,5; 1 | C = 0,01, L1 = 0 (374); C = 0,03, L1 = 0 (25); C = 0,1, L1 = 0,5 (1) |
| Elastic-net con splines | 11 (splines en las 6 continuas) | C: 0,01; 0,03; 0,1; 0,3; 1 × L1: 0; 1 | C = 1, L1 = 0 (203); C = 0,3, L1 = 0 (115); otras (82) |
| Random forest | 11 | `max_features` 2, 4 × hoja mínima 1, 5, 15; 300 árboles | 2 y 15 (261); 4 y 15 (76); otras (63) |
| Gradient boosting | 11 | Profundidad 1, 2 × iteraciones 50, 150; tasa 0,05; L2 = 1; hoja mínima 10 | Prof. 1, 150 it. (186); prof. 1, 50 it. (119); prof. 2, 50 it. (84); prof. 2, 150 it. (11) |
| Ordinal auxiliar, clásico | 4 clásicos | α: 1, 10, 100 | α = 100 (394) |
| Ordinal auxiliar, todos | 11 | α: 1, 3, 10, 30, 100, 300 | α = 300 (398) |
| AUTO | Según familia | Todas las anteriores salvo las ordinales | Elastic-net (332), elastic-net con splines (52), logística clásica (10), RF clásico (5), gradient boosting (1) |

## Random forest clásico reimplementado

**Qué es.** El mismo modelo que el publicado (edad, Mallampati, distancia tiromentoniana y test de la mordida), reimplementado en Python. La única diferencia de fondo es que `max_features` (el equivalente de `mtry`) se elige en el bucle interno. Las variables categóricas se codificaron con una columna por categoría (*one-hot*), como hace `caret`.

**Para qué.** Mide cuánto del AUC publicado se debe a elegir `mtry` con los mismos datos con los que se evalúa.

## Regresión logística con las 4 variables clásicas

**Qué es.** Una regresión logística sin penalizar con las mismas 4 variables del modelo publicado, con Mallampati y test de la mordida como ordinales:

$$\operatorname{logit} P(\text{CL} \geq \text{III}) = \beta_0 + \beta_1\,\text{Edad} + \beta_2\,\text{Mallampati} + \beta_3\,\text{DTM}_{>6\,\text{cm}} + \beta_4\,\text{Mordida}$$

**Para qué.** Es el comparador más sencillo posible y responde a la pregunta de si el random forest aporta algo frente a la estadística clásica con la misma información. Con 4 parámetros y unos 37 eventos por partición de entrenamiento (unos 9 eventos por parámetro), es el único modelo no penalizado razonable con este tamaño muestral [5].

## Regresión logística penalizada (elastic-net)

**Qué es.** Una regresión logística con los 11 predictores en la que los coeficientes se «encogen» hacia cero para evitar el sobreajuste [6]. scikit-learn minimiza:

$$\min_{\beta}\; \frac{1-\rho}{2}\,\lVert\beta\rVert_2^2 + \rho\,\lVert\beta\rVert_1 \;-\; C\sum_{i=1}^{n}\Big[y_i \log p_i + (1-y_i)\log(1-p_i)\Big]$$

donde C es la inversa de la fuerza de penalización (C pequeño, más penalización) y ρ es la proporción L1. Con ρ = 0, el modelo es una regresión ridge, que encoge todos los coeficientes sin anular ninguno; con ρ = 1, es un lasso, que puede anular coeficientes, es decir, selecciona variables; los valores intermedios combinan ambos comportamientos. La selección de variables, si la hay, se produce dentro del bucle interno y, por tanto, no contamina la evaluación.

**Para qué.** Con 4,5 eventos por predictor, una logística sin penalizar con los 11 predictores sobreajustaría. La penalización permite utilizar toda la información disponible, incluidas las medidas ecográficas, sin ese sobreajuste.

**Observación.** En 374 de las 400 particiones se eligió la penalización más fuerte de la rejilla (C = 0,01, ridge). Con penalizaciones tan fuertes, los coeficientes quedan muy encogidos y las probabilidades predichas se concentran cerca de la prevalencia, lo que explica la pendiente de calibración de 2,05, es decir, predicciones demasiado moderadas (apartado 6.4). El AUC solo depende del orden de las predicciones y es poco sensible a ese encogimiento, por lo que es poco probable que ampliar la rejilla cambie la discriminación, aunque sí podría modificar la calibración.

## Elastic-net con splines

**Qué es.** El mismo modelo que el anterior, pero cada una de las 6 variables continuas (edad, IMC, circunferencia cervical y distancias A, B y C) entra en forma de curva en lugar de recta. Un *spline* divide el rango de la variable en tramos y ajusta en cada uno un polinomio cúbico que se une suavemente con los vecinos. Así, por ejemplo, el riesgo puede subir con la edad solo a partir de cierto punto.

**Detalle.** `SplineTransformer(n_knots = 3, degree = 3)` de scikit-learn, aplicado tras estandarizar: B-splines cúbicos con 3 nodos equiespaciados entre el mínimo y el máximo de la partición de entrenamiento, que generan 5 funciones base por variable continua (30 columnas en total), más las 5 variables binarias u ordinales estandarizadas. Fuera del rango de entrenamiento la curva se mantiene constante. Sobre esas columnas se ajusta el elastic-net con la rejilla de la Tabla S2.

**Para qué.** Comprueba si la relación lineal (en escala logit) de las variables continuas limita al modelo logístico.

## Random forest con los 11 predictores

**Qué es.** Un conjunto de 300 árboles de decisión, cada uno entrenado con una muestra bootstrap de pacientes y mirando en cada división solo un subconjunto aleatorio de variables (`max_features`) [4]. La predicción es la proporción de árboles que «votan» vía aérea difícil. El tamaño mínimo de hoja limita lo pequeños que pueden ser los grupos finales y, por tanto, el sobreajuste.

**Para qué.** Es el mismo tipo de modelo que el publicado, pero con toda la información disponible.

## Gradient boosting con los 11 predictores

**Qué es.** Una suma de árboles pequeños (1 o 2 divisiones de profundidad) construidos en secuencia, cada uno corrigiendo los errores de los anteriores [7]. Se usó `HistGradientBoostingClassifier` con tasa de aprendizaje 0,05, regularización L2 = 1 y un mínimo de 10 pacientes por hoja, es decir, una configuración muy conservadora adecuada a 50 eventos. Con profundidad 1, el modelo es aditivo (sin interacciones), similar a una logística con efectos no lineales; con profundidad 2 permite interacciones de dos variables.

**Para qué.** Representa a los métodos de *boosting* (XGBoost, LightGBM, etc.), que suelen rendir mejor en datos tabulares de gran tamaño.

## Modelo «ordinal auxiliar»

**En lenguaje clínico.** La etiqueta binaria trata igual a un Cormack I que a un Cormack II, aunque el II está «más cerca» de ser difícil. Este modelo aprende del grado completo (I a IV), lo que le da más información para entrenar, pero al final da exactamente lo mismo que los demás, es decir, la probabilidad de Cormack ≥ III. No es un modelo que prediga el grado; el grado solo se utiliza como señal de entrenamiento.

**Detalle.** En cada partición de entrenamiento:

1. Se ajusta una regresión ridge (con predictores estandarizados) sobre el grado de Cormack tratado como número (1-4): $s = \gamma_0 + \sum_j \gamma_j x_j$, con penalización α elegida en el bucle interno.
2. Con la puntuación s de los pacientes de entrenamiento se ajusta una regresión logística sin penalizar frente a la variable binaria: $P(\text{CL} \geq \text{III}) = 1/\big(1 + e^{-(\delta_0 + \delta_1 s)}\big)$.
3. Para los pacientes de evaluación se calcula s con los coeficientes del paso 1 y la probabilidad con los del paso 2.

Hay 164 pacientes con Cormack ≥ II frente a 50 con ≥ III, de ahí que el grado completo contenga más información sobre la dificultad. Se ajustó con las 4 variables clásicas y con los 11 predictores. Al igual que con el elastic-net, se eligió casi siempre la penalización más fuerte de la rejilla (α = 300 con 11 predictores), pero en este caso la calibración fue buena (pendiente 0,84), ya que el paso 2 recalibra la puntuación.

Este modelo no forma parte de las opciones de AUTO, ya que se añadió después de diseñar dicho procedimiento. Se evaluó con exactamente las mismas particiones y el mismo bucle interno.

## Por qué no se aplicó remuestreo de clases

Con un 12,5% de eventos es frecuente aplicar sobremuestreo (por ejemplo, SMOTE) o ponderar las clases. No lo hicimos por 2 razones. La primera es que el AUC no depende del desequilibrio de clases, sino solo del orden de las predicciones. La segunda es que el remuestreo distorsiona las probabilidades predichas, que dejan de reflejar el riesgo real, lo que empeora la calibración [12]. El desequilibrio se tuvo en cuenta utilizando particiones estratificadas, eligiendo el punto de corte con el índice de Youden en lugar del 0,5 por defecto, e informando de los valores predictivos y del área bajo la curva precisión-sensibilidad (AUPRC).

# Métricas y análisis estadístico

## Discriminación

**AUC con probabilidades promediadas (métrica principal).** Para cada paciente se promediaron sus 100 probabilidades fuera de partición y se calculó el AUC con esas 400 probabilidades, igual que en el estudio original. El IC 95% se obtuvo con el método de DeLong [10], con la implementación rápida de Sun y Xu [11].

**AUC por repetición.** Se calculó también el AUC en cada una de las 100 repeticiones (con las 400 predicciones de esa repetición), y se presentan su media y sus percentiles 2,5 y 97,5. Este intervalo **no** es un intervalo de confianza: refleja solo la variabilidad debida al reparto de las particiones, y no la incertidumbre por el tamaño de la muestra, por lo que es mucho más estrecho.

**AUPRC.** Área bajo la curva precisión-sensibilidad (precisión media), útil con clases desequilibradas. Su valor sin información es la prevalencia (0,125).

## Comparación con el modelo de referencia

- **Test de DeLong pareado** sobre las probabilidades promediadas de cada modelo y de la referencia (`R_shared_clasico`), teniendo en cuenta la correlación entre ambos AUC por proceder de los mismos pacientes [10].
- **Bootstrap de pacientes** (2.000 réplicas, semilla 1): en cada réplica se remuestrean los 400 pacientes con reemplazo y se calcula ΔAUC = AUC(modelo) − AUC(referencia) con las probabilidades promediadas; el IC 95% son los percentiles 2,5 y 97,5.
- **Porcentaje de repeticiones en que el modelo supera a la referencia.** Al igual que el AUC por repetición, mide la estabilidad frente al reparto de particiones y no la significación estadística. Así, un modelo puede ganar en el 99% de las repeticiones con una diferencia no significativa si la diferencia es pequeña pero constante.

## Clasificación: sensibilidad, especificidad y valores predictivos

Se calcularon con dos protocolos:

- **Protocolo A (publicado).** Umbral de Youden elegido sobre las propias probabilidades promediadas, como en MLeval, con IC 95% de Wilson. Es optimista y se da solo para comparar con lo publicado.
- **Protocolo B (anidado, el que se presenta en el texto).** Se aplica a cada paciente el umbral elegido en el bucle interno de su partición de entrenamiento. Se calculan sensibilidad, especificidad, VPP y VPN en cada repetición y se dan su media y los percentiles 2,5 y 97,5 de las 100 repeticiones.

**Especificidad a sensibilidad fija.** Para comparar los modelos en un mismo punto de trabajo, con las probabilidades promediadas se buscó el umbral más alto que capta al menos el 84% (sensibilidad publicada) o el 90% de los 50 eventos, y se calculó la especificidad en ese umbral. Para cada modelo se obtuvo un IC 95%, y otro para la diferencia frente a la referencia, mediante un bootstrap pareado de pacientes (2.000 réplicas, semilla 3). Esta comparación también es descriptiva, ya que el umbral se fija sobre los mismos datos.

## Calibración

**En lenguaje clínico.** Un modelo bien calibrado es aquel en el que, de cada 100 pacientes a los que asigna un riesgo del 20%, unos 20 presentan realmente una VAD. La discriminación (AUC) solo mide si el modelo ordena bien a los pacientes, mientras que la calibración mide si las cifras de riesgo son creíbles [12].

**Detalle.** En cada repetición se ajustaron dos regresiones logísticas sobre las 400 predicciones fuera de partición, con $\eta_i = \operatorname{logit}(\hat p_i)$:

- **Pendiente de calibración** b, en $\operatorname{logit} P(y_i = 1) = a + b\,\eta_i$. El ideal es 1. Si b < 1 las predicciones son demasiado extremas (típico del sobreajuste); si b > 1 son demasiado moderadas (típico de un exceso de penalización).
- **Calibración en conjunto** (*calibration-in-the-large*) a, en $\operatorname{logit} P(y_i = 1) = a + \eta_i$ (η como término fijo). El ideal es 0. Si a > 0 el modelo infraestima el riesgo global; si a < 0 lo sobreestima.
- **Índice de Brier**: $\frac{1}{n}\sum_i (\hat p_i - y_i)^2$. Menor es mejor; un modelo que predijera siempre la prevalencia obtendría 0,125 × 0,875 ≈ 0,109.

Se presentan las medias de las 100 repeticiones. Las curvas de calibración (figura 3 del texto principal) agrupan a los pacientes por quintiles de probabilidad promediada y comparan la probabilidad media predicha con la proporción observada.

## Bandas de confianza de las curvas ROC

Bootstrap de pacientes estratificado por clase (se remuestrean por separado los 50 eventos y los 350 no eventos; 2.000 réplicas, semilla 11). En cada réplica se calcula la curva ROC con las probabilidades promediadas y se interpola la sensibilidad en una rejilla fija de 1 − especificidad (0 a 1 en pasos de 0,02; promediado vertical). La banda son los percentiles 2,5 y 97,5 punto a punto. Son bandas puntuales, no simultáneas.

## Curva de aprendizaje

**En lenguaje clínico.** Si el AUC sigue subiendo al dar al modelo más pacientes, el problema es el tamaño muestral, y merece la pena recoger más casos. Si se estanca, el límite está en la información que aportan los predictores, y más pacientes no lo resolverán.

**Detalle.** Con las particiones externas de las primeras 50 repeticiones, en cada partición se tomó una submuestra estratificada del 25, 40, 55, 70, 85 o 100% de los pacientes de entrenamiento (de 75 a 300 pacientes, de unos 9 a 37 eventos), se ajustó el modelo y se evaluó en la partición de evaluación **completa**. Para aislar el efecto del tamaño se usaron hiperparámetros fijos, sin bucle interno: logística con las 4 variables clásicas, logística ridge con los 11 predictores (C = 0,1) y modelo ordinal auxiliar con los 11 predictores (α = 30). Se da la media y la desviación típica de las 50 repeticiones del AUC de cada repetición (calculado con las 400 predicciones fuera de partición de esa repetición).

## Significación y multiplicidad

Se consideraron significativos valores de p < 0,05 bilaterales. No se ajustó por comparaciones múltiples, ya que el análisis es exploratorio y ninguna mejora fue significativa ni siquiera sin ajuste, por lo que un ajuste solo habría reforzado la conclusión. Los resultados se interpretan sobre todo por la magnitud de las diferencias y sus intervalos de confianza.

# Resultados completos

## Tablas de resultados

**Tabla S3a.** Discriminación y comparación con el modelo de referencia (RF clásico publicado, particiones comunes). AUC: probabilidades promediadas por paciente (IC 95% de DeLong). AUC por repetición: media (percentiles 2,5-97,5) de las 100 repeticiones. ΔAUC: diferencia con la referencia (IC 95% bootstrap). p: DeLong pareado. % gana: porcentaje de repeticiones en que el AUC supera al de la referencia.

| Modelo | AUC (IC 95%) | AUC por repetición | ΔAUC (IC 95%) | p | % gana |
|---|---|---|---|---|---|
| **Referencia: RF clásico** | 0,751 (0,678-0,825) | 0,737 (0,703-0,769) | — | — | — |
| RF combinado (clásico + A+B+C) | 0,759 (0,696-0,822) | 0,747 (0,716-0,780) | +0,008 (−0,030 a +0,047) | 0,70 | 71 |
| RF solo ecografía A+B+C | 0,587 (0,511-0,663) | 0,555 (0,502-0,612) | −0,164 (−0,272 a −0,061) | 0,002 | 0 |
| RF clásico, mtry anidado | 0,718 (0,645-0,791) | 0,708 (0,666-0,746) | −0,033 (−0,068 a −0,000) | 0,066 | 4 |
| Logística, 4 clásicas | 0,759 (0,685-0,832) | 0,756 (0,735-0,770) | +0,007 (−0,042 a +0,056) | 0,78 | 86 |
| Elastic-net, 11 | 0,786 (0,728-0,845) | 0,781 (0,746-0,796) | +0,035 (−0,032 a +0,104) | 0,32 | 99 |
| Elastic-net con splines | 0,772 (0,706-0,839) | 0,764 (0,736-0,789) | +0,021 (−0,043 a +0,082) | 0,52 | 87 |
| Random forest, 11 | 0,733 (0,674-0,793) | 0,725 (0,692-0,758) | −0,018 (−0,083 a +0,046) | 0,60 | 31 |
| Gradient boosting, 11 | 0,740 (0,676-0,804) | 0,719 (0,670-0,753) | −0,012 (−0,068 a +0,044) | 0,70 | 23 |
| Ordinal auxiliar, 4 clásicas | 0,757 (0,682-0,832) | 0,758 (0,741-0,769) | +0,006 (−0,045 a +0,054) | 0,82 | 88 |
| Ordinal auxiliar, 11 | 0,783 (0,722-0,843) | 0,779 (0,755-0,794) | +0,031 (−0,038 a +0,102) | 0,38 | 99 |
| AUTO | 0,776 (0,715-0,837) | 0,762 (0,685-0,795) | +0,024 (−0,039 a +0,087) | 0,45 | 78 |

**Tabla S3b.** Clasificación y calibración. Sens./Esp.: protocolo anidado (media y percentiles 2,5-97,5 de 100 repeticiones). AUPRC: área bajo la curva precisión-sensibilidad (sin información: 0,125). Pend.: pendiente de calibración (ideal 1). CITL: calibración en conjunto (ideal 0). Brier: ideal 0; predecir siempre la prevalencia da 0,109.

| Modelo | Sensibilidad | Especificidad | AUPRC | Brier | Pend. | CITL |
|---|---|---|---|---|---|---|
| **Referencia: RF clásico** | — | — | 0,313 | 0,107 | 0,33 | 1,37 |
| RF combinado (clásico + A+B+C) | — | — | 0,309 | 0,104 | 0,51 | 0,77 |
| RF solo ecografía A+B+C | — | — | 0,159 | 0,145 | 0,05 | 0,28 |
| RF clásico, mtry anidado | 0,66 (0,51-0,81) | 0,63 (0,55-0,71) | 0,261 | 0,124 | 0,23 | −0,01 |
| Logística, 4 clásicas | 0,63 (0,53-0,70) | 0,75 (0,70-0,82) | 0,328 | 0,099 | 0,86 | 0,00 |
| Elastic-net, 11 | 0,73 (0,64-0,82) | 0,68 (0,61-0,73) | 0,311 | 0,101 | 2,05 | 0,00 |
| Elastic-net con splines | 0,63 (0,54-0,72) | 0,76 (0,67-0,82) | 0,319 | 0,099 | 0,93 | −0,01 |
| Random forest, 11 | 0,77 (0,63-0,93) | 0,54 (0,47-0,64) | 0,222 | 0,103 | 1,10 | 0,00 |
| Gradient boosting, 11 | 0,69 (0,52-0,82) | 0,61 (0,51-0,71) | 0,236 | 0,105 | 0,88 | 0,01 |
| Ordinal auxiliar, 4 clásicas | 0,67 (0,56-0,76) | 0,72 (0,65-0,80) | 0,322 | 0,099 | 0,89 | 0,00 |
| Ordinal auxiliar, 11 | 0,71 (0,61-0,78) | 0,69 (0,61-0,75) | 0,332 | 0,099 | 0,84 | 0,00 |
| AUTO | 0,71 (0,61-0,80) | 0,68 (0,61-0,74) | 0,306 | 0,102 | 1,57 | 0,00 |

Los modelos de R (referencia, combinado y solo ecografía) no tienen protocolo B porque su `mtry` y su umbral no se eligieron de forma anidada.

**Protocolo A (comparación con lo publicado).** Con la semilla original, el RF clásico obtiene un AUC de 0,751 (0,679-0,824) y, en el punto de Youden elegido sobre los mismos datos, una sensibilidad de 0,84 (0,71-0,92), una especificidad de 0,58 (0,53-0,63), un VPP de 0,22 y un VPN de 0,96 (publicados: 0,75, 0,84 y 0,60). Con las particiones comunes, el AUC es idéntico (0,751), pero el punto de Youden se desplaza a una sensibilidad de 0,76 y una especificidad de 0,66. Que el mismo modelo con el mismo AUC dé puntos de corte tan distintos según el reparto de particiones pone de manifiesto la inestabilidad de la sensibilidad y la especificidad elegidas por Youden con 50 eventos. El modelo combinado con la semilla original obtiene un AUC de 0,756 (0,691-0,820), y el de solo ecografía, 0,587 (0,511-0,663).

![**Figura S1.** Diferencia de AUC de cada modelo frente al RF clásico publicado (IC 95% bootstrap de pacientes) y valor p del test de DeLong pareado.](../results/figS1_delta_auc.png)

## Especificidad a sensibilidad fija

**Tabla S4.** Especificidad de cada modelo con el umbral que capta el 84% y el 90% de los eventos (probabilidades promediadas; IC 95% bootstrap). Diferencia frente al RF clásico de referencia.

| Modelo | Esp. a sens. 0,84 (IC 95%) | Dif. (IC 95%) | Esp. a sens. 0,90 (IC 95%) | Dif. (IC 95%) |
|---|---|---|---|---|
| **Referencia: RF clásico** | 0,58 (0,30-0,68) | — | 0,37 (0,00-0,61) | — |
| RF combinado | 0,49 (0,42-0,70) | −0,09 (−0,13 a +0,22) | 0,47 (0,29-0,61) | +0,10 (−0,12 a +0,35) |
| RF solo ecografía | 0,36 (0,00-0,45) | −0,22 (−0,41 a +0,08) | 0,30 (0,00-0,40) | −0,07 (−0,57 a +0,24) |
| RF clásico, mtry anidado | 0,48 (0,33-0,63) | −0,10 (−0,18 a +0,11) | 0,37 (0,00-0,54) | 0,00 (−0,19 a +0,16) |
| Logística, 4 clásicas | 0,53 (0,29-0,67) | −0,05 (−0,26 a +0,21) | 0,33 (0,17-0,59) | −0,04 (−0,27 a +0,27) |
| Elastic-net, 11 | 0,57 (0,48-0,71) | −0,01 (−0,12 a +0,34) | 0,53 (0,34-0,66) | +0,16 (−0,10 a +0,51) |
| Elastic-net con splines | 0,53 (0,37-0,66) | −0,05 (−0,23 a +0,25) | 0,41 (0,31-0,61) | +0,04 (−0,21 a +0,40) |
| Random forest, 11 | 0,53 (0,41-0,63) | −0,05 (−0,18 a +0,23) | 0,44 (0,38-0,57) | +0,06 (−0,17 a +0,42) |
| Gradient boosting, 11 | 0,48 (0,36-0,65) | −0,10 (−0,20 a +0,22) | 0,45 (0,30-0,59) | +0,08 (−0,20 a +0,35) |
| Ordinal auxiliar, 4 clásicas | 0,58 (0,25-0,68) | 0,00 (−0,30 a +0,24) | 0,30 (0,15-0,62) | −0,08 (−0,31 a +0,27) |
| Ordinal auxiliar, 11 | 0,60 (0,43-0,73) | +0,02 (−0,18 a +0,32) | 0,47 (0,32-0,64) | +0,09 (−0,19 a +0,47) |
| AUTO | 0,57 (0,44-0,65) | −0,01 (−0,17 a +0,27) | 0,47 (0,36-0,60) | +0,10 (−0,14 a +0,46) |

A la sensibilidad publicada, ningún modelo mejora la especificidad de la referencia. A una sensibilidad de 0,90, los modelos con los 11 predictores tienden a una especificidad algo mayor, pero todos los intervalos incluyen el cero y son muy amplios, ya que, con 50 eventos, captar el 90% depende de solo 5 pacientes.

Las curvas ROC con bandas de confianza de **todos** los modelos frente a la referencia forman la Figura 1 del texto principal.

La calibración por quintiles de **todos** los modelos, con los intervalos de confianza de cada quintil, es la Figura 3 del texto principal.

## Curva de aprendizaje

**Tabla S5.** AUC (media y desviación típica de 50 repeticiones) según el tamaño de la muestra de entrenamiento.

| Pacientes de entrenamiento (eventos) | 75 (9) | 120 (15) | 165 (21) | 210 (26) | 255 (32) | 300 (37,5) |
|---|---|---|---|---|---|---|
| Logística, 4 clásicas | 0,708 ± 0,032 | 0,737 ± 0,021 | 0,745 ± 0,016 | 0,751 ± 0,016 | 0,754 ± 0,009 | 0,756 ± 0,010 |
| Logística ridge, 11 (C = 0,1) | 0,736 ± 0,027 | 0,750 ± 0,022 | 0,760 ± 0,019 | 0,761 ± 0,020 | 0,765 ± 0,014 | 0,766 ± 0,014 |
| Ordinal auxiliar, 11 (α = 30) | 0,725 ± 0,029 | 0,741 ± 0,024 | 0,752 ± 0,021 | 0,758 ± 0,018 | 0,762 ± 0,012 | 0,765 ± 0,012 |

La ganancia de AUC se concentra en los primeros 120-165 pacientes y es de solo 0,005 entre 210 y 300. Una extrapolación razonable de la curva no lleva por encima de 0,77-0,78 con estos predictores.

![**Figura S2.** Curva de aprendizaje (media ± desviación típica de 50 repeticiones).](../results/figS2_curva_aprendizaje.png)

## Potencia para detectar una mejora

El error estándar de ΔAUC en el bootstrap fue de alrededor de 0,035. Para detectar una mejora real de 0,03 con una potencia del 80% y un error alfa de 0,05 bilateral, haría falta un error estándar de 0,03/2,8 ≈ 0,011, es decir, unas (0,035/0,011)² ≈ 10 veces más pacientes: del orden de 4.000 pacientes y 500 eventos con la misma prevalencia. Se trata de una aproximación que asume que el error estándar disminuye con la raíz cuadrada del tamaño muestral y que la correlación entre modelos se mantiene.

## Estudios de la literatura (Figura 4)

**En lenguaje clínico.** La figura 4 del texto principal compara nuestro AUC con el publicado por otros estudios. La tabla S6 recoge, para cada fila de la figura, de dónde sale el número (con su DOI) y lo que hay que saber para interpretarlo, sobre todo si el AUC se estimó en pacientes distintos de los que sirvieron para construir el modelo.

**Tabla S6.** Estudios y modelos de la Figura 4, en el mismo orden. Validación: CV, validación cruzada; Test, conjunto de test interno separado; Aparente, en la misma muestra de desarrollo; Meta, estimación agrupada de un metaanálisis. \* Intervalo no dado por los autores, aproximado con el método de Hanley y McNeil a partir de los eventos del conjunto de test. En los metaanálisis, n es el total de pacientes y entre paréntesis el número de estudios. Las observaciones salen de la lectura del artículo completo (Martínez-García 2021, Wang B 2023, Demir Şenoğlu 2025, Sun 2026, Fu 2026, Jin 2026 y los dos metaanálisis) o, en el resto, de su resumen. Las abreviaturas son las del pie de la Figura 4. Los mismos datos, en formato de tabla, están en `results/figura_articulo_literatura_datos.csv` del material suplementario S1.

<table class="s6">
<colgroup><col style="width:13%"><col style="width:7%"><col style="width:9%"><col style="width:8%"><col style="width:10%"><col style="width:10%"><col style="width:8.5%"><col style="width:11%"><col style="width:23.5%"></colgroup>
<thead><tr><th>Estudio</th><th>Diseño</th><th>n / eventos (%)</th><th>Resultado</th><th>Ecografía</th><th>Modelo</th><th>Validación</th><th>AUC (IC 95%)</th><th>Observaciones</th></tr></thead>
<tbody>
<tr class="grupo"><td colspan="9"><strong>Madrid-Vázquez 2024 (modelos publicados)</strong></td></tr>
<tr><td>Madrid-Vázquez 2024<br><span class="doi">doi: 10.1016/j.redar.2023.12.002</span></td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>—</td><td>RF clásico</td><td>CV</td><td>0,751 (0,679-0,824)</td><td>Réplica exacta con el código y la semilla originales (protocolo A). El artículo eligió el umbral de Youden con los mismos datos y no evaluó la calibración</td></tr>
<tr><td>Madrid-Vázquez 2024<br><span class="doi">doi: 10.1016/j.redar.2023.12.002</span></td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>Cuerdas (A, B, C)</td><td>RF clínico + eco</td><td>CV</td><td>0,756 (0,691-0,820)</td><td>El artículo publicó 0,59 para este modelo por un error en el código (la fórmula omitía las variables clínicas); 0,756 es su AUC con la fórmula corregida</td></tr>
<tr><td>Madrid-Vázquez 2024<br><span class="doi">doi: 10.1016/j.redar.2023.12.002</span></td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>Cuerdas (A, B, C)</td><td>RF solo eco</td><td>CV</td><td>0,587 (0,511-0,663)</td><td>Es el AUC que el artículo atribuyó al modelo combinado</td></tr>
<tr class="grupo"><td colspan="9"><strong>Este estudio (re-análisis con validación cruzada anidada)</strong></td></tr>
<tr><td>Este estudio</td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>Cuerdas (A, B, C)</td><td>Elastic net, 11 var.</td><td>CV</td><td>0,786 (0,728-0,845)</td><td>Validación cruzada anidada. ΔAUC frente al RF clásico +0,035; p 0,32</td></tr>
<tr><td>Este estudio</td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>Cuerdas (A, B, C)</td><td>Ordinal ridge, 11 var.</td><td>CV</td><td>0,783 (0,722-0,843)</td><td>Validación cruzada anidada. ΔAUC +0,031; p 0,38. Modelo añadido tras diseñar AUTO</td></tr>
<tr><td>Este estudio</td><td>Prosp.</td><td>400 / 50 (12,5)</td><td>CL ≥ III</td><td>Cuerdas (A, B, C)</td><td>AUTO</td><td>CV</td><td>0,776 (0,715-0,837)</td><td>Elige algoritmo e hiperparámetros dentro de la validación. ΔAUC +0,024; p 0,45</td></tr>
<tr class="grupo"><td colspan="9"><strong>Aprendizaje automático con ecografía</strong></td></tr>
<tr><td>Wang B 2023<br><span class="doi">doi: 10.58888/2957-3912-2023-03-03</span></td><td>Secund.</td><td>3958 / 270 (6,8)</td><td>CL ≥ III</td><td>ATM, lengua</td><td>RF</td><td>CV</td><td>0,903 (0,895-0,911)</td><td>Análisis secundario de una cohorte de 2014-2018 ya publicada; CV 5 × 5 repetida; sin modelo sin ecografía para comparar; sin calibración</td></tr>
<tr><td>Demir Şenoğlu 2025<br><span class="doi">doi: 10.1186/s12871-025-03370-x</span></td><td>Prosp.</td><td>329 / 62 (18,8)</td><td>Intub. difícil</td><td>Hioides-tráquea, lengua</td><td>SVM</td><td>Test</td><td>0,85 (0,71-0,99)&nbsp;*</td><td>Partición 80/20, unos 12 eventos en test; SVM, RF y logística con AUC 0,83-0,85 (p 0,95); sin IC ni calibración</td></tr>
<tr><td>Sun 2026 (preprint)<br><span class="doi">doi: 10.21203/rs.3.rs-11402308/v1</span></td><td>Prosp.</td><td>1000 / 127 (12,7)</td><td>VAD compuesta</td><td>Epiglotis, lengua, DHM</td><td>GAM</td><td>Test</td><td>0,802 (0,693-0,911)&nbsp;*</td><td>Sin revisión por pares. Resultado dominado por la ventilación con mascarilla difícil (62 eventos); 24 eventos en test; logística 0,771 y RF 0,777</td></tr>
<tr><td>Fu 2026<br><span class="doi">doi: 10.1371/journal.pone.0342339</span></td><td>n.&nbsp;c.</td><td>903 / 189 (20,9)</td><td>CL ≥ III</td><td>Imagen, 4 planos</td><td>CNN</td><td>Test</td><td>0,86 (0,79-0,91)</td><td>Amplió la muestra tras un análisis intermedio con AUC &lt; 0,75; test temporal de 151 pacientes; sin modelo solo clínico para comparar</td></tr>
<tr><td>Jin 2026<br><span class="doi">doi: 10.1186/s12871-026-03948-z</span></td><td>Prosp.</td><td>1474 / 95 (6,4)</td><td>CL ≥ III vídeo</td><td>Imagen hioides, lengua</td><td>CNN + LightGBM</td><td>Test</td><td>0,804 (0,710-0,890)</td><td>Solo videolaringoscopia; la DTM sola da AUC 0,74; partición aleatoria 6:2:2</td></tr>
<tr class="grupo"><td colspan="9"><strong>Regresión con ecografía, sin aprendizaje automático</strong></td></tr>
<tr><td>Wang B 2022<br><span class="doi">doi: 10.1186/s12871-022-01567-y</span></td><td>Prosp.</td><td>2254 / 142 (6,3)</td><td>CL ≥ III</td><td>ATM, lengua</td><td>Nomograma</td><td>Aparente</td><td>0,933 (0,912-0,954)</td><td>AUC en la misma muestra con la que se construyó el nomograma</td></tr>
<tr><td>Xu 2022<br><span class="doi">doi: 10.1186/s12871-022-01840-0</span></td><td>Caso-cohorte</td><td>1000 / 51 (5,1)</td><td>CL ≥ III</td><td>DHM, lengua, ATM</td><td>Logística</td><td>Aparente</td><td>0,84 (0,82-0,87)</td><td>Diseño caso-cohorte; AUC en la misma muestra de desarrollo</td></tr>
<tr><td>Xia 2023<br><span class="doi">doi: 10.21037/qims-23-95</span></td><td>Casos-contr.</td><td>456 / n.&nbsp;c.</td><td>CL ≥ III vídeo</td><td>Raíz lingual</td><td>Nomograma</td><td>Test</td><td>0,956 (0,915-0,997)</td><td>Casos y controles (posible sesgo de espectro); la patología de la vía aérea es uno de los predictores</td></tr>
<tr><td>De Luis-Cabezón 2024<br><span class="doi">doi: 10.3389/fmed.2024.1334595</span></td><td>Prosp.</td><td>102 / 12 (11,8)</td><td>CL ≥ III</td><td>Tirohioidea, tiroides</td><td>Puntuación</td><td>Aparente</td><td>0,84 (0,74-0,95)</td><td>12 eventos; AUC en la misma muestra de desarrollo</td></tr>
<tr><td>Martínez-García 2021<br><span class="doi">doi: 10.1007/s10877-020-00467-1</span></td><td>Prosp.</td><td>50 / 16 (32)</td><td>CL ≥ III</td><td>Piel-epiglotis</td><td>Una medida</td><td>Aparente</td><td>0,79 (0,66-0,92)</td><td>16 eventos en 50 pacientes; Mallampati solo, AUC 0,78</td></tr>
<tr><td>Martínez-García 2021<br><span class="doi">doi: 10.1007/s10877-020-00467-1</span></td><td>Prosp.</td><td>50 / 16 (32)</td><td>CL ≥ III</td><td>Piel-glotis</td><td>Una medida</td><td>Aparente</td><td>0,47 (0,31-0,64)</td><td>Misma muestra; medida al nivel de la glotis, la más cercana a las nuestras</td></tr>
<tr class="grupo"><td colspan="9"><strong>Sin ecografía</strong></td></tr>
<tr><td>Kim 2021<br><span class="doi">doi: 10.1186/s12871-021-01343-4</span></td><td>n.&nbsp;c.</td><td>1677 / n.&nbsp;c.</td><td>CL ≥ III</td><td>—</td><td>RF</td><td>Test</td><td>0,79 (0,72-0,86)</td><td>AUPRC 0,32</td></tr>
<tr><td>Srivilaithon 2025<br><span class="doi">doi: 10.1186/s12873-025-01185-0</span></td><td>Retrosp.</td><td>4370 / n.&nbsp;c.</td><td>CL ≥ III (urg.)</td><td>—</td><td>RF</td><td>Test</td><td>0,82 (0,78-0,85)</td><td>Urgencias; logística 0,76 en el mismo conjunto de test</td></tr>
<tr><td>Jin 2023<br><span class="doi">doi: 10.3389/fmed.2023.1197536</span></td><td>Casos-contr.</td><td>8375 / 699 (8,3)</td><td>CL ≥ III vídeo</td><td>—</td><td>Nomograma</td><td>Test</td><td>0,829 (0,800-0,857)</td><td>Casos y controles anidado; videolaringoscopia</td></tr>
<tr><td>Yamanaka 2022<br><span class="doi">doi: 10.2196/28366</span></td><td>Prosp.</td><td>10741 / 543 (5,1)</td><td>VAD (urg.)</td><td>—</td><td>Ensemble</td><td>Test</td><td>0,74 (0,69-0,79)&nbsp;*</td><td>Urgencias; la escala LEMON da 0,62 en la misma muestra</td></tr>
<tr class="grupo"><td colspan="9"><strong>Metaanálisis</strong></td></tr>
<tr><td>Abosamak 2025<br><span class="doi">doi: 10.1016/j.accpm.2025.101589</span></td><td>Mixto</td><td>47.044 / n.&nbsp;c. (13 est.)</td><td>VAD (varias)</td><td>Mixta</td><td>RF agrupado</td><td>Meta</td><td>0,76 (0,67-0,85)</td><td>13 estudios con y sin ecografía y definiciones distintas; protocolo no registrado; no incluye Madrid-Vázquez 2024</td></tr>
<tr><td>Abosamak 2025<br><span class="doi">doi: 10.1016/j.accpm.2025.101589</span></td><td>Mixto</td><td>47.044 / n.&nbsp;c. (13 est.)</td><td>VAD (varias)</td><td>Mixta</td><td>RL agrupada</td><td>Meta</td><td>0,77 (0,69-0,86)</td><td>13 estudios con y sin ecografía y definiciones distintas; protocolo no registrado; no incluye Madrid-Vázquez 2024</td></tr>
<tr><td>Soni 2025<br><span class="doi">doi: 10.1111/anae.16751</span></td><td>Observ.</td><td>854 / n.&nbsp;c. (4 est.)</td><td>Lar. difícil</td><td>Piel-cuerdas</td><td>Una medida</td><td>Meta</td><td>0,87 (0,78-0,89)</td><td>Solo 4 estudios, pequeños; Komatsu 2007 y Martínez-García 2021 no encuentran utilidad a medidas a este nivel</td></tr>
<tr><td>Soni 2025<br><span class="doi">doi: 10.1111/anae.16751</span></td><td>Observ.</td><td>2820 / n.&nbsp;c. (14 est.)</td><td>Lar. difícil</td><td>Piel-epiglotis</td><td>Una medida</td><td>Meta</td><td>0,81 (0,69-0,87)</td><td>14 estudios observacionales</td></tr>
</tbody></table>

De los trabajos con ecografía hallados en la búsqueda, 2 no se incluyeron en la figura porque no daban un AUC comparable: Yuan 2024 (doi: 10.1186/s12871-024-02543-4; 1.120 pacientes y 50 eventos), que solo da el AUC de cada predictor aislado (ninguno supera 0,75), y un resumen de congreso de Wang B (Br J Anaesth 2026) sin número de pacientes ni intervalo de confianza, sobre la misma cohorte que Wang B 2022.

# Decisiones de análisis y su justificación

| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| Mantener 100 × 4 particiones y el AUC con probabilidades promediadas | Otro esquema (p. ej. 10 particiones) | Comparar de igual a igual con lo publicado. |
| Particiones comunes para todos los modelos | Particiones propias de cada software | Comparaciones pareadas, con mucha menos varianza. |
| Validación anidada | Elegir hiperparámetros y umbral con todas las particiones | Evitar el optimismo por selección [8]. |
| AUTO | Informar solo del mejor modelo | Evitar el sesgo del ganador al probar varios algoritmos. |
| 11 predictores primarios | Incluir variables derivadas | Las derivadas son combinaciones de las primarias. |
| Penalización en los modelos con 11 predictores | Logística sin penalizar | 4,5 eventos por predictor [5]. |
| Sin remuestreo de clases | SMOTE o ponderación | El AUC no lo necesita y el remuestreo deteriora la calibración. |
| Umbral de Youden en el bucle interno | Umbral sobre los datos de evaluación | Evitar sensibilidad y especificidad optimistas. |
| Bootstrap de pacientes y DeLong | Solo el % de repeticiones ganadas | El % de repeticiones no refleja la incertidumbre muestral. |
| Sin ajuste por multiplicidad | Bonferroni u otro | Análisis exploratorio; ninguna mejora significativa sin ajuste. |

# Limitaciones de la implementación

- **Elección de la referencia.** La referencia es el RF publicado reproducido con `caret`, cuyo `mtry` se eligió sin anidar. Es la comparación justa con lo publicado, pero favorece ligeramente a la referencia, ya que el mismo modelo con `mtry` anidado pierde 0,033 de AUC. Por tanto, las diferencias de los modelos nuevos frente a un RF evaluado con el mismo rigor serían algo mayores (por ejemplo, elastic-net vs. RF clásico anidado: 0,786 vs. 0,718), aunque seguirían sin cambiar la conclusión práctica.
- **Rejillas de hiperparámetros.** El elastic-net y el modelo ordinal eligieron casi siempre la penalización más fuerte disponible. Ampliar la rejilla podría mejorar su calibración, aunque es poco probable que cambie el AUC.
- **Dos lenguajes.** La referencia se ajustó en R y los modelos nuevos en Python. Las implementaciones de random forest no son idénticas (500 vs. 300 árboles, distinta codificación de factores), si bien las particiones sí lo son.
- **Mismos datos que el estudio original.** El reanálisis no es una validación externa: todos los modelos se desarrollan y evalúan sobre la misma cohorte, aunque siempre con pacientes no vistos en cada partición.
- **IC de DeLong con probabilidades promediadas.** Las probabilidades promediadas proceden de modelos entrenados con subconjuntos solapados de la misma muestra, y el IC de DeLong las trata como si procedieran de un único modelo. Es la misma aproximación que la del estudio original y la habitual en la práctica.

# Reproducción

## Entorno

- Python 3.13 con scikit-learn 1.9.1, statsmodels 0.15.0, scipy 1.18.1, numpy 2.5.3, pandas 3.0.5, joblib 1.6.0 y matplotlib 3.11.2.
- R 4.3.3 con caret 6.0-94 y randomForest 4.7-1.1.

## Orden de ejecución

Desde la carpeta `code/`:

| Paso | Instrucción | Qué hace | Tiempo aprox. |
|---|---|---|---|
| 1 | `python3 00_folds.py` | Genera las 100 × 4 particiones comunes (`folds.csv`) | Segundos |
| 2 | `Rscript 01_replicate_caret.R` | Réplica del RF de `caret` con la semilla original y con las particiones comunes | 8 min |
| 3 | `python3 02_nested_models.py` | Validación anidada de todos los candidatos y de AUTO (se puede reanudar por bloques de 10 repeticiones) | 40 min con 4 núcleos |
| 4 | `python3 04_ordinal_models.py` | Modelos ordinales auxiliares | 2 min |
| 5 | `python3 03_evaluate.py` | Tabla de resultados y probabilidades promediadas | 1 min |
| 6 | `python3 05_figures.py` | Curvas ROC y de calibración | Segundos |
| 7 | `python3 06_learning_curve.py` | Curva de aprendizaje | 2 min |
| 8 | `python3 07_matched_operating_point.py` | Especificidad a sensibilidad fija | 1 min |
| 9 | `python3 08_roc_bands.py` | Bandas de confianza de las curvas ROC | 1 min |
| 10 | `python3 09_figuras_apendice.py` | Figuras S1 y S2 de este apéndice | Segundos |
| 11 | `python3 10_figura_forest_tabla.py` | Figura 2 del artículo (tabla y forest plot; PDF, EPS y TIFF) | Segundos |
| 12 | `python3 11_figura_roc_bandas.py` | Figura 1 del artículo (bandas ROC de todos los modelos; PDF, EPS y TIFF) | 1 min |
| 13 | `python3 12_figura_calibracion.py` | Figura 3 del artículo (calibración de todos los modelos; PDF, EPS y TIFF) | Segundos |
| 14 | `python3 13_figura_literatura.py` | Figura 4 del artículo (AUC publicadas en la literatura; los datos y DOI de cada estudio están en el script y se exportan a CSV) | Segundos |

Todas las semillas aleatorias están fijadas en el código, por lo que la ejecución reproduce exactamente los resultados de este documento.

# Código íntegro

A continuación se reproduce el código completo, en el orden de ejecución.

