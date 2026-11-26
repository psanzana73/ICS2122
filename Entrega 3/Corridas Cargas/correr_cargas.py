"""Corre la sensibilidad de tamaño de cargas (Entrega 3, G12).

Uso:   python correr_cargas.py            (2 corridas en paralelo)
       python correr_cargas.py --procesos 1   (si el computador es lento o se calienta)

Hace tres cosas:
  1. Caso base para cada escenario y semana (segundos).
  2. Matheurística para cada escenario y semana (unos 25 min cada una).
  3. Junta todos los resultados en resultados_cargas.zip para mandarlos.

Es reanudable: si se corta, se vuelve a correr el mismo comando y salta lo que ya terminó.
"""
import argparse
import subprocess
import sys
import zipfile
from pathlib import Path

ESCENARIOS = ["cargas-25", "cargas+25", "cargas+50"]
SEMANAS = [(7, 4), (10, 3)]          # semana mediana y semana de mayor demanda

ap = argparse.ArgumentParser()
ap.add_argument("--procesos", type=int, default=2)
ap.add_argument("--hilos", type=int, default=2)
a = ap.parse_args()

try:
    import gurobipy
    gurobipy.Model().dispose()
except Exception as e:
    sys.exit(f"Gurobi no funciona en este computador. Revisa la licencia (paso 2 del instructivo).\n{e}")

print("Paso 1 de 3. Caso base")
for e in ESCENARIOS:
    for i, s in SEMANAS:
        subprocess.run([sys.executable, "caso_base_2.py", "--tipo", "big", "--instancias", str(i),
                        "--semanas", str(s), "--escenario", e, "--salida", "outputs/sens_base"], check=True)

print("Paso 2 de 3. Matheurística (lo largo)")
with open("tareas_cargas.txt", "w") as f:
    for e in ESCENARIOS:
        for i, s in SEMANAS:
            f.write(f"big {i} {s} {e}\n")
subprocess.run([sys.executable, "-u", "correr_paralelo.py", "--lista", "tareas_cargas.txt",
                "--procesos", str(a.procesos), "--", "--hilos", str(a.hilos)], check=True)

print("Paso 3 de 3. Juntando resultados")
archivos = [p for p in Path("outputs").rglob("*") if p.is_file() and "cargas" in p.name]
with zipfile.ZipFile("resultados_cargas.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in archivos:
        z.write(p)
kpis = [p for p in archivos if p.name.startswith("kpis_") and "BASE" not in p.name]
print(f"Listo. {len(kpis)} de {len(ESCENARIOS) * len(SEMANAS)} corridas de la matheurística terminadas.")
print("Manda el archivo resultados_cargas.zip al grupo.")
