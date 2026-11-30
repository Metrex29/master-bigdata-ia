"""Genera docs/arquitectura.png  (python docs/diagrama_arquitectura.py)"""
import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(16, 8.6), dpi=150)
ax.set_xlim(0, 160)
ax.set_ylim(0, 86)
ax.axis("off")


def caja(x, y, w, h, titulo, lineas, color, borde):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5",
                                fc=color, ec=borde, lw=1.6))
    ax.text(x + w / 2, y + h - 2.6, titulo, ha="center", va="top", fontsize=11.5, weight="bold", color="#1b1b1b")
    for i, l in enumerate(lineas):
        ax.text(x + 1.6, y + h - 7.2 - i * 3.1, l, ha="left", va="top", fontsize=8.8, color="#333", family="DejaVu Sans Mono")


def flecha(x1, y1, x2, y2, texto=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#555"))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.4, texto, ha="center", fontsize=8.5, color="#555", style="italic")


ax.text(80, 83.5, "Proyecto DP-750 · Pedidos, clientes y envíos en Azure Databricks (serverless + Unity Catalog)",
        ha="center", fontsize=14, weight="bold")

# Origen
caja(2, 44, 25, 32, "Origen", ["samples.tpch", "750k clientes", "7,5M pedidos", "30M líneas", "", "generar_datos.py", "carga_1 / 2 / 3"],
     "#eef2f7", "#7a8ba3")
caja(2, 8, 25, 30, "Landing (volumen)", ["bronze.landing/", " clientes/*.csv", " pedidos/*.parquet", " envios/*.json", "", "_checkpoints/", "_esquemas/"],
     "#eef2f7", "#7a8ba3")
flecha(14.5, 44, 14.5, 38.6, "")

# Capas
caja(35, 8, 30, 68, "Bronze", ["Auto Loader", "(availableNow)", "", "clientes_raw", "pedidos_raw", "envios_raw", "",
                                "+ _archivo", "+ _carga", "+ _fecha_ingesta", "+ _rescued_data", "", "schema drift ->", "  rescue"],
     "#f6e3d3", "#b8733a")
caja(73, 8, 36, 68, "Silver", ["reglas de calidad (src/calidad.py)", "deduplicación por clave", "", "clientes   MERGE SCD2",
                                "pedidos    MERGE SCD1", "envios     MERGE SCD1", "           + integridad ref.", "",
                                "rechazos (motivo)", "metricas_calidad", "validaciones"],
     "#e6e9ee", "#7d8794")
caja(117, 30, 40, 46, "Gold", ["dim_cliente  (máscara tel.)", "dim_fecha", "fact_pedidos", "", "mart_ventas_mensuales",
                                "mart_rendimiento_envios", "mart_top_clientes", "  (filtro de fila)", "", "lineas_pedido",
                                "  (liquid clustering)"],
     "#fbf0c9", "#c9a227")
caja(117, 8, 40, 17, "Consumo", ["SQL warehouse / consultas", "GRANT SELECT gold", "  -> account users"], "#e3f1e6", "#4f9a5f")

flecha(27.6, 23, 34.4, 23, "")
flecha(65.6, 42, 72.4, 42, "")
flecha(109.6, 52, 116.4, 52, "")
flecha(137, 29.6, 137, 25.6, "")

# Orquestación
ax.add_patch(FancyBboxPatch((35, 0.2), 122, 5, boxstyle="round,pad=0.3,rounding_size=1", fc="#e8e4f7", ec="#6a5acd", lw=1.4))
ax.text(96, 2.7, "Lakeflow Job (Asset Bundle):  tests -> ingesta_bronze -> silver_clientes | silver_pedidos -> silver_envios -> gold -> validacion",
        ha="center", va="center", fontsize=9, color="#3a2e8a")

ax.text(80, 79.5, "Unity Catalog: catálogo proyecto_dp750_carlos  ·  esquemas bronze / silver / gold", ha="center", fontsize=10, color="#555")

salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arquitectura.png")
plt.savefig(salida, bbox_inches="tight", facecolor="white")
print(salida)
