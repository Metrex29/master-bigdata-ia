"""Solucion ejecutable de los ejercicios 1-19 de la Practica 3."""

from pathlib import Path
import math
import random
import sys

import numpy as np
import pandas as pd


# Ejercicio 1
catalogo = [
    "Auriculares BT", 59.90, "Smartwatch S2", 149.00, "Tablet 10", 219.00,
    "Cargador USB-C", 18.50, "Cafetera Expres", 189.00, "Robot Aspirador", 279.00,
]
nombres = catalogo[::2]
precios = catalogo[1::2]
robot_posicion = catalogo.index("Robot Aspirador")
precio_robot = catalogo[robot_posicion + 1]
ultimos_tres_nombres = nombres[-3:]
print("E1:", len(catalogo), len(nombres), precio_robot, ultimos_tres_nombres)
print("Precio medio:", round(sum(precios) / len(precios), 2))


# Ejercicio 2
inventario = [
    ["ALM-NORTE", "Robot Aspirador", 34, 201.50],
    ["ALM-NORTE", "Monitor 27", 58, 142.00],
    ["ALM-SUR", "Silla Ergonomica", 12, 178.90],
    ["ALM-SUR", "Robot Aspirador", 7, 201.50],
    ["ALM-ESTE", "Cafetera Expres", 41, 131.20],
    ["ALM-ESTE", "Monitor 27", 25, 142.00],
]
valor_stock = [[fila[1], round(fila[2] * fila[3], 2)] for fila in inventario]
valor_total = round(sum(fila[1] for fila in valor_stock), 2)
stock_sur = inventario[2:4]
valor_sur = round(sum(fila[2] * fila[3] for fila in stock_sur), 2)
print("E2:", inventario[3][1], valor_stock, valor_total, valor_sur)


# Ejercicio 3
precios_originales = [59.90, 149.00, 219.00, 18.50, 189.00, 279.00]
precios_rebajados = precios_originales
precios_rebajados[0] = 49.90
print("E3 referencia compartida:", precios_originales, precios_rebajados)
precios_originales[0] = 59.90
copia_lista = list(precios_originales)
copia_slicing = precios_originales[:]
copia_lista[0] = 49.90
copia_slicing[1] = 129.00
for posicion in range(len(copia_lista)):
    copia_lista[posicion] = round(copia_lista[posicion] * 0.90, 2)
copia_lista.extend([12.50, 39.90])
copia_lista.insert(2, 99.90)
del copia_lista[4]
descartado = copia_lista.pop()
print("E3 copias:", precios_originales, copia_lista, copia_slicing, descartado)
print("IDs distintos:", id(precios_originales) != id(copia_lista), id(precios_originales) != id(copia_slicing))


# Ejercicio 4
cola = ["PED-10021", "PED-10807", "PED-10044", "PED-10812", "PED-10033", "PED-10008"]
cola_invertida = cola[::-1]
cola_ordenada = sorted(cola)
cola.sort(reverse=True)
atendidos = [cola.pop(0), cola.pop(0)]
cola.insert(0, "PED-99999")
porcentaje = round(len(atendidos) / (len(atendidos) + len(cola)) * 100, 1)
print("E4:", cola_invertida, cola_ordenada, atendidos, cola, porcentaje)


# Ejercicio 5

def calcular_importe(unidades, precio_unitario, descuento_pct=0):
    """Devuelve el importe neto redondeado a dos decimales."""
    bruto = unidades * precio_unitario
    return round(bruto * (1 - descuento_pct / 100), 2)


def resumen_pedido(unidades, precio_unitario, descuento_pct=0):
    """Devuelve importe bruto, ahorro e importe neto."""
    bruto = round(unidades * precio_unitario, 2)
    ahorro = round(bruto * descuento_pct / 100, 2)
    return bruto, ahorro, round(bruto - ahorro, 2)


pedidos = [(3, 59.90, 10), (1, 279.00, 0), (5, 18.50, 20), (2, 149.00, 5), (4, 89.90, 15)]
importe_bruto, ahorro, importe_neto = resumen_pedido(
    unidades=3, precio_unitario=59.90, descuento_pct=10
)
importes = [calcular_importe(*pedido) for pedido in pedidos]
print("E5:", importe_bruto, ahorro, importe_neto, max(importes), min(importes), sorted(importes), len(importes))


# Ejercicio 6
skus_crudos = ["elc-0012-es", "HOG-0045-ES", "dep-0003-pt ", "ofi-0021-es", "ELC-0012-ES", "hog-0099-fr"]
skus_limpios = [sku.strip().upper() for sku in skus_crudos]
partes_sku = [sku.split("-") for sku in skus_limpios]
skus_es = [sku.replace("-", ".") for sku in skus_limpios if sku.split("-")[2] == "ES"]
print("E6:", skus_limpios, skus_limpios.count("ELC-0012-ES"), skus_limpios.index("OFI-0021-ES"), partes_sku)
print("SKUs ES:", skus_es, " | ".join(skus_es))


