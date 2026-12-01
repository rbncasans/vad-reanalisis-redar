# Material suplementario

| Archivo | Qué es | Cómo se genera |
| --- | --- | --- |
| **S1** (`Material_suplementario_S1.zip`) | Código, base de datos, particiones y resultados | `bash suplementario/S1/crear_S1.sh` desde la raíz, con la base copiada en `analisis/code/` y los scripts ya ejecutados |
| **S2** (`S2_metodos_y_codigo.pdf`) | Métodos detallados, resultados completos y código íntegro | Compilar `S2_metodos_y_codigo.tex` (en la raíz) con pdfLaTeX |

## S2 en LaTeX

- `S2_metodos_y_codigo.tex` (en la raíz, para que Overleaf encuentre las rutas) contiene el texto. Se convirtió una vez desde `analisis/apendice/Apendice_S2_metodos.md`; desde ahora se edita aquí.
- `suplementario/S2/cabecera_S2.tex`: preámbulo propio (Roboto, figuras S1 y S2, código).
- `suplementario/S2/tabla_S6.tex`: la tabla S6 apaisada.
- El código íntegro del final se lee directamente de `analisis/code/`, así que siempre coincide con el que se ejecuta.
- Las figuras S1 y S2 son `analisis/results/figS1_delta_auc.png` y `figS2_curva_aprendizaje.png`.

## Qué del S1 no está en GitHub

- `ecoaerea.csv`, la base de pacientes: va en el S1 que se envía a la revista y en Zenodo con acceso restringido.
- Las predicciones por paciente (`oof_*.csv`, `pred_promediadas.csv`; unos 38 MB): las regenera el código y van en el S1.

El resto del S1 (código, particiones, LEEME y resultados agregados) sí está en el repositorio. El S1 completo de la versión actual está también en la carpeta del proyecto.
