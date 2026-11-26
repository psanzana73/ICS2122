"""Figura del apéndice: rutas de los vehículos de una base en un día de la solución de la matheurística.

Las paradas se unen con líneas rectas (el recorrido real sigue la red vial).

    python figura_rutas_dia.py --instancia 7 --semana 4 --dia 2 --base B_MACUL \
        --salida "../Informe Final/latex/figures/fig_rutas_dia.png"
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from matheuristica.config import Config
from matheuristica.datos import cargar

def nombre(veh):
    """FURGON_FRIO_05 -> Furgón frío 05."""
    tipo, num = veh.rsplit("_", 1)
    return {"FURGON_FRIO": "Furgón frío", "VAN_FRIO": "Van fría", "VAN_GENERAL": "Van general"}.get(tipo, tipo) + " " + num


COLORES = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#8c564b"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instancia", type=int, default=7)
    ap.add_argument("--semana", type=int, default=4)
    ap.add_argument("--dia", type=int, default=2)
    ap.add_argument("--base", default="B_MACUL")
    ap.add_argument("--salida", default="fig_rutas_dia.png")
    a = ap.parse_args()

    inst = cargar(Config(tipo_instancia="big", hoja_instancia=f"Instancia {a.instancia}", semana=a.semana))
    xy = {k: (lon, lat) for k, (lat, lon) in inst.coords.items()}
    for b in inst.bases.values():
        xy[b.id] = (b.lon, b.lat)

    d = pd.read_csv(f"outputs/rutas_big_Instancia{a.instancia}_semana{a.semana}.csv")
    d = d[(d.dia == a.dia) & (d.base == a.base)].sort_values(["vehiculo", "orden"])

    fig, ax = plt.subplots(figsize=(7.5, 6))
    for b in inst.bases.values():                       # todas las bases, de fondo
        ax.plot(b.lon, b.lat, "s", color="0.75", ms=6, zorder=1)
    for c, (veh, g) in zip(COLORES, d.groupby("vehiculo")):
        nodos = [a.base] + list(g.nodo) + [a.base]
        xs, ys = zip(*(xy[n] for n in nodos))
        ax.plot(xs, ys, "-", color=c, lw=1.4, alpha=0.85, zorder=2,
                label=f"{nombre(veh)} ({len(g) // 2} tramos)")
        ret = g[g.tipo == "retiro"]
        ent = g[g.tipo == "entrega"]
        ax.plot([xy[n][0] for n in ret.nodo], [xy[n][1] for n in ret.nodo], "o", color=c, ms=5, zorder=3)
        ax.plot([xy[n][0] for n in ent.nodo], [xy[n][1] for n in ent.nodo], "^", color=c, ms=6,
                mfc="white", zorder=3)
    bx, by = xy[a.base]
    ax.plot(bx, by, "s", color="black", ms=10, zorder=4)
    ax.annotate(a.base.replace("B_", "Base ").replace("_", " ").title(), (bx, by),
                xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.plot([], [], "o", color="0.3", label="Retiro")
    ax.plot([], [], "^", color="0.3", mfc="white", label="Entrega")
    ax.plot([], [], "s", color="0.75", label="Otras bases")
    ax.set_xlabel("Longitud")
    ax.set_ylabel("Latitud")
    ax.set_aspect(1 / 0.83)                              # corrige la escala a la latitud de Santiago
    ax.legend(fontsize=8, loc="best")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(a.salida, dpi=200)


if __name__ == "__main__":
    main()
