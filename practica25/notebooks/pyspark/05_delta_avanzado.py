# Databricks notebook source
# Notebook: delta_avanzado (versión PySpark)
# Esperado: historial con versión 0, MERGE sobre V5/V12/V23, OPTIMIZE y el inventario de las 10 tablas

# COMMAND ----------

# Celda 1 - Time Travel
from pyspark.sql.functions import col
catalog = spark.sql("SELECT current_catalog()").first()[0]

spark.sql(f"DESCRIBE HISTORY {catalog}.silver.ventas") \
    .select("version","timestamp","operation") \
    .show(10, truncate=False)

# COMMAND ----------

# Celda 2 - Leer versión anterior
dfV0     = spark.read.option("versionAsOf", 0).table(f"{catalog}.silver.ventas")
dfActual = spark.table(f"{catalog}.silver.ventas")

print(f"Versión 0: {dfV0.count()} registros")
print(f"Versión actual: {dfActual.count()} registros")

# COMMAND ----------

# Celda 3 - MERGE
from delta.tables import DeltaTable

actualizaciones = spark.createDataFrame(
    [("V5", "Completado"), ("V12", "Completado"), ("V23", "Devuelto")],
    ["venta_id", "nuevo_estado"])

deltaTabla = DeltaTable.forName(spark, f"{catalog}.silver.ventas")

(deltaTabla.alias("origen")
    .merge(actualizaciones.alias("upd"), "origen.venta_id = upd.venta_id")
    .whenMatchedUpdate(set={"estado": "upd.nuevo_estado"})
    .execute())

print("MERGE ejecutado")
spark.table(f"{catalog}.silver.ventas") \
    .filter(col("venta_id").isin("V5","V12","V23")) \
    .select("venta_id","estado").show()

# COMMAND ----------

# Celda 4 - OPTIMIZE
spark.sql(f"OPTIMIZE {catalog}.silver.ventas")
print("OPTIMIZE ejecutado")
spark.sql(f"DESCRIBE DETAIL {catalog}.silver.ventas") \
    .select("format","numFiles","sizeInBytes") \
    .show(truncate=False)

# COMMAND ----------

# Celda 5 - Inventario completo del Delta Lake
print("=" * 65)
print("INVENTARIO COMPLETO DEL DELTA LAKE — TechVentas S.L.")
print("=" * 65)

tablas = [
    ("Bronze", "ventas",             f"{catalog}.bronze.ventas"),
    ("Bronze", "clientes",           f"{catalog}.bronze.clientes"),
    ("Bronze", "productos",          f"{catalog}.bronze.productos"),
    ("Silver", "ventas",             f"{catalog}.silver.ventas"),
    ("Silver", "clientes",           f"{catalog}.silver.clientes"),
    ("Silver", "productos",          f"{catalog}.silver.productos"),
    ("Gold",   "ventas_mensual_cat", f"{catalog}.gold.ventas_mensual_categoria"),
    ("Gold",   "kpi_segmento",       f"{catalog}.gold.kpi_segmento"),
    ("Gold",   "ranking_productos",  f"{catalog}.gold.ranking_productos"),
    ("Gold",   "ventas_canal",       f"{catalog}.gold.ventas_canal"),
]

for capa, nombre, tabla in tablas:
    n = spark.table(tabla).count()
    print(f"  [{capa:<6}] {nombre:<24}  → {n:6d} registros")
print("=" * 65)
