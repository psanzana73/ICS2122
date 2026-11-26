# Matheurística para la red semanal de transporte sanitario (G12)

ICS2122 Taller de Investigación Operativa (Capstone), proyecto P4.

Para cada semana, la herramienta decide qué vehículos contratar, en qué base ubicarlos, qué hubs habilitar,
cómo atender cada solicitud (directa, dividida, transferida o externalizada) y la ruta diaria de cada vehículo.
Usa GRASP + VND para generar rutas, un modelo maestro de particionamiento de conjuntos en Gurobi para elegir
entre ellas y generación de columnas con los precios duales del maestro. Se compara contra un caso base que
planifica con reglas.

## 1. Instalación

Requiere Python 3.11 o más nuevo y una licencia de Gurobi (la académica es gratis con el correo UC).

```bash
python3 -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

La licencia: crear una cuenta en gurobi.com con el correo UC, pedir una licencia "Academic WLS",
descargar `gurobi.lic` y dejarla en la carpeta personal (`~/gurobi.lic` en Mac, `C:\Users\<usuario>\gurobi.lic`
en Windows). Para comprobarla: `python -c "import gurobipy; gurobipy.Model()"` no debe mostrar errores.

Los datos van en `data/` y vienen incluidos (planillas de instancias, archivo transversal y la matriz de
tiempos y distancias ya calculada en `data/matriz_osmnx_120.npz`), así que no se necesita el grafo vial ni
`osmnx`. Los resultados de todas las corridas (`outputs/`) no se suben al repositorio por su tamaño; vienen
en el .zip de la entrega (carpeta 3 Codigo).

## 2. Uso

Una semana con la matheurística (BIG tarda unos 25 minutos; SMALL, menos):

```bash
python main.py --tipo big --instancia "Instancia 7" --semana 4 --hilos 2
```

El caso base para todas las semanas (segundos por semana):

```bash
python caso_base_2.py --tipo big --salida outputs/base_v2
```

Muchas semanas o escenarios en paralelo. Es reanudable: salta lo que ya tiene `outputs/kpis_*.csv`.

```bash
python correr_paralelo.py --tipo small --procesos 2 -- --hilos 2
python correr_paralelo.py --tipo big --instancias 7 --semanas 4 --escenarios demanda+10 sin_atraso --procesos 2 -- --hilos 2
python correr_paralelo.py --tipo big --instancias 3 --semanas 2 --semillas 1 2 3 --procesos 2 -- --hilos 2
```

También se puede pasar una lista de tareas, una por línea (`tipo instancia semana [escenario] [semilla]`):

```bash
python correr_paralelo.py --lista tareas_sensibilidad.txt --procesos 2 -- --hilos 2
```

`--pausa-min`, `--descanso-cada-min` y `--descanso-min` agregan pausas para no exigir el computador.

### Escenarios de sensibilidad (`--escenario`)

| Nombre | Cambio |
| --- | --- |
| `demanda+N`, `demanda-N` | N % más o menos solicitudes (por ejemplo `demanda+10`) |
| `flota-25` | Un cuarto menos de vehículos de cada tipo |
| `furgon+N` | N furgones fríos adicionales |
| `congestionN` | Tiempos de viaje N % más largos |
| `jornada7` | La jornada parte a las 07:00 |
| `sin_atraso` | Ninguna clase admite atraso |
| `penal_x2`, `penal_x05` | Costo de externalizar ×2 o ×0,5 |
| `bases_fijo_x2` | Costo fijo de las bases ×2 |
| `sin_<base>` | Cierra una base (`sin_talagante`, `sin_macul`, `sin_san_bernardo`, ...) |
| `hubs_todas` | Planes de transferencia para todas las solicitudes transferibles |
| `base_en_<punto>` | Abre una base nueva en un punto de transferencia (`base_en_providencia`, `base_en_centro`, ...) |
| `cap_bases+N`, `cap_bases-N` | Capacidad de cada base N % mayor o menor |
| `ventanas+N`, `ventanas-N` | Ventanas de retiro y entrega N minutos más anchas o angostas |
| `sin_division` | Ninguna solicitud se puede dividir |
| `cargas+N`, `cargas-N` | Cantidad de cada solicitud N % mayor o menor (mismas solicitudes) |

`--hubs-todas` en main.py equivale al escenario `hubs_todas`.

## 3. Salidas (`outputs/`)

Por cada corrida, con sufijo `<tipo>_Instancia<i>_semana<w>[_esc-<escenario>][_sem<semilla>]`:

- `kpis_*.csv`: costo desglosado e indicadores.
- `rutas_*.csv`, `posicionamiento_*.csv`, `coordinacion_*.csv`, `externalizadas_*.csv`: la solución.
- `traza_*.csv`: cota lineal, columnas y tiempos por vuelta.
- `log_*.txt`: el registro de la corrida, con la validación independiente al final.
- Las corridas de `outputs/` son del 7 de noviembre y se validaron con la versión anterior de
  `validacion.py` (sin hubs ni tiempos de viaje). Esos dos chequeos se hicieron después sobre
  los mismos resultados con `revalidar_rutas.py`. Volver a correr `main.py` aplica ya el validador completo.

Las corridas son deterministas: Gurobi se detiene por un límite de trabajo y no de tiempo, así que la misma
corrida da el mismo resultado en cualquier computador.

## 4. Reproducir el informe

Las listas de corridas están en la raíz, una por línea (`tipo instancia semana escenario [semilla]`):

| Archivo | Corridas |
| --- | --- |
| `tareas_sensibilidad.txt` | 72 escenarios de sensibilidad sobre semanas reales (Capítulo 8) |
| `tareas_infraestructura.txt` | 32 corridas de cierre de bases, base nueva y furgones (Sección 9.1) |
| `tareas_tamanos.txt` | 18 semanas generadas por tamaño (Sección 8.3) |
| `tareas_semillas.txt` | 12 corridas con semillas adicionales (Sección 7.5) |

```bash
python correr_paralelo.py --tipo big --procesos 2 -- --hilos 2          # 40 semanas BIG
python correr_paralelo.py --tipo small --procesos 2 -- --hilos 2        # 40 semanas SMALL
python correr_paralelo.py --lista tareas_sensibilidad.txt --procesos 2 -- --hilos 2
python correr_paralelo.py --lista tareas_infraestructura.txt --procesos 2 -- --hilos 2
python correr_paralelo.py --lista tareas_tamanos.txt --procesos 2 -- --hilos 2
python correr_paralelo.py --lista tareas_semillas.txt --procesos 2 -- --hilos 2
python caso_base_2.py --tipo big --salida outputs/base_v2
python caso_base_2.py --tipo small --salida outputs/base_small
bash scripts/caso_base_escenarios.sh                 # caso base de cada escenario
bash scripts/correr_tamanos.sh                       # semanas generadas por tamaño (ambos métodos)
python revalidar_rutas.py outputs data/matriz_osmnx_120.npz   # revalidación independiente
```

Qué genera cada tabla y figura del informe final. `<informe>` es la carpeta con la fuente LaTeX: en el .zip de la entrega, desde esta carpeta, es `"../../1 Informe final/Fuente LaTeX"`.

| Tabla o figura | Comando |
| --- | --- |
| Figuras 4.1, 4.3 y 4.4 (mapa, insumos, concurrencia) | `python figuras_datos.py` |
| Figura 4.2 (ventanas) | `python figura_ventanas.py` |
| Tablas 7.2 (indicadores), desglose y por instancia | `python analisis_resultados.py --math outputs --base outputs/base_v2 --out outputs/analisis` y luego `python tablas_latex.py --analisis outputs/analisis --out <informe>/tablas` |
| Figura del costo semanal y vehículos por base | `python analisis_resultados.py ...` (mismo comando) |
| Fila de espera por vehículo-día (Tabla 7.2) | `python espera_kpi.py outputs data/matriz_osmnx_120.npz` |
| Tabla 7.4 (filas de coordinación) y cifras 3,0 / 7,0 del ahorro | `python analisis_descomposicion.py --informe <informe>` |
| SMALL, escala, semillas, prueba pareada, sensibilidad, bases, furgones, tamaños | `python analisis_entrega3.py && python tablas_entrega3.py --informe <informe>` |
| Tamaño de las cargas (Tabla 8.2) | `python analisis_cargas.py --latex <informe>/tablas/cargas.tex` |
| Rutas de un día (apéndice) | `python figura_rutas_dia.py --salida <informe>/figures/fig_rutas_dia.png` |

Notas: la fila de espera de la Tabla 7.2 se agregó a mano a partir de la salida de `espera_kpi.py`; las filas
de coordinación de la Tabla 7.4 las escribe `analisis_descomposicion.py --informe` en `tablas/estadistica_vnd.tex`. En la tabla de sensibilidad, los cambios de costo de los
escenarios de ventanas y congestión se redondearon desde los kpis exactos (por eso pueden diferir en el último
decimal de lo que imprime `tablas_entrega3.py`, que redondea valores ya redondeados).

Los experimentos de calibración (Tabla C.3 del informe) están en `experimentos/` y se corren desde la
raíz como módulos, por ejemplo `python -m experimentos.experimento_grasp --instancia 10 --semana 1`.
Los scripts de lotes usados durante el proyecto están en `scripts/` y también se corren desde la raíz
(`bash scripts/correr_flota.sh`).

## 5. Estructura

| Archivo | Función |
| --- | --- |
| `matheuristica/datos.py`, `matriz.py` | Lectura de datos y matriz de tiempos |
| `matheuristica/planes.py` | Planes directos, de división y de transferencia |
| `matheuristica/ruta.py` | Evaluación y factibilidad de rutas |
| `matheuristica/heuristica.py` | GRASP + VND y pricing con duales |
| `matheuristica/maestro.py` | Modelo maestro y relajación lineal |
| `matheuristica/completar.py` | Post-optimización por inserción |
| `matheuristica/validacion.py` | Validación independiente de cada solución |
| `matheuristica/escenarios.py` | Escenarios de sensibilidad |
| `matheuristica/kpis.py` | Indicadores |
| `main.py` | Matheurística completa para una semana |
| `caso_base_2.py` | Caso base |
| `correr_paralelo.py` | Corridas en lote |
| `experimentos/` | Experimentos de calibración del informe |
| `scripts/` | Lotes de corridas usados en el proyecto |
| `revalidar_rutas.py` | Revalidación independiente: tiempos de viaje y capacidad de hubs desde los CSV y la matriz |
| `espera_kpi.py` | Tiempo de espera por vehículo-día de ambos métodos |
| `analisis_descomposicion.py` | Ahorro del VND sobre el caso base y de la coordinación |
| `tareas_*.txt` | Listas de corridas del informe |
