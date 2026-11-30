# Databricks notebook source
# MAGIC %md
# MAGIC # 04 · Validación de la carga
# MAGIC Comprueba que el resultado es coherente. Si falla algo, la tarea lanza una excepción y el job queda en error.
# MAGIC Los resultados se guardan en `silver.validaciones` para tener historial.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.text("carga", "carga_1")
dbutils.widgets.text("umbral_rechazo", "0.01")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
umbral = float(dbutils.widgets.get("umbral_rechazo"))

from pyspark.sql import functions as F
spark.sql(f"USE CATALOG {catalogo}")

def valor(sql):
    return spark.sql(sql).first()[0]

# COMMAND ----------

checks = []

def check(nombre, ok, detalle):
    checks.append((carga, nombre, bool(ok), str(detalle)))

# 1. Cuadre bronze = válidos + rechazados (por fuente, en esta carga)
for fuente in ["clientes", "pedidos", "envios"]:
    m = spark.sql(f"SELECT * FROM silver.metricas_calidad WHERE fuente='{fuente}' AND carga='{carga}' ORDER BY fecha DESC LIMIT 1").first()
    bronze = valor(f"SELECT count(*) FROM bronze.{fuente}_raw WHERE _carga = '{carga}'")
    if m is None:
        check(f"{fuente}: métricas registradas", bronze == 0, f"bronze={bronze}, sin métricas")
        continue
    check(f"{fuente}: bronze cuadra con lo leído", m.leidos == bronze, f"bronze={bronze} leidos={m.leidos}")
    ratio = m.rechazados / m.leidos if m.leidos else 0
    check(f"{fuente}: rechazos <= {umbral:.0%}", ratio <= umbral, f"{m.rechazados}/{m.leidos} = {ratio:.4%}")

# 2. Claves únicas en silver
for tabla, clave in [("pedidos", "pedido_id"), ("envios", "pedido_id")]:
    dup = valor(f"SELECT count(*) FROM (SELECT {clave} FROM silver.{tabla} GROUP BY {clave} HAVING count(*) > 1)")
    check(f"silver.{tabla}: sin duplicados", dup == 0, f"claves repetidas={dup}")

# 3. SCD2: una sola versión actual por cliente
dup = valor("SELECT count(*) FROM (SELECT cliente_id FROM silver.clientes WHERE es_actual GROUP BY cliente_id HAVING count(*) > 1)")
check("silver.clientes: una versión actual por cliente", dup == 0, f"clientes con varias actuales={dup}")

# 4. Gold cuadra con silver
s, g = valor("SELECT count(*) FROM silver.pedidos"), valor("SELECT count(*) FROM gold.fact_pedidos")
check("gold.fact_pedidos = silver.pedidos (filas)", s == g, f"silver={s} gold={g}")
s, g = valor("SELECT round(sum(importe),2) FROM silver.pedidos"), valor("SELECT round(sum(importe_total),2) FROM gold.mart_ventas_mensuales")
check("importe total gold = silver", abs(s - g) < 1, f"silver={s} gold={g}")

# COMMAND ----------

res = spark.createDataFrame(checks, "carga string, comprobacion string, ok boolean, detalle string").withColumn("fecha", F.current_timestamp())
res.write.mode("append").saveAsTable("silver.validaciones")
display(res)

fallos = [c for c in checks if not c[2]]
if fallos:
    raise Exception(f"Validación fallida en {carga}: " + "; ".join(f"{c[1]} ({c[3]})" for c in fallos))
print("Todas las comprobaciones OK")
