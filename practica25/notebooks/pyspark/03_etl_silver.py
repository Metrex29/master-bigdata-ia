# Databricks notebook source
# Notebook: etl_silver (versión PySpark)
# Esperado: silver.ventas ~1800 de 2000 tras quitar NULL, negativos, duplicados y fechas malas

# COMMAND ----------

# Celda 1
from pyspark.sql.functions import col, trim, to_date, when, round, year, month, quarter, dayofweek
catalog = spark.sql("SELECT current_catalog()").first()[0]
print("=== SILVER: Limpieza y estandarización ===")

# COMMAND ----------

# Celda 2 - Leer Bronze
dfVentasBronze    = spark.table(f"{catalog}.bronze.ventas")
dfClientesBronze  = spark.table(f"{catalog}.bronze.clientes")
dfProductosBronze = spark.table(f"{catalog}.bronze.productos")

print(f"Bronze Ventas: {dfVentasBronze.count()}")
print(f"Bronze Clientes: {dfClientesBronze.count()}")
print(f"Bronze Productos: {dfProductosBronze.count()}")

# COMMAND ----------

# Celda 3 - Silver CLIENTES
dfClientesSilver = (dfClientesBronze
    .withColumn("cliente_id",     col("cliente_id").cast("int"))
    .withColumn("edad",           col("edad").cast("int"))
    .withColumn("activo",         col("activo").cast("boolean"))
    .withColumn("fecha_registro", to_date(col("fecha_registro"), "yyyy-MM-dd"))
    .withColumn("ciudad",         trim(col("ciudad")))
    .withColumn("segmento",       trim(col("segmento")))
    .drop("_ingesta_ts","_fuente")
    .filter(col("cliente_id").isNotNull() & col("edad").between(18,100)))

print(f"Silver Clientes: {dfClientesSilver.count()}")
display(dfClientesSilver.limit(5))

# COMMAND ----------

# Celda 4 - Silver PRODUCTOS
dfProductosSilver = (dfProductosBronze
    .withColumn("producto_id", col("producto_id").cast("int"))
    .withColumn("precio_base", col("precio_base").cast("double"))
    .withColumn("stock",       col("stock").cast("int"))
    .withColumn("nombre",      trim(col("nombre")))
    .withColumn("categoria",   trim(col("categoria")))
    .drop("_ingesta_ts","_fuente")
    .filter(col("producto_id").isNotNull() & (col("precio_base") > 0)))

print(f"Silver Productos: {dfProductosSilver.count()}")
display(dfProductosSilver)

# COMMAND ----------

# Celda 5 - Silver VENTAS: filtrar inválidos
dfFiltradas = (dfVentasBronze
    .filter(col("cliente_id") != "NULL")
    .filter(col("cantidad").cast("int") > 0)
    .filter(col("precio_unitario").cast("double") > 0)
    .dropDuplicates(["venta_id"]))

print(f"Tras filtrar: {dfFiltradas.count()} (de {dfVentasBronze.count()})")

# COMMAND ----------

# Celda 6 - Silver VENTAS: normalizar fechas
dfFechas = (dfFiltradas
    .withColumn("fecha_ok",
        when(col("fecha").contains("/"), to_date(col("fecha"), "dd/MM/yyyy"))
        .otherwise(to_date(col("fecha"), "yyyy-MM-dd")))
    .filter(col("fecha_ok").isNotNull()))

print(f"Con fecha válida: {dfFechas.count()}")

# COMMAND ----------

# Celda 7 - Silver VENTAS: calcular importes
dfVentasSilver = (dfFechas
    .withColumn("cliente_id",      col("cliente_id").cast("int"))
    .withColumn("producto_id",     col("producto_id").cast("int"))
    .withColumn("cantidad",        col("cantidad").cast("int"))
    .withColumn("precio_unitario", col("precio_unitario").cast("double"))
    .withColumn("descuento_pct",   col("descuento").cast("double"))
    .withColumn("importe_bruto",     round(col("cantidad") * col("precio_unitario"), 2))
    .withColumn("importe_descuento", round(col("importe_bruto") * col("descuento_pct") / 100.0, 2))
    .withColumn("importe_neto",      round(col("importe_bruto") - col("importe_descuento"), 2))
    .withColumn("anyo",       year(col("fecha_ok")))
    .withColumn("mes",        month(col("fecha_ok")))
    .withColumn("trimestre",  quarter(col("fecha_ok")))
    .withColumn("dia_semana", dayofweek(col("fecha_ok")))
    .select(
        "venta_id", col("fecha_ok").alias("fecha"),
        "anyo", "mes", "trimestre", "dia_semana",
        "cliente_id", "producto_id",
        "cantidad", "precio_unitario", "descuento_pct",
        "importe_bruto", "importe_descuento", "importe_neto",
        "canal", "estado", "_ingesta_fecha"))

print(f"Silver Ventas: {dfVentasSilver.count()} registros")
display(dfVentasSilver.limit(10))

# COMMAND ----------

# Celda 8 - Guardar Silver en Unity Catalog
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.silver")

dfVentasSilver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.silver.ventas")
dfClientesSilver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.silver.clientes")
dfProductosSilver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.silver.productos")

print("Tablas Silver en Unity Catalog:")
spark.sql(f"SHOW TABLES IN {catalog}.silver").show()

# COMMAND ----------

# Celda 9 - Informe de calidad de datos
bronzeTotal = dfVentasBronze.count()
silverTotal = spark.table(f"{catalog}.silver.ventas").count()
eliminados  = bronzeTotal - silverTotal

print("=" * 55)
print("INFORME DE CALIDAD — VENTAS")
print("=" * 55)
print(f"  Bronze (entrada): {bronzeTotal:6d}  (100.0%)")
print(f"  Silver (salida):  {silverTotal:6d}  ({silverTotal*100.0/bronzeTotal:.1f}%)")
print(f"  Eliminados:       {eliminados:6d}  ({eliminados*100.0/bronzeTotal:.1f}%)")
print("=" * 55)

spark.sql(f"""
  SELECT mes, COUNT(*) as ventas, ROUND(SUM(importe_neto),2) as facturacion
  FROM {catalog}.silver.ventas
  GROUP BY mes ORDER BY mes
""").show()
