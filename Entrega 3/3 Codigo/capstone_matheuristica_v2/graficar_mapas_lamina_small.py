import sys, pickle, pandas as pd, networkx as nx, osmnx as ox
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
sys.path.insert(0, ".")
from matheuristica.config import Config
from matheuristica import datos as dm
I, S, D, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
cfg = Config(); import os; T = os.environ.get("TIPO", "big"); BD = "base_v2" if T == "big" else "base_small"
cfg.tipo_instancia, cfg.hoja_instancia, cfg.semana = T, f"Instancia {I}", S
inst = dm.cargar(cfg); C = inst.coords
G = pickle.load(open("data/grafo_santiago", "rb"))
B = pd.read_csv(f"outputs/{BD}/rutas_BASE_{T}_Instancia{I}_semana{S}.csv"); B = B[B.dia == D]
H = pd.read_csv(f"outputs/rutas_{T}_Instancia{I}_semana{S}.csv"); H = H[H.dia == D]
import numpy as np
NID = list(G.nodes); NX = np.array([G.nodes[n]["x"] for n in NID]); NY = np.array([G.nodes[n]["y"] for n in NID])
snap, tramo = {}, {}
def nodo(n):
    if n not in snap:
        i = int(np.argmin(((NX - C[n][1]) * 0.83) ** 2 + (NY - C[n][0]) ** 2)); snap[n] = NID[i]
    return snap[n]
def camino(a, b):
    k = (nodo(a), nodo(b))
    if k not in tramo:
        try: p = nx.shortest_path(G, k[0], k[1], weight="travel_time")
        except nx.NetworkXNoPath: p = list(k)
        tramo[k] = [(G.nodes[x]["x"], G.nodes[x]["y"]) for x in p]
    return tramo[k]
def rutas(R):
    out = []
    for (v, b), g in R.groupby(["vehiculo", "base"]):
        n = [b] + g.sort_values("orden").nodo.tolist() + [b]
        n = [x for x in n if x in C]
        pts = []
        for a, c in zip(n[:-1], n[1:]):
            if a != c: pts += camino(a, c)
        out.append((v, pts))
    return out
nodos = set(B.nodo) | set(H.nodo) | set(B.base) | set(H.base)
xs = [C[n][1] for n in nodos if n in C]; ys = [C[n][0] for n in nodos if n in C]
pad = 0.008
x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
fondo = []
for u, v, d in G.edges(data=True):
    hw = d.get("highway"); hw = hw[0] if isinstance(hw, list) else hw
    if hw in ("motorway", "trunk", "primary", "secondary", "motorway_link", "trunk_link"):
        fondo.append([(G.nodes[u]["x"], G.nodes[u]["y"]), (G.nodes[v]["x"], G.nodes[v]["y"])])
for nombre, R, col in [("base", B, "#8b95a7"), ("metodo", H, "#13a59b")]:
    fig = plt.figure(figsize=(3, 3 * (y1 - y0) / ((x1 - x0) * 0.83)), dpi=320)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / 0.83); ax.axis("off")
    ax.add_collection(LineCollection(fondo, colors="#e6ebf2", linewidths=0.3, zorder=1))
    PAL = [matplotlib.colormaps["tab20"](i) for i in range(0, 20, 2)] + [matplotlib.colormaps["tab20"](i) for i in range(1, 20, 2)] + [matplotlib.colormaps["Dark2"](i) for i in range(8)] + [matplotlib.colormaps["Set1"](i) for i in range(9)]
    COL = {v: PAL[i % len(PAL)] for i, v in enumerate(sorted(set(B.vehiculo) | set(H.vehiculo)))}
    for v, pts in rutas(R):
        if len(pts) > 1:
            ax.plot(*zip(*pts), color=COL[v], lw=2.4, alpha=0.95, solid_capstyle="round", zorder=2)
    par = R[~R.nodo.isin(R.base)]
    ax.scatter([C[n][1] for n in par.nodo.unique()], [C[n][0] for n in par.nodo.unique()], s=9, c="white", edgecolors="#334155", linewidths=0.8, zorder=3)
    bs = R.base.unique()
    ax.scatter([C[b][1] for b in bs], [C[b][0] for b in bs], s=48, marker="s", c="#15284b", edgecolors="white", linewidths=0.5, zorder=4)
    fig.savefig(f"{OUT}/mapa_{nombre}.png", transparent=True); plt.close(fig)
print("veh", B.vehiculo.nunique(), H.vehiculo.nunique(), "sol", B.solicitud.nunique(), H.solicitud.nunique(), "bases", len(B.base.unique()), len(H.base.unique()))
