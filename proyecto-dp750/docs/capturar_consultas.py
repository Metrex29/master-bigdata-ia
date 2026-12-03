"""Ejecuta consultas en el SQL warehouse y guarda el resultado como imagen en capturas/.

Usa la Statement Execution API a través del Databricks CLI (perfil y warehouse por variables de entorno):
    DATABRICKS_CONFIG_PROFILE=steam WAREHOUSE_ID=<id> python docs/capturar_consultas.py 05 06 07
Sin argumentos genera todas las de la lista CONSULTAS.
"""
import json
import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
CAP = RAIZ / "capturas"
WH = os.environ["WAREHOUSE_ID"]
C = "proyecto_dp750_steam"

CONSULTAS = {
    "04_metricas_carga1": ("Métricas de calidad de la carga 1",
        f"SELECT fuente, carga, leidos, rechazados, duplicados, insertados, actualizados FROM {C}.silver.metricas_calidad WHERE carga='carga_1' ORDER BY fuente"),
    "05_rechazos_carga1": ("Motivos de rechazo de la carga 1",
        f"SELECT fuente, motivo, count(*) AS filas FROM {C}.silver.rechazos WHERE carga='carga_1' GROUP BY ALL ORDER BY fuente, filas DESC"),
    "06_validaciones_carga1": ("Comprobaciones de 04_validacion en la carga 1",
        f"SELECT fase, comprobacion, ok, detalle FROM {C}.silver.validaciones WHERE carga='carga_1' ORDER BY fecha, fase"),
    "08_metricas_carga2": ("Métricas de calidad de las cargas 1 y 2",
        f"SELECT fuente, carga, leidos, rechazados, duplicados, insertados, actualizados FROM {C}.silver.metricas_calidad WHERE carga IN ('carga_1','carga_2') ORDER BY carga, fuente"),
    "10_scd2_juegos": ("SCD2: dos juegos rebajados en la carga 2",
        f"SELECT appid, nombre, precio, valido_desde, valido_hasta, es_actual FROM {C}.silver.juegos "
        f"WHERE appid IN (SELECT appid FROM {C}.silver.juegos WHERE NOT es_actual AND precio > 20 ORDER BY appid LIMIT 2) ORDER BY appid, valido_desde"),
    "11_precio_en_carga": ("La reseña guarda el precio vigente cuando se cargó (juego_sk del SCD2)",
        f"SELECT j.nombre, f.fecha_creacion, f.juego_sk, f.precio_en_carga, j.precio AS precio_actual FROM {C}.gold.fact_resenas f "
        f"JOIN {C}.gold.dim_juego j ON j.appid = f.appid AND j.es_actual WHERE f.precio_en_carga <> j.precio ORDER BY f.fecha_creacion DESC LIMIT 8"),
    "12_historial_delta": ("DESCRIBE HISTORY silver.resenas: un MERGE por carga",
        f"SELECT version, timestamp, operation, operationMetrics.numTargetRowsInserted AS insertadas, "
        f"operationMetrics.numTargetRowsUpdated AS actualizadas FROM (DESCRIBE HISTORY {C}.silver.resenas) ORDER BY version"),
    "13_time_travel": ("Time travel: una reseña editada, antes (VERSION AS OF 1) y ahora",
        f"WITH r AS (SELECT min(resena_id) AS id FROM {C}.silver.resenas WHERE fecha_modificacion IS NOT NULL) "
        f"SELECT 'versión 1' AS momento, resena_id, recomendado, fecha_actualizacion FROM {C}.silver.resenas VERSION AS OF 1 WHERE resena_id = (SELECT id FROM r) "
        f"UNION ALL SELECT 'actual', resena_id, recomendado, fecha_actualizacion FROM {C}.silver.resenas WHERE resena_id = (SELECT id FROM r)"),
    "17_rechazos_carga3": ("Rechazos de la carga 3 (schema drift y datos inválidos)",
        f"SELECT fuente, motivo, count(*) AS filas, left(max(registro), 120) AS ejemplo FROM {C}.silver.rechazos WHERE carga='carga_3' GROUP BY fuente, motivo"),
    "18_validaciones_carga3": ("Comprobaciones de la carga 3: falla el umbral y gold no se recalcula",
        f"SELECT fase, comprobacion, ok, detalle FROM {C}.silver.validaciones WHERE carga='carga_3' ORDER BY fecha"),
    "20_mart_generos": ("gold.mart_valoracion_generos",
        f"SELECT genero_principal, juegos, resenas, pct_positivas, horas_medias, precio_medio_actual FROM {C}.gold.mart_valoracion_generos ORDER BY resenas DESC LIMIT 12"),
    "21_mart_mensual": ("gold.mart_resenas_mensuales agregado por año",
        f"SELECT anio, sum(resenas) AS resenas, round(100 * sum(positivas) / sum(resenas), 1) AS pct_positivas FROM {C}.gold.mart_resenas_mensuales GROUP BY anio ORDER BY anio"),
    "22_mart_top_juegos": ("gold.mart_top_juegos: género Action",
        f"SELECT ranking, nombre, desarrolladora, precio, resenas, pct_positivas FROM {C}.gold.mart_top_juegos WHERE genero_principal='Action' ORDER BY ranking"),
    "23_seguridad_antes": ("Seguridad: sin pertenecer a los grupos (máscara y filtro de fila activos)", f"SELECT current_user() AS usuario, is_member('pii_lectores') AS en_pii_lectores, is_member('analistas_global') AS en_analistas_global, "
        f"(SELECT usuario_hash FROM {C}.gold.fact_resenas WHERE resena_id = 54) AS usuario_resena_54, "
        f"(SELECT count(DISTINCT genero_principal) FROM {C}.gold.mart_top_juegos) AS generos_visibles, "
        f"(SELECT count(*) FROM {C}.gold.mart_top_juegos) AS filas_top_juegos"),
    "24_seguridad_despues": ("Seguridad: después de entrar en pii_lectores y analistas_global", f"SELECT current_user() AS usuario, is_member('pii_lectores') AS en_pii_lectores, is_member('analistas_global') AS en_analistas_global, "
        f"(SELECT usuario_hash FROM {C}.gold.fact_resenas WHERE resena_id = 54) AS usuario_resena_54, "
        f"(SELECT count(DISTINCT genero_principal) FROM {C}.gold.mart_top_juegos) AS generos_visibles, "
        f"(SELECT count(*) FROM {C}.gold.mart_top_juegos) AS filas_top_juegos"),
    "25_grants_gold": ("Permisos: account users solo lee gold; silver y bronze sin permisos",
        f"SHOW GRANTS ON SCHEMA {C}.gold"),
    "26_etiquetas_pii": ("Inventario de columnas etiquetadas como PII",
        f"SELECT catalog_name, schema_name, table_name, column_name, tag_value FROM system.information_schema.column_tags WHERE catalog_name='{C}' AND tag_name='pii'"),
}


