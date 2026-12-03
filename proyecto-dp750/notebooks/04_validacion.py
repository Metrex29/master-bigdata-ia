# Databricks notebook source
# MAGIC %md
# MAGIC # 04 · Validación de la carga
# MAGIC Se ejecuta dos veces en el job:
# MAGIC - `fase = silver`, **antes de gold**: cuadre con bronze, umbral de rechazos y claves únicas.
# MAGIC   Si falla, el job se detiene y gold no se recalcula: los datos de consumo se quedan como estaban.
# MAGIC - `fase = gold`, al final: gold cuadra con silver.
# MAGIC
# MAGIC Si falla algo, la tarea lanza una excepción y el job queda en error. Los resultados se guardan en `silver.validaciones`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
dbutils.widgets.text("carga", "carga_1")
dbutils.widgets.text("umbral_rechazo", "0.05")
dbutils.widgets.dropdown("fase", "silver", ["silver", "gold"])
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
umbral = float(dbutils.widgets.get("umbral_rechazo"))
fase = dbutils.widgets.get("fase")

from pyspark.sql import functions as F
spark.sql(f"USE CATALOG {catalogo}")

def valor(sql):
    return spark.sql(sql).first()[0]

# COMMAND ----------

checks = []

def check(nombre, ok, detalle):
    checks.append((carga, fase, nombre, bool(ok), str(detalle)))

if fase == "silver":
    # 1. Cuadre bronze = leídos y umbral de rechazos (por fuente, en esta carga)
    for fuente in ["juegos", "resenas"]:
        m = spark.sql(f"SELECT * FROM silver.metricas_calidad WHERE fuente='{fuente}' AND carga='{carga}'").first()
        bronze = valor(f"SELECT count(*) FROM bronze.{fuente}_raw WHERE _carga = '{carga}'")
        if m is None:
            check(f"{fuente}: métricas registradas", bronze == 0, f"bronze={bronze}, sin métricas")
            continue
        check(f"{fuente}: bronze cuadra con lo leído", m.leidos == bronze, f"bronze={bronze} leidos={m.leidos}")
        ratio = m.rechazados / m.leidos if m.leidos else 0
        check(f"{fuente}: rechazos <= {umbral:.0%}", ratio <= umbral, f"{m.rechazados}/{m.leidos} = {ratio:.2%}")

    # 2. Claves únicas en silver
    dup = valor("SELECT count(*) FROM (SELECT resena_id FROM silver.resenas GROUP BY resena_id HAVING count(*) > 1)")
    check("silver.resenas: sin duplicados", dup == 0, f"claves repetidas={dup}")

    # 3. SCD2: una sola versión actual por juego y sin huecos en las fechas
    dup = valor("SELECT count(*) FROM (SELECT appid FROM silver.juegos WHERE es_actual GROUP BY appid HAVING count(*) > 1)")
    check("silver.juegos: una versión actual por juego", dup == 0, f"juegos con varias actuales={dup}")
    mal = valor("SELECT count(*) FROM silver.juegos WHERE NOT es_actual AND valido_hasta IS NULL")
    check("silver.juegos: versiones cerradas con valido_hasta", mal == 0, f"versiones mal cerradas={mal}")

else:
    # 4. Gold cuadra con silver
    s, g = valor("SELECT count(*) FROM silver.resenas"), valor("SELECT count(*) FROM gold.fact_resenas")
    check("gold.fact_resenas = silver.resenas (filas)", s == g, f"silver={s} gold={g}")
    s = valor("SELECT count_if(recomendado) FROM silver.resenas")
    g = valor("SELECT sum(positivas) FROM gold.mart_resenas_mensuales")
    check("reseñas positivas gold = silver", s == g, f"silver={s} gold={g}")
    s = valor("SELECT count(*) FROM silver.juegos WHERE es_actual")
    g = valor("SELECT count(*) FROM gold.dim_juego WHERE es_actual")
    check("gold.dim_juego actuales = silver.juegos actuales", s == g, f"silver={s} gold={g}")

# COMMAND ----------

res = (spark.createDataFrame(checks, "carga string, fase string, comprobacion string, ok boolean, detalle string")
       .withColumn("fecha", F.current_timestamp()))
res.write.mode("append").saveAsTable("silver.validaciones")
display(res)

fallos = [c for c in checks if not c[3]]
if fallos:
    raise Exception(f"Validación fallida en {carga} ({fase}): " + "; ".join(f"{c[2]} ({c[4]})" for c in fallos))
print("Todas las comprobaciones OK")
