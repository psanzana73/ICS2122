"""Tiempo de espera por vehículo-día (llega antes de que abra la ventana).
Uso: python espera_kpi.py <outputs> <matriz.npz>"""
import sys, glob, os
import numpy as np, pandas as pd
out, npz = sys.argv[1], sys.argv[2]
z = np.load(npz, allow_pickle=True); idx = {k: i for i, k in enumerate(z["ids"])}; T = z["t"]
def espera(f):
    df = pd.read_csv(f); tot = 0.0; vd = 0
    for _, g in df.sort_values(["dia", "vehiculo", "orden"]).groupby(["dia", "vehiculo"]):
        n = list(g["nodo"]); i = list(g["inicio_servicio_min"]); fn = list(g["fin_servicio_min"])
        tot += sum(max(0.0, i[k] - (fn[k-1] + T[idx[n[k-1]], idx[n[k]]])) for k in range(1, len(n)))
        vd += 1
    return tot, vd
for etiqueta, patron in [("matheuristica", "rutas_big_Instancia*_semana?.csv"), ("caso base", "base_v2/rutas_BASE_big_Instancia*_semana?.csv")]:
    fs = sorted(glob.glob(os.path.join(out, patron)))
    r = [espera(f) for f in fs]
    E = sum(a for a, _ in r); V = sum(b for _, b in r)
    print(f"{etiqueta}: {len(fs)} semanas, espera media {E/V:.1f} min por vehículo-día, {E/len(fs)/60:.0f} h por semana")
