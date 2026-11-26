# Figura de ventanas de retiro (informe, Capítulo de datos; misma cifra que la lámina 8).
# python figura_ventanas.py --informe "../Informe Final/latex"
import argparse, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, ".")
from matheuristica.config import Config
from matheuristica import datos as dm

ap = argparse.ArgumentParser(); ap.add_argument("--informe", default="."); a = ap.parse_args()
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
GRUPOS = [("1 hora o menos", lambda w: w <= 60), ("75 min", lambda w: w == 75), ("90 min", lambda w: w == 90),
          ("105 a 120 min", lambda w: (w >= 105) & (w <= 120)), ("3,5 horas o más", lambda w: w >= 210)]
COLORES = ["#9a3412", "#ea580c", "#fb923c", "#fed7aa", "#e5e7eb"]
filas = {}
for T in ("big", "small"):
    w = []
    for I in range(1, 11):
        for S in range(1, 5):
            c = Config(); c.tipo_instancia, c.hoja_instancia, c.semana = T, f"Instancia {I}", S; c.usar_osmnx = False
            w += [s.fin_pickup - s.ini_pickup for s in dm.cargar(c).solicitudes]
    w = np.array(w)
    p = [100 * f(w).mean() for _, f in GRUPOS]
    assert abs(sum(p) - 100) < 0.5, (T, p)
    filas[T.upper()] = p
    print(T, len(w), [round(x, 1) for x in p], "menos de 90 min %.1f" % (100 * (w < 90).mean()))
fig, ax = plt.subplots(figsize=(7.2, 2.1))
for y, (nom, p) in enumerate([("SMALL", filas["SMALL"]), ("BIG", filas["BIG"])]):
    x = 0
    for (lab, _), c, v in zip(GRUPOS, COLORES, p):
        ax.barh(y, v, left=x, color=c, edgecolor="white", height=0.62, label=lab if y == 0 else None)
        if v >= 6:
            ax.text(x + v / 2, y, f"{v:.0f} %", ha="center", va="center", fontsize=9,
                    color="white" if c in COLORES[:2] else "#1f2937")
        x += v
ax.set_yticks([0, 1]); ax.set_yticklabels(["SMALL", "BIG"]); ax.set_xlim(0, 100)
ax.set_xlabel("% de los retiros de las 40 semanas")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(ncol=5, frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1)
fig.tight_layout()
out = Path(a.informe) / "figures" / "fig_ventanas.png"
fig.savefig(out, dpi=200); print("ok", out)
