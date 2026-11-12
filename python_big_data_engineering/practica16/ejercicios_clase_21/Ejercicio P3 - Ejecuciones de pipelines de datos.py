"""Ejercicio propuesto P3 - Análisis de ejecuciones de pipelines de datos
Informe de las ejecuciones correctas de varios pipelines ETL con lambda,
filter(), map(), reduce() y sorted(), sin modificar los registros originales."""

from functools import reduce

ejecuciones = [
    {"pipeline": "ventas", "duracion_min": 18, "registros": 12000, "estado": "ok"},
    {"pipeline": "clientes", "duracion_min": 32, "registros": 8000, "estado": "ok"},
    {"pipeline": "inventario", "duracion_min": 12, "registros": 0, "estado": "error"},
    {"pipeline": "facturas", "duracion_min": 45, "registros": 15000, "estado": "ok"},
    {"pipeline": "devoluciones", "duracion_min": 26, "registros": 4000, "estado": "ok"},
    {"pipeline": "proveedores", "duracion_min": 15, "registros": 0, "estado": "error"},
]

# 1. ejecuciones exitosas
exitosas = list(filter(lambda e: e["estado"] == "ok", ejecuciones))

# 2. lentas: mas de 25 minutos (segundo filter, sobre las exitosas)
lentas = list(filter(lambda e: e["duracion_min"] > 25, exitosas))

# 3. transformacion con map: diccionarios nuevos con la duracion en segundos
transformadas = list(map(lambda e: {
    "pipeline": e["pipeline"],
    "duracion_min": e["duracion_min"],
    "duracion_seg": e["duracion_min"] * 60,
    "registros": e["registros"],
}, exitosas))

# 4. y 5. totales con reduce
total_registros = reduce(lambda acumulado, e: acumulado + e["registros"], exitosas, 0)
total_minutos = reduce(lambda acumulado, e: acumulado + e["duracion_min"], exitosas, 0)

# 6. de mayor a menor duracion
ordenadas = sorted(exitosas, key=lambda e: e["duracion_min"], reverse=True)

# 7. informe
print("Ejecuciones exitosas:", len(exitosas))
print("Pipelines lentos:", [e["pipeline"] for e in lentas])
print()
print("Ejecuciones transformadas:")
for e in transformadas:
    print(" ", e)
print()
print("Total de registros procesados:", total_registros)
print("Tiempo total de procesamiento:", total_minutos, "min")
print("Orden por duración:", [e["pipeline"] for e in ordenadas])
