"""Sensibilidad al tamaño de las cargas (escenarios cargas-25, cargas+25, cargas+50).

Lee los kpis de ambos métodos y escribe la tabla del informe.

    python analisis_cargas.py --latex "../Informe Final/latex/tablas/cargas.tex"
"""
import argparse
from pathlib import Path

import pandas as pd

from matheuristica import escenarios
from matheuristica.config import Config
from matheuristica.datos import cargar

ESC = [None, "cargas-25", "cargas+25", "cargas+50"]
NOMBRE = {None: "Datos originales", "cargas-25": "Cargas $-25$\\,\\%",
          "cargas+25": "Cargas $+25$\\,\\%", "cargas+50": "Cargas $+50$\\,\\%"}
SEMANAS = [(7, 4), (10, 3)]   # semana mediana y de mayor demanda


def leer(f):
    return pd.to_numeric(pd.read_csv(f, index_col=0)["valor"], errors="coerce").to_dict()


def pct_no_cabe(i, w, esc):
    # solicitudes que no caben ni en el vehículo compatible más grande (hay que dividirlas)
    cfg = Config(tipo_instancia="big", hoja_instancia=f"Instancia {i}", semana=w)
    inst = cargar(cfg)
    escenarios.aplicar(esc, inst, cfg)
    n = 0
    for s in inst.solicitudes:
        caps = [v.capacidad for v in inst.vehiculos.values()
                if v.id in s.vehiculos and s.clase in v.clases_compatibles]
        n += s.cantidad > max(caps)
    return 100 * n / len(inst.solicitudes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--latex", default=None)
    a = ap.parse_args()
    filas = []
    for esc in ESC:
        for i, w in SEMANAS:
            suf = f"_esc-{esc}" if esc else ""
            m = leer(Path("outputs") / f"kpis_big_Instancia{i}_semana{w}{suf}.csv")
            b = leer(Path("outputs/sens_base") / f"kpis_BASE_big_Instancia{i}_semana{w}{suf}.csv")
            filas.append(dict(esc=esc, semana=f"I{i}S{w}", no_cabe=pct_no_cabe(i, w, esc),
                              divididas=m["solicitudes_divididas"], furgones=m["veh_FURGON_FRIO"],
                              km=m["distancia_total_km"] / 1000, ext=m["solicitudes_externalizadas"],
                              costo=m["costo_total"] / 1e6,
                              ahorro=100 * (1 - m["costo_total"] / b["costo_total"])))
    df = pd.DataFrame(filas)
    print(df.round(2).to_string())
    if a.latex:
        def par(sub, col, fmt):
            return " / ".join(format(v, fmt) for v in sub[col]).replace(".", ",")
        lineas = []
        for esc in ESC:
            sub = df[df.esc.isna()] if esc is None else df[df.esc == esc]
            celdas = [NOMBRE[esc], par(sub, "no_cabe", ".1f"), par(sub, "divididas", ".0f"),
                      par(sub, "furgones", ".0f"), par(sub, "km", ".1f"), par(sub, "ext", ".0f"),
                      par(sub, "costo", ".2f"), par(sub, "ahorro", ".1f")]
            lineas.append(" & ".join(celdas) + " \\\\")
        Path(a.latex).write_text("\n".join(lineas) + "\n")


if __name__ == "__main__":
    main()
