# Databricks notebook source
# MAGIC %md
# MAGIC # 00 · Generar los ficheros de entrada
# MAGIC Simula el sistema de origen de la tienda: deja ficheros en el volumen `bronze.landing`.
# MAGIC Parte de `samples.tpch` (750.000 clientes, 7,5 M pedidos, 30 M líneas) y mete errores a propósito.
# MAGIC
# MAGIC | Carga | Clientes (CSV) | Pedidos (Parquet) | Envíos (JSON) |
# MAGIC |---|---|---|---|
# MAGIC | carga_1 | todos + nulos, segmentos raros y duplicados | pedidos hasta 1997 + importes negativos, fechas nulas, duplicados | envíos de pedidos de 1997 + fechas incoherentes |
# MAGIC | carga_2 | 5.000 cambios, 1.000 nuevos, 300 repetidos sin cambio, 50 erróneos | pedidos de 1998 + 2.000 cambios de estado + 500 repetidos | envíos de 1998 + correcciones |
# MAGIC | carga_3 | columnas cambiadas (schema drift) | lote con importes negativos | — |
# MAGIC
# MAGIC Las filas "con error" se eligen con módulos sobre la clave, así el resultado es siempre el mismo.
# MAGIC Ojo: en TPC-H solo existen las claves de pedido con resto 1-7 módulo 32, por eso se usan los restos 3-7.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.dropdown("carga", "carga_1", ["carga_1", "carga_2", "carga_3"])
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
landing = f"/Volumes/{catalogo}/bronze/landing"
print(landing, carga)

# COMMAND ----------

from pyspark.sql import functions as F

clientes_src = spark.table("samples.tpch.customer").select(
    F.col("c_custkey").alias("cliente_id"),
    F.col("c_name").alias("nombre"),
    F.col("c_address").alias("direccion"),
    F.col("c_nationkey").alias("pais_id"),
    F.col("c_phone").alias("telefono"),
    F.col("c_acctbal").alias("saldo"),
    F.col("c_mktsegment").alias("segmento"),
)

pedidos_src = spark.table("samples.tpch.orders").select(
    F.col("o_orderkey").alias("pedido_id"),
    F.col("o_custkey").alias("cliente_id"),
    F.col("o_orderstatus").alias("estado"),
    F.col("o_totalprice").cast("double").alias("importe"),
    F.col("o_orderdate").alias("fecha_pedido"),
    F.col("o_orderpriority").alias("prioridad"),
    F.col("o_clerk").alias("empleado"),
)

# Un envío por pedido a partir de sus líneas
envios_src = (
    spark.table("samples.tpch.lineitem")
    .groupBy(F.col("l_orderkey").alias("pedido_id"))
    .agg(
        F.max("l_shipmode").alias("transportista"),
        F.min("l_shipdate").alias("fecha_envio"),
        F.max("l_commitdate").alias("fecha_compromiso"),
        F.max("l_receiptdate").alias("fecha_entrega"),
    )
)

def escribir(df, fuente, formato):
    ruta = f"{landing}/{fuente}/{carga}"
    w = df.write.mode("overwrite")
    if formato == "csv":
        w.option("header", True).csv(ruta)
    elif formato == "json":
        w.json(ruta)
    else:
        w.parquet(ruta)
    n = spark.read.format(formato).option("header", True).load(ruta).count()
    print(f"{fuente:9} {carga} -> {n:>10,} filas en {ruta}")

# COMMAND ----------

