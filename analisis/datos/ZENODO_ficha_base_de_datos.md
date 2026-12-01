# Ficha de Zenodo para la base de datos (borrador para subir a mano)

Depósito aparte del código, con **acceso restringido**: Zenodo publica la ficha y el DOI, y el archivo solo se entrega a quien lo solicite y tú apruebes.

**Pasos:** zenodo.org → *New upload* → subir `ecoaerea.csv` y `DICCIONARIO_DE_DATOS.md` → rellenar con lo de abajo → *Access*: **Restricted** → *Publish*. Después, copia el DOI en el README del repositorio, en el texto del artículo (Material suplementario S1) y en `CITATION.cff`.

| Campo de Zenodo | Valor propuesto |
| --- | --- |
| Resource type | Dataset |
| Title | Base de datos de la cohorte ECOAEREA: exploración física y ecografía de la vía aérea para predecir la laringoscopia difícil (n = 400) |
| Creators | Madrid-Vázquez, Lucas (HU Fundación Jiménez Díaz) · Casans-Francés, Rubén (ORCID 0000-0002-0620-9871) · Gómez-Ríos, Manuel Ángel (ORCID 0000-0002-0183-1098) · Cabrera-Sucre, M. L.\* · Granacher, P. P.\* · Muñoz-Alameda, Luis Enrique (ORCID 0000-0002-2986-289X) |
| Description | Ver abajo |
| Version | 1.0 |
| Language | Spanish |
| Keywords | vía aérea difícil; laringoscopia; Cormack-Lehane; ecografía de la vía aérea; exploración física; predicción |
| Related works | *Is described by* 10.1016/j.redar.2023.12.002 (artículo original de 2024) · *Is supplement to* [DOI del nuevo original, cuando exista] · *Is referenced by* [DOI del código en Zenodo] |
| Access | Restricted. Condiciones: ver abajo |
| License | Creative Commons Attribution Non Commercial 4.0 International (CC BY-NC 4.0) |
| Funding | Ninguna |

\* Falta su nombre completo: en el artículo de 2024 solo constan las iniciales. Al ser los datos del estudio original, propongo que figuren sus 6 autores en el orden del artículo de 2024; si preferís otro criterio, cambiadlo.

## Description (texto propuesto)

Base de datos seudonimizada de una cohorte prospectiva de 400 pacientes adultos (ASA I-III) sometidos a cirugía electiva con intubación orotraqueal mediante laringoscopia directa en el Hospital Universitario Fundación Jiménez Díaz (Madrid, España) entre junio de 2019 y noviembre de 2021. Incluye variables de exploración física de la vía aérea (Mallampati, distancia tiromentoniana, test de la mordida, circunferencia cervical), características del paciente (edad, sexo, índice de masa corporal, apnea obstructiva del sueño), 3 distancias ecográficas de los tejidos blandos cervicales anteriores y el grado de Cormack-Lehane (50 pacientes con grado ≥ III). Una fila por paciente, sin identificadores directos ni fechas, y sin datos ausentes. El diccionario de datos describe cada variable.

El estudio fue aprobado por el Comité de Ética de la Investigación con medicamentos del Hospital Universitario Fundación Jiménez Díaz (código PIC142-19_FJD) y registrado en ClinicalTrials.gov (NCT04816435). Los datos se publicaron por primera vez en Madrid-Vázquez et al., Rev Esp Anestesiol Reanim. 2024;71:563-9, y se reanalizan en [referencia del nuevo original].

## Condiciones de acceso (texto propuesto)

El acceso se concede a investigadores para fines de investigación sin ánimo de lucro, previa solicitud a través de Zenodo en la que se indique la afiliación, el objetivo del análisis y el compromiso de: 1) no intentar identificar a ningún paciente; 2) no redistribuir los datos, y 3) citar el artículo original y este conjunto de datos. Las solicitudes las revisa el autor de correspondencia (R. Casans-Francés).

## Antes de publicar

- [ ] Confirmar con el CEIm que la publicación con acceso restringido está cubierta (la modificación no sustancial del 1 de diciembre de 2026 declara la base de S1).
- [x] Licencia: CC BY-NC 4.0 (decidida el 1 de diciembre de 2026).
- [ ] Decidir el orden de autores.
- [ ] Revisar que la base no tenga fechas, números de historia ni texto libre (la versión actual no los tiene).
