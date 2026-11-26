"""Revalida rutas_*.csv contra la matriz de tiempos (independiente del Evaluador).

Revisa, para cada vehículo-día: llegada a cada parada >= fin de la anterior + viaje,
primera parada alcanzable saliendo a las 08:00, retorno <= 17:00 + 120 min.
Revisa además, por hub y día, que las transferencias no superen la capacidad diaria
del hub en operaciones y en unidades (hoja Transferencias del archivo transversal).
Uso: python revalidar_rutas.py <carpeta_outputs> <matriz.npz> [archivo_transversal.xlsx]
"""
import sys, glob, os, re
import numpy as np, pandas as pd

out, npz = sys.argv[1], sys.argv[2]
tx = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(npz), "set_datos_transversal.xlsx")
H = pd.read_excel(tx, sheet_name="Transferencias").set_index("transfer_id")
hub_malos = 0
z = np.load(npz, allow_pickle=True)
idx = {k: i for i, k in enumerate(z["ids"])}
T = z["t"]
INI, FIN_DURO, EPS = 480, 1020 + 120, 0.15  # 0,15 min: los CSV redondean a 0,1 min
tot = malos = 0
peores = []
for f in sorted(glob.glob(os.path.join(out, "rutas_*big_*.csv")) + sorted(glob.glob(os.path.join(out, "rutas_*small_*.csv")))):
    name = os.path.basename(f)
    m = re.search(r"congestion(\d+)", name)
    fac = 1 + int(m[1]) / 100 if m else 1.0
    ini_jornada = 420 if "jornada7" in name else INI
    if "base_en_" in name or "tam" in name:
        continue  # nodos nuevos / alias: no están en la matriz original
    df = pd.read_csv(f)
    errs = 0
    for (d, v), g in df.sort_values(["dia", "vehiculo", "orden"]).groupby(["dia", "vehiculo"]):
        base = g["base"].iloc[0]
        nodos = list(g["nodo"]); ini = list(g["inicio_servicio_min"]); fin = list(g["fin_servicio_min"])
        if any(n not in idx for n in nodos + [base]):
            continue
        t = lambda a, b: T[idx[a], idx[b]] * fac
        if ini[0] + EPS < ini_jornada + t(base, nodos[0]):
            errs += 1
        for i in range(1, len(nodos)):
            hueco = ini[i] - (fin[i - 1] + t(nodos[i - 1], nodos[i]))
            if hueco < -EPS:
                errs += 1; peores.append((round(hueco, 2), name, d, v))
        if fin[-1] + t(nodos[-1], base) > FIN_DURO + EPS:
            errs += 1
    # capacidad de hubs: cada plan de transferencia es una operación con toda la cantidad
    tr = df[df["plan"].astype(str).str.contains("#T:") & (df["tipo"] == "retiro")]
    tr = tr[tr["tramo"].astype(str).str.endswith(".A")]
    if len(tr):
        tr = tr.assign(hub=tr["plan"].str.split(":").str[1])
        for (d, h), g in tr.groupby(["dia", "hub"]):
            if len(g) > H.loc[h, "daily_capacity_count"] or g["cantidad"].sum() > H.loc[h, "daily_capacity_quantity"]:
                hub_malos += 1; errs += 1
                print(f"{name}: hub {h} día {d} con {len(g)} operaciones y {g['cantidad'].sum()} unidades")
    tot += 1; malos += errs > 0
    if errs: print(f"{name}: {errs} violaciones de tiempo de viaje")
print(f"archivos revisados: {tot}; con violaciones: {malos}; hub-días sobre su capacidad: {hub_malos}")
for p in sorted(peores)[:10]: print("  peor:", p)