if carga == "carga_1":
    k = F.col("cliente_id") % 5000
    clientes = (
        clientes_src
        .withColumn("nombre", F.when(k == 1, None).otherwise(F.col("nombre")))
        .withColumn("segmento", F.when(k == 2, F.lit("DESCONOCIDO")).otherwise(F.col("segmento")))
        .withColumn("cliente_id", F.when(F.col("cliente_id") % 10000 == 4, None).otherwise(F.col("cliente_id")))
    )
    clientes = clientes.unionByName(clientes_src.filter(F.col("cliente_id") % 5000 == 3))  # duplicados exactos

    kp = F.col("pedido_id") % 100000
    pedidos = pedidos_src.filter("fecha_pedido < '1998-01-01'")
    pedidos = (
        pedidos
        .withColumn("importe", F.when(kp == 7, -F.col("importe")).otherwise(F.col("importe")))
        .withColumn("fecha_pedido", F.when(kp == 6, None).otherwise(F.col("fecha_pedido")))
        .unionByName(pedidos.filter(kp == 5))
    )

    ke = F.col("pedido_id") % 100000
    envios = (
        envios_src.join(pedidos_src.filter("year(fecha_pedido) = 1997").select("pedido_id"), "pedido_id")
        .withColumn("estado_envio", F.lit("ENTREGADO"))
        .withColumn("fecha_entrega", F.when(ke == 3, F.date_sub("fecha_envio", 3)).otherwise(F.col("fecha_entrega")))
        .withColumn("transportista", F.when(ke == 4, None).otherwise(F.col("transportista")))
    )

elif carga == "carga_2":
    cambios = (
        clientes_src.filter(F.col("cliente_id") % 150 == 0)
        .withColumn("direccion", F.concat(F.col("direccion"), F.lit(" - nueva dirección")))
        .withColumn("segmento", F.when(F.col("cliente_id") % 300 == 0, F.lit("BUILDING")).otherwise(F.col("segmento")))
    )
    nuevos = (
        clientes_src.filter("cliente_id <= 1000")
        .withColumn("cliente_id", F.col("cliente_id") + 750000)
        .withColumn("nombre", F.format_string("Customer#%09d", F.col("cliente_id")))
    )
    repetidos = clientes_src.filter(F.col("cliente_id") % 2500 == 1)
    erroneos = clientes_src.filter(F.col("cliente_id").between(2001, 2050)).withColumn("nombre", F.lit(None).cast("string"))
    clientes = cambios.unionByName(nuevos).unionByName(repetidos).unionByName(erroneos)

    p1997 = pedidos_src.filter("year(fecha_pedido) = 1997")
    pedidos = (
        pedidos_src.filter("fecha_pedido >= '1998-01-01'")
        .withColumn("importe", F.when(F.col("pedido_id") % 100000 == 7, -F.col("importe")).otherwise(F.col("importe")))
        .unionByName(p1997.filter("estado <> 'F'").orderBy("pedido_id").limit(2000).withColumn("estado", F.lit("F")))
        .unionByName(p1997.filter("estado = 'F'").orderBy("pedido_id").limit(500))
    )

    envios = (
        envios_src.join(pedidos_src.filter("fecha_pedido >= '1998-01-01'").select("pedido_id"), "pedido_id")
        .withColumn("estado_envio", F.when(F.col("fecha_entrega") <= "1998-08-02", "ENTREGADO").otherwise("EN_TRANSITO"))
        .withColumn("fecha_entrega", F.when(F.col("estado_envio") == "EN_TRANSITO", None).otherwise(F.col("fecha_entrega")))
    )
    correcciones = (
        envios_src.join(pedidos_src.filter("year(fecha_pedido) = 1997").select("pedido_id"), "pedido_id")
        .filter(F.col("pedido_id") % 100000 == 4)  # los que en carga_1 llegaron sin transportista
        .withColumn("estado_envio", F.lit("ENTREGADO"))
    )
    envios = envios.unionByName(correcciones)

else:  # carga_3: entrada incorrecta para probar el control de errores
    clientes = (
        clientes_src.filter("cliente_id <= 500")
        .withColumnRenamed("segmento", "segment")
        .withColumn("email", F.lit("cliente@ejemplo.com"))
    )
    pedidos = (
        pedidos_src.filter("fecha_pedido >= '1998-07-01'").orderBy("pedido_id").limit(1000)
        .withColumn("importe", -F.col("importe"))
    )
    envios = None

escribir(clientes.coalesce(2), "clientes", "csv")
escribir(pedidos.repartition(8), "pedidos", "parquet")
if envios is not None:
    escribir(envios.repartition(4), "envios", "json")
