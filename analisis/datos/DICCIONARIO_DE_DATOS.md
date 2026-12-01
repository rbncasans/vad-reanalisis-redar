# Diccionario de datos: `ecoaerea.csv`

La base **no está en este repositorio** (datos de pacientes seudonimizados). Se distribuye como parte del material suplementario S1 del artículo y en Zenodo con acceso restringido (DOI: **[pendiente]**). Para reproducir los análisis, copia el archivo en `analisis/code/ecoaerea.csv`; `.gitignore` impide subirlo por error.

- **Origen:** cohorte prospectiva de Madrid-Vázquez et al. (Rev Esp Anestesiol Reanim. 2024;71:563-9; doi:10.1016/j.redar.2023.12.002), Hospital Universitario Fundación Jiménez Díaz, junio de 2019 a noviembre de 2021. CEIm-FJD, código PIC142-19_FJD; NCT04816435.
- **Unidad de análisis:** una fila por paciente; 400 filas y 29 columnas. Sin identificadores directos ni fechas. No hay datos ausentes.
- **Formato:** CSV separado por comas, decimales con punto, UTF-8. `ecoaerea.csv` es la conversión directa de `ecoaerea.ods`.
- **Orden de las filas:** el de la base original. `folds.csv` se refiere a las filas por su posición (`row`, empezando en 0), así que no hay que reordenarlas.

## Variables

| Variable | Tipo | Valores o unidades | Descripción | Uso en el reanálisis |
| --- | --- | --- | --- | --- |
| `Edad` | Entera | años (18-89) | Edad del paciente | Predictor |
| `Sexo` | Categórica | `Mujer` / `Varon` | Sexo | Predictor |
| `BMI` | Continua | kg/m² (14,2-53,4) | Índice de masa corporal (IMC) | Predictor |
| `SAOS` | Categórica | `No` / `Si` | Síndrome de apnea obstructiva del sueño | Predictor |
| `Mallampati` | Ordinal | 1-4 | Clasificación de Mallampati | Predictor (ordinal) |
| `MallampatiFactor` | Categórica | `I`-`IV` | La misma clasificación como factor | Modelo publicado (caret) |
| `Mallampati_3_o_Mayor` | Categórica | `No` / `Si` | Mallampati ≥ III | No (duplicada) |
| `Mallampati_3_o_Mayor_N` | Binaria | 0 / 1 | Ídem, numérica | No (duplicada) |
| `DTM6CM` | Categórica | `Si` / `No` | Distancia tiromentoniana > 6 cm. Dos registros traen `Si ` con un espacio final: el código lo corrige | Predictor |
| `DTM6CM_N` | Binaria | 0 / 1 | Ídem, numérica | No (duplicada) |
| `Circunferencia` | Continua | cm (28-58) | Circunferencia cervical | Predictor |
| `Mordida` | Ordinal | `I` / `II` / `III` | Test de la mordida del labio superior | Predictor |
| `ECO_a` | Continua | cm (0,12-1,41) | Distancia ecográfica A (definida en el estudio original) | No (se usa la versión en mm) |
| `ECO_b` | Continua | cm (0,40-1,86) | Distancia ecográfica B | No (se usa la versión en mm) |
| `ECO_c` | Continua | cm (0,32-1,93) | Distancia ecográfica C | No (se usa la versión en mm) |
| `ECO_a_mm` | Continua | mm (1,2-14,1) | Distancia A en mm (`ECO_a` × 10) | Predictor |
| `ECO_b_mm` | Continua | mm (4,0-18,6) | Distancia B en mm | Predictor |
| `ECO_c_mm` | Continua | mm (3,2-19,3) | Distancia C en mm | Predictor |
| `ECO_media_bc` / `ECO_media_bc_mm` | Continua | cm / mm | Media de B y C | No (derivada) |
| `ECO_a_b_b` / `ECO_a_b_b_mm` | Continua | cm / mm | Suma A + B + C (hasta 1 mm de diferencia por redondeo) | Modelos «combinado» y «solo ecografía» publicados |
| `ECO_area` / `ECO_area_mm` | Continua | cm / mm | «Área»: coincide con (A + media de B y C) × 0,8 | No (derivada) |
| `Area_BMI` | Continua | — | Coincide con `ECO_a` × 100 / IMC (pese al nombre) | No (derivada) |
| `Area_BMI_mm` | Continua | — | Coincide con `ECO_area_mm` / IMC | No (derivada) |
| `Cormack` | Ordinal | 1-4 | Grado de Cormack-Lehane en la laringoscopia directa | Modelos ordinales auxiliares |
| `Cormack_3_o_Mayor` | Categórica | `No` / `Si` | **Variable de resultado:** Cormack-Lehane ≥ III (50 de 400) | Resultado |
| `Cormack_3_o_Mayor_N` | Binaria | 0 / 1 | Ídem, numérica | Resultado |

Las fórmulas de las variables derivadas se han comprobado sobre los datos (diferencia máxima < 10⁻¹⁴, salvo las indicadas); su definición clínica es la del estudio original.

## Archivos relacionados que sí están en el repositorio

| Archivo | Contenido | Por qué puede estar aquí |
| --- | --- | --- |
| `analisis/code/folds.csv` | 100 × 4 particiones: `rep`, `fold` (partición de evaluación) y `row` (posición de la fila) | Solo números de fila, sin datos de pacientes. Lo regenera `00_folds.py` |
| `analisis/results/*.csv` | Tablas de resultados agregados | Sin datos individuales |

No se suben las predicciones por paciente (`oof_*.csv`, `pred_promediadas.csv`): junto con la base permitirían reconstruir el resultado de cada fila. Se generan al ejecutar el código y están en el S1.