def ejecutar(sql):
    body = json.dumps({"warehouse_id": WH, "statement": sql, "wait_timeout": "50s"})
    r = json.loads(subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--json", body],
                                  capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    while r["status"]["state"] in ("PENDING", "RUNNING"):
        time.sleep(3)
        r = json.loads(subprocess.run(["databricks", "api", "get", f"/api/2.0/sql/statements/{r['statement_id']}"],
                                      capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    if r["status"]["state"] != "SUCCEEDED":
        raise RuntimeError(r["status"])
    cols = [c["name"] for c in r["manifest"]["schema"]["columns"]]
    return cols, r.get("result", {}).get("data_array", []) or []


def imagen(nombre, titulo, sql, cols, filas):
    filas = [["" if v is None else str(v) for v in f] for f in filas] or [["(sin filas)"] + [""] * (len(cols) - 1)]
    alto = 0.9 + 0.3 * (len(filas) + 1)
    fig = plt.figure(figsize=(13, alto), dpi=130)
    fig.text(0.01, 1 - 0.2 / alto, titulo, fontsize=13, weight="bold", va="top")
    fig.text(0.01, 1 - 0.5 / alto, textwrap.shorten(sql, 240), fontsize=7, color="#555", family="DejaVu Sans Mono", va="top")
    ax = fig.add_axes([0.01, 0.04, 0.98, 1 - 0.85 / alto])
    ax.axis("off")
    largos = [max(len(str(c)), *(len(f[i]) for f in filas)) for i, c in enumerate(cols)]
    anchos = [min(max(l, 4), 60) for l in largos]
    total = sum(anchos)
    t = ax.table(cellText=filas, colLabels=cols, cellLoc="left", colLoc="left", bbox=[0, 0, 1, 1],
                 colWidths=[a / total for a in anchos])
    t.auto_set_font_size(False)
    t.set_fontsize(8.5)
    for (r, _), celda in t.get_celld().items():
        celda.set_edgecolor("#d0d4da")
        celda.PAD = 0.02
        if r == 0:
            celda.set_facecolor("#1b2430")
            celda.set_text_props(color="white", weight="bold")
        elif r % 2 == 0:
            celda.set_facecolor("#f3f5f8")
    fig.text(0.99, 0.005, "Resultado en wh-steam (SQL warehouse serverless) · Statement Execution API",
             fontsize=7, color="#888", ha="right")
    ruta = CAP / f"{nombre}.png"
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(ruta.name, len(filas), "filas")


for clave in sys.argv[1:] or CONSULTAS:
    nombre = next(k for k in CONSULTAS if k.startswith(clave))
    titulo, sql = CONSULTAS[nombre]
    imagen(nombre, titulo, sql, *ejecutar(sql))
