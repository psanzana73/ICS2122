#!/bin/bash
# Caso base de cada escenario de sensibilidad e infraestructura (una corrida por línea de los tareas_*.txt).
# Se corre desde la raíz del código:  bash scripts/caso_base_escenarios.sh
# Las semanas generadas por tamaño tienen su propio script: bash scripts/correr_tamanos.sh
PY=${PY:-.venv/bin/python}
for lista in tareas_sensibilidad.txt tareas_infraestructura.txt; do
  grep -v '^#' "$lista" | while read -r tipo i w e _; do
    [ -z "$tipo" ] && continue
    $PY caso_base_2.py --tipo "$tipo" --instancias "$i" --semanas "$w" --escenario "$e" \
        --salida outputs/sens_base > /dev/null 2>&1 || echo "falló el caso base de $tipo $i $w $e"
  done
done
echo "caso base de los escenarios listo"
