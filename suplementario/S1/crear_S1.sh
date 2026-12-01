#!/usr/bin/env bash
# Construye Material_suplementario_S1.zip a partir del repositorio.
# La base (ecoaerea.csv) y las predicciones por paciente no están en GitHub:
#   - copia la base en analisis/code/ecoaerea.csv
#   - ejecuta antes los scripts 00-13 (generan analisis/results/oof_*.csv, pred_promediadas.csv y las figuras)
# Uso, desde la raíz del repositorio:  bash suplementario/S1/crear_S1.sh
set -euo pipefail
cd "$(dirname "$0")/../.."
test -f analisis/code/ecoaerea.csv || { echo "Falta analisis/code/ecoaerea.csv (la base no está en GitHub)"; exit 1; }
tmp=$(mktemp -d); d="$tmp/Material_suplementario_S1"
mkdir -p "$d/code" "$d/results"
cp suplementario/S1/LEEME.md "$d/"
cp analisis/code/*.py analisis/code/*.R analisis/code/ecoaerea.csv analisis/code/folds.csv "$d/code/"
cp analisis/results/*.csv analisis/results/*.png "$d/results/" 2>/dev/null || true
for f in analisis/results/figura_articulo_*.{pdf,png,txt}; do [ -e "$f" ] && cp "$f" "$d/results/"; done
(cd "$tmp" && zip -qr Material_suplementario_S1.zip Material_suplementario_S1)
mv "$tmp/Material_suplementario_S1.zip" .
rm -rf "$tmp"
echo "Creado Material_suplementario_S1.zip (no lo subas a GitHub: contiene la base)"
