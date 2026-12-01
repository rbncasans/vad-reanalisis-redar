# Reanálisis del modelo de vía aérea difícil (REDAR)

Manuscrito en LaTeX y código del original *«Aprendizaje automático y ecografía para predecir la laringoscopia difícil: reanálisis con validación cruzada anidada de un modelo publicado»*, para la Revista Española de Anestesiología y Reanimación.

**Datos:** la base de pacientes no está en este repositorio. Va en el material suplementario S1 del artículo y en Zenodo con acceso restringido (DOI: **[pendiente]**). Diccionario de datos: [`analisis/datos/DICCIONARIO_DE_DATOS.md`](analisis/datos/DICCIONARIO_DE_DATOS.md).

**Código en Zenodo:** DOI **[pendiente]** (se genera al publicar una *release* con la integración GitHub-Zenodo; los metadatos están en `.zenodo.json` y `CITATION.cff`).

## Estructura

| Ruta | Contenido |
| --- | --- |
| `main.tex` | Documento principal: título, autores, resumen, puntos destacados y orden de los apartados |
| `main_anonimo.tex` | Versión anónima para la revisión doble ciego: archivo aparte, sin autores ni filiaciones, con el mismo título, texto, figuras y bibliografía |
| `S2_metodos_y_codigo.tex` | Material suplementario S2 (ver [`suplementario/`](suplementario/README.md)) |
| `cas-sc.cls`, `cas-common.sty` | Plantilla Elsevier CAS v2.3, copiada aquí para que Overleaf compile con la misma versión que en local |
| `estilo-redar.sty` | Ajustes sobre la plantilla Elsevier CAS (`cas-sc`): castellano, Roboto, citas en superíndice, interlineado 1,5, números de línea |
| `secciones/` | Un archivo por apartado (`introduccion`, `metodos`, `resultados`, `discusion`, `declaraciones`), el título, el resumen y los puntos destacados (comunes a las dos versiones) |
| `flotantes/` | Tabla 1 y figuras 1-4 con sus pies |
| `figuras/` | Figuras en PDF vectorial (los TIFF y EPS para el envío están en la carpeta del proyecto) y resumen gráfico |
| `bibliografia.bib` | Las 30 referencias, con clave `autoraño` (p. ej., `\cite{madrid2024}`) |
| `suplementario/` | S1 (LEEME y script para empaquetarlo) y piezas del S2 |
| `analisis/` | Código del reanálisis, del apéndice S2, de las figuras y del resumen gráfico, y resultados agregados |
| `CITATION.cff`, `.zenodo.json` | Cómo citar el repositorio; metadatos para Zenodo |

## Compilar

En Overleaf: compilador **pdfLaTeX** (el de por defecto) y documento principal `main.tex`. En local: `latexmk -pdf main.tex`. La clase `cas-sc` va en el repositorio (v2.3); el estilo `vancouver` viene en TeX Live (y en Overleaf).

- **Citas:** `\cite{clave}` justo detrás del signo de puntuación o del autor (`Wang et al.\cite{wang2023} obtienen`). Salen en superíndice, ordenadas y agrupadas (18-20).
- **Versión anónima:** en Overleaf, *Menu → Main document → `main_anonimo.tex`* y *Recompile*; para volver, *Main document → `main.tex`*. Es un archivo aparte que no contiene autores, filiaciones, correo ni contribuciones; además oculta el centro, el código del CEIm y las declaraciones que identifican (van en la primera página). Los autores se editan solo en `main.tex`; el resto, en `secciones/` y `flotantes/`, vale para las dos. Para una frase que cambie entre versiones: `\anonimizar{texto normal}{texto anónimo}`.
- **Formato:** la guía de REDAR pide el envío en Word. Este LaTeX sirve para escribir y revisar; el paquete en Word se genera aparte.

## Reproducir el análisis

Requisitos: Python ≥ 3.10 (pandas, numpy, scikit-learn, scipy, statsmodels, joblib, matplotlib) y R ≥ 4 (caret, randomForest).

1. Copia la base en `analisis/code/ecoaerea.csv` (`.gitignore` impide subirla).
2. Desde `analisis/code/`, ejecuta los scripts en orden, de `00_folds.py` a `14_figura_fe_errores.py`. El detalle, los tiempos y las salidas están en [`analisis/README_original.md`](analisis/README_original.md) y en el apartado de reproducción del apéndice S2.
3. El apéndice S2 se construye con `python3 analisis/apendice/build_pdf.py` (pandoc y Playwright para Node).

`analisis/fe_de_errores/` contiene el código del artículo de 2024 con la fórmula del modelo combinado corregida.

## Licencias

- **Código** (`analisis/`, `estilo-redar.sty`): MIT, ver [`LICENSE`](LICENSE).
- **Base de datos** (Zenodo, acceso restringido): CC BY-NC 4.0.
- **Texto del manuscrito y figuras:** no se licencian aquí; los derechos se rigen por el acuerdo de publicación con la revista.