# Ejercicio 7
random.seed(42)
valoraciones = [random.randint(1, 5) for _ in range(10)]
root = math.sqrt(2809)
palets = math.ceil(1375 / 24)
sys.path.append(str(Path(__file__).parent / "src"))
from utilidades import clasificar_ticket, calcular_importe as calcular_importe_utilidad
print("E7:", root, palets, np.__version__, pd.__version__, valoraciones)
print(calcular_importe_utilidad(4, 89.90, 15), clasificar_ticket(305.66))


# Ejercicio 8
unidades = [3, 1, 5, 2, 4, 6, 2, 8, 3, 1]
precios = [59.90, 279.00, 18.50, 149.00, 89.90, 27.50, 219.00, 14.90, 64.00, 239.00]
try:
    lista_multiplicada = unidades * precios
except TypeError as error:
    lista_multiplicada = f"TypeError: {error}"
np_unidades = np.array(unidades)
np_precios = np.array(precios)
importes_np = np_unidades * np_precios
importes_con_logistica = importes_np * 1.04
array_mixto = np.array([1, "dos", 3.0, True])
print("E8:", lista_multiplicada, np_unidades.dtype, np_unidades.shape, np_precios.dtype, np_precios.shape)
print("Importes:", importes_np, importes_np.sum(), "mixto:", array_mixto, array_mixto.dtype)


# Ejercicio 9
caros = np_precios > 100
varias = np_unidades >= 2
seleccion = caros & varias
print("E9:", caros, np_precios[caros], caros.sum(), importes_np[caros].sum(), np.where(caros), importes_np[seleccion])


# Ejercicio 10
ventas_2d = np.array([
    [15200.50, 11800.25, 12950.00, 9870.40, 13400.10],
    [16840.75, 12310.60, 13480.90, 11020.35, 14100.80],
    [12535.72, 10663.06, 11221.59, 12673.08, 12334.38],
])
regiones = ["Norte", "Sur", "Este", "Oeste", "Centro"]
totales_trimestre = ventas_2d.sum(axis=1)
totales_region = ventas_2d.sum(axis=0)
prevision_t3 = ventas_2d[2] * 1.06
ventas_con_prevision = np.vstack([ventas_2d, prevision_t3])
print("E10:", ventas_2d.shape, ventas_2d.ndim, ventas_2d.size)
print("T2:", ventas_2d[1], "Centro:", ventas_2d[:, 4], "T3-Este:", ventas_2d[2, 2])
print("Totales:", totales_trimestre, totales_region, regiones[np.argmax(totales_region)])


# Ejercicio 11
rng = np.random.default_rng(2024)
temperatura = rng.normal(68, 6.5, 500)
vibracion = np.abs(rng.normal(2.4, 0.8, 500))
media = temperatura.mean()
mediana = np.median(temperatura)
desviacion = temperatura.std()
telemetria = np.column_stack((temperatura, vibracion))
correlacion = np.corrcoef(temperatura, vibracion)
umbral = media + 2 * desviacion
superan_umbral = temperatura > umbral
print("E11:", media, mediana, desviacion, temperatura.min(), temperatura.max())
print("Percentiles vibracion:", np.percentile(vibracion, [25, 50, 75, 95]))
print("Shape/correlacion:", telemetria.shape, correlacion)
print("Sobre umbral:", superan_umbral.sum(), round(superan_umbral.mean() * 100, 2), "%")


# Ejercicio 12
tarifas_envio = {"Norte": 4.95, "Sur": 5.50, "Este": 5.20, "Oeste": 6.10, "Centro": 3.90}
tarifas_envio["Insular"] = 9.80
tarifas_envio["Oeste"] = 5.95
del tarifas_envio["Sur"]
for region, tarifa in tarifas_envio.items():
    print(f"{region} -> {tarifa:.2f} EUR")
red_logistica = {
    "Norte": {"almacen": "ALM-NORTE", "tarifa": 4.95, "entrega_h": 24},
    "Este": {"almacen": "ALM-ESTE", "tarifa": 5.20, "entrega_h": 48},
    "Centro": {"almacen": "ALM-CENTRO", "tarifa": 3.90, "entrega_h": 24},
    "Oeste": {"almacen": "ALM-OESTE", "tarifa": 5.95, "entrega_h": 48},
}
print("E12 entrega Este:", red_logistica["Este"]["entrega_h"])


