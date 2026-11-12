"""Ejercicio propuesto P2 - Procesamiento de pedidos de una tienda online
Pedidos completados, importe con IVA, facturación total y clasificación,
usando lambda, filter(), map() y reduce() sin modificar la lista original."""

from functools import reduce

pedidos = [
    {"pedido_id": "P001", "cliente": "Ana", "importe": 120.0, "estado": "completado"},
    {"pedido_id": "P002", "cliente": "Luis", "importe": 80.0, "estado": "pendiente"},
    {"pedido_id": "P003", "cliente": "Marta", "importe": 250.0, "estado": "completado"},
    {"pedido_id": "P004", "cliente": "Pedro", "importe": 60.0, "estado": "cancelado"},
    {"pedido_id": "P005", "cliente": "Lucía", "importe": 150.0, "estado": "completado"},
]

# 1. filter: solo los completados
completados = list(filter(lambda p: p["estado"] == "completado", pedidos))

# 2. map: diccionarios nuevos con el IVA (no se tocan los originales)
transformados = list(map(lambda p: {
    "pedido_id": p["pedido_id"],
    "cliente": p["cliente"],
    "importe_final": round(p["importe"] * 1.21, 2),
}, completados))

# 3. reduce: suma de importes finales, empezando en 0
facturacion_total = reduce(lambda acumulado, p: acumulado + p["importe_final"], transformados, 0)

# 4. lambda independiente para clasificar
clasificar = lambda importe: "Alto" if importe >= 200 else "Normal"
clasificaciones = list(map(clasificar, [p["importe_final"] for p in transformados]))

# 5. presentación
print("Pedidos completados:", len(completados))
for p in completados:
    print(f"  {p['pedido_id']} · {p['cliente']} · {p['importe']:.2f} €")
print()
print("Pedidos con IVA:")
for p in transformados:
    print(f"  {p['pedido_id']} · {p['cliente']} · {p['importe_final']:.2f} €")
print()
print("Clasificaciones:", clasificaciones)
print(f"Facturación total: {facturacion_total:.2f} €")
print()
# la lista original sigue igual
print("Pedidos originales sin cambios:", len(pedidos), "pedidos,", "importe_final" in pedidos[0])
