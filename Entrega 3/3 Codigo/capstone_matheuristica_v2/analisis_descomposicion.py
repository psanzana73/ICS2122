"""Descomposición del ahorro: cuánto aporta el VND sobre el caso base y cuánto la coordinación.

Para cada semana compara tres costos:
  - caso base (outputs/base_v2 o outputs/base_small),
  - caso base mejorado con VND, que main.py usa como punto de partida (línea
    "[inicial] caso base + VND como punto de partida" del log),
  - solución final de la matheurística.
Imprime promedios, rangos e intervalos de confianza de 95 % (t de Student).

Con --informe <carpeta Fuente LaTeX> escribe además tablas/estadistica_vnd.tex, las dos
filas "Solo el aporte sobre el caso base mejorado con VND" de la Tabla 7.4. En esas filas
las columnas "Semanas con ahorro" y "Valor p" van con "--": el signo está garantizado por
diseño, porque el maestro parte del caso base mejorado con VND y nunca empeora.

    python analisis_descomposicion.py
    python analisis_descomposicion.py --informe "../../1 Informe final/Fuente LaTeX"
"""
import argparse
import glob
import os
import re
import statistics as st

import pandas as pd

T975_39 = 2.0227   # t de Student, 39 grados de libertad


def costo(f):
  return float(pd.read_csv(f, index_col=0)["valor"]["costo_total"])


def coma(x, dec=1):
  return f"{x:.{dec}f}".replace(".", ",")


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("--informe", default=None, help="carpeta Fuente LaTeX; si se da, escribe tablas/estadistica_vnd.tex")
  args = ap.parse_args()

  filas = {}
  for tipo, carpeta_base in [("big", "outputs/base_v2"), ("small", "outputs/base_small")]:
    vnd, coord, total = [], [], []
    for log in sorted(glob.glob(f"outputs/log_{tipo}_Instancia*_semana?.txt")):
      tag = re.search(r"log_(\w+_Instancia\d+_semana\d)\.txt", log)[1]
      m = re.search(r"caso base \+ VND como punto de partida: \$([\d,]+)", open(log, encoding="utf-8").read())
      if not m:
        continue
      base = costo(f"{carpeta_base}/kpis_BASE_{tag}.csv")
      ini = float(m[1].replace(",", ""))
      fin = costo(f"outputs/kpis_{tag}.csv")
      vnd.append(100 * (1 - ini / base))
      total.append(100 * (1 - fin / base))
      coord.append(total[-1] - vnd[-1])
    print(f"\n{tipo.upper()} ({len(total)} semanas)")
    for nombre, x in [("ahorro total (%)", total), ("VND sobre el caso base (%)", vnd),
                      ("coordinación (puntos)", coord)]:
      m, h = st.mean(x), T975_39 * st.stdev(x) / len(x) ** 0.5
      print(f"  {nombre:28s} media {m:5.2f}  IC95 [{m - h:5.2f}; {m + h:5.2f}]  "
            f"rango {min(x):5.2f} a {max(x):5.2f}  t = {m / (st.stdev(x) / len(x) ** 0.5):.1f}")
    m, sd = st.mean(coord), st.stdev(coord)
    h = T975_39 * sd / len(coord) ** 0.5
    filas[tipo] = (f"{tipo.upper()} & {len(coord)} & {coma(m)} & [{coma(m - h)}; {coma(m + h)}] & "
                   f"{coma(m / (sd / len(coord) ** 0.5))} & -- & -- \\\\")

  if args.informe:
    salida = os.path.join(args.informe, "tablas", "estadistica_vnd.tex")
    with open(salida, "w", encoding="utf-8") as f:
      f.write(filas["small"] + "\n" + filas["big"] + "\n")
    print(f"\nescrito {salida}")


if __name__ == "__main__":
  main()