# Ejercicios 13-18 requieren los CSV originales del enunciado.
base = Path(__file__).parent
rutas = [base / "data" / nombre for nombre in ("ventas_retail.csv", "empleados.csv", "sensores_planta.csv")]
if all(ruta.exists() for ruta in rutas):
    almacenes = pd.DataFrame({
        "codigo": ["ALM-NORTE", "ALM-SUR", "ALM-ESTE", "ALM-OESTE", "ALM-CENTRO"],
        "ciudad": ["Bilbao", "Sevilla", "Valencia", "Vigo", "Madrid"],
        "m2": [4200, 3100, 3800, 2600, 6500],
        "operarios": [48, 31, 39, 22, 74],
    }).set_index("codigo")
    ventas = pd.read_csv(rutas[0])
    empleados = pd.read_csv(rutas[1], index_col="id_empleado")
    sensores = pd.read_csv(rutas[2])

    print("E13 shapes:", ventas.shape, empleados.shape, sensores.shape)
    print(ventas.head(8), ventas.tail(3), sep="\n")
    print(ventas.isna().sum())

    salario_serie = empleados["salario_base"]
    salario_dataframe = empleados[["salario_base"]]
    seleccion_empleados = empleados[["departamento", "ciudad", "salario_base"]]
    filas_10_15 = empleados[10:16]
    empleado_1042 = empleados.loc["EMP-1042"]
    empleados_seleccionados = empleados.loc[["EMP-1005", "EMP-1020", "EMP-1099"], ["departamento", "modalidad"]]
    iloc_seleccion = empleados.iloc[:3, [2, 5]]
    nombre_bonus = empleados.loc[:, ["nombre", "bonus_pct"]]
    print("E14 tipos:", type(salario_serie), type(salario_dataframe))
    print(empleado_1042, empleados_seleccionados, iloc_seleccion, nombre_bonus, sep="\n")

    ventas["importe_bruto"] = ventas["unidades"] * ventas["precio_unitario"]
    ventas["importe_neto"] = (ventas["importe_bruto"] * (1 - ventas["descuento_pct"] / 100)).round(2)
    ventas["ticket_medio"] = (ventas["importe_neto"] / ventas["unidades"]).round(2)
    facturacion_region = ventas.groupby("region")["importe_neto"].sum().sort_values(ascending=False)
    resumen_categoria_canal = ventas.groupby(["categoria", "canal"], dropna=False).agg(
        importe_neto_medio=("importe_neto", "mean"), unidades_totales=("unidades", "sum")
    )
    top_productos = ventas.groupby("producto")["importe_neto"].sum().nlargest(5)
    ventas["satisfaccion"] = ventas["satisfaccion"].fillna(ventas["satisfaccion"].median())
    ventas["canal"] = ventas["canal"].fillna("Desconocido")
    output_dir = base / "outputs"
    output_dir.mkdir(exist_ok=True)
    facturacion_region.to_csv(output_dir / "facturacion_por_region.csv", header=["importe_neto"])
    print("E15:", facturacion_region, resumen_categoria_canal, top_productos, sep="\n")

    online = ventas[(ventas["canal"] == "Online") & (ventas["importe_neto"] > 500)]
    norte_centro = ventas[ventas["region"].isin(["Norte", "Centro"])]
    descuentos = ventas[ventas["descuento_pct"].between(10, 20)]
    electronica = ventas[(ventas["categoria"] == "Electronica") & (ventas["unidades"] > 2) & (ventas["descuento_pct"] != 0)]
    no_oficina = ventas[~ventas["categoria"].eq("Oficina")]
    online_query = ventas.query("canal == 'Online' and importe_neto > 500")
    senior_remoto = empleados[(empleados["departamento"] == "Ingenieria") & (empleados["modalidad"] == "Remoto") & (empleados["antiguedad_anios"] > 5)].sort_values("salario_base", ascending=False)
    senior_remoto.to_csv(output_dir / "ingenieria_remoto_senior.csv")
    print("E18 tamaños:", len(online), len(norte_centro), len(descuentos), len(electronica), len(no_oficina), len(online_query), len(senior_remoto))

    def nivel_riesgo(temperatura_c):
        if temperatura_c > 85:
            return "CRITICO"
        if temperatura_c > 76:
            return "ALTO"
        if temperatura_c > 70:
            return "MEDIO"
        return "BAJO"

    print("E17 pruebas:", [nivel_riesgo(valor) for valor in (92.5, 80.0, 72.3, 64.1)])
    sensores["riesgo"] = sensores["temperatura_c"].apply(nivel_riesgo)
    criticos = sensores[sensores["riesgo"] == "CRITICO"]
    print(sensores[["id_maquina", "temperatura_c", "riesgo"]].head())
    print(sensores["riesgo"].value_counts(), criticos["id_maquina"].value_counts(), sep="\n")
else:
    print("E13-E18 pendientes: copia los tres CSV originales dentro de practica03/data/.")


# Ejercicio 16
unidades = 6
precio = 149.0
descuento = 15
condicion_pedido = unidades > 4 and descuento >= 10
condicion_precio = precio < 50 or precio > 200
print("E16:", 2 < 3, "Norte" == "norte", True or False, 3 == 3.0, "Zapatilla" > "Mochila")
print(condicion_pedido, condicion_precio, not condicion_pedido)
temp = np.array([64.2, 88.1, 71.0, 92.5, 69.8])
vib = np.array([1.9, 3.4, 2.1, 4.0, 2.2])
print(np.logical_and(temp > 70, vib > 3), (temp > 70) & (vib > 3))


# Ejercicio 19
stock = 12
lote = 0
while stock < 60:
    lote += 1
    stock += 8
    print("Lote", lote, "stock:", stock)
for indice, region in enumerate(["Norte", "Sur", "Este", "Oeste", "Centro"]):
    print(indice, region)
