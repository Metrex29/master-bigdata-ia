# Databricks notebook source
# MAGIC %md
# MAGIC # Generar los ficheros de entrada
# MAGIC Simula el sistema de origen: deja en el volumen `bronze.landing` los ficheros de cada carga.
# MAGIC Parte de dos datasets públicos de Hugging Face que se suben antes a `bronze.origen`:
# MAGIC - `FronkonGames/steam-games-dataset` (MIT): 124.146 juegos de Steam.
# MAGIC - `adde023/steam-reviews` (CC BY-NC 4.0, de kieranpoc en Kaggle): 30 de sus 663 ficheros, 5,35 M reseñas.
# MAGIC
# MAGIC | Carga | juegos (CSV) | reseñas (Parquet) |
# MAGIC |---|---|---|
# MAGIC | carga_1 | catálogo sin ~1.200 juegos "futuros" + nombres nulos, precios negativos, ids nulos, duplicados | reseñas hasta 2022 + horas negativas, recomendado nulo, fechas incoherentes, duplicados |
# MAGIC | carga_2 | 5.000 rebajas de precio, ~1.200 juegos nuevos, 300 repetidos, 50 erróneos, correcciones | reseñas de 2023 y de los juegos nuevos + 2.000 reseñas editadas + 500 repetidas |
# MAGIC | carga_3 | `precio` renombrado a `price` y columna nueva `descuento` (schema drift) | 1.000 reseñas con horas negativas y sin recomendación |
# MAGIC
# MAGIC Las filas "con error" se eligen con restos sobre la clave, así el resultado es siempre el mismo.
# MAGIC El `steamid` del autor se convierte en un hash y el texto de la reseña no se copia: no salen datos personales.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
dbutils.widgets.dropdown("carga", "carga_1", ["carga_1", "carga_2", "carga_3"])
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
origen = f"/Volumes/{catalogo}/bronze/origen"
landing = f"/Volumes/{catalogo}/bronze/landing"
print(origen, landing, carga)

# COMMAND ----------

from pyspark.sql import functions as F

juegos_src = spark.read.parquet(f"{origen}/juegos/").select(
    F.expr("try_cast(appID AS BIGINT)").alias("appid"),
    F.col("name").alias("nombre"),
    F.col("release_date").alias("fecha_lanzamiento"),
    F.col("price").cast("double").alias("precio"),
    F.expr("try_element_at(developers, 1)").alias("desarrolladora"),
    F.expr("try_element_at(publishers, 1)").alias("editora"),
    F.array_join("genres", ",").alias("generos"),
    F.col("positive").alias("positivas"),
    F.col("negative").alias("negativas"),
    F.col("estimated_owners").alias("propietarios"),
    F.col("peak_ccu").alias("pico_jugadores"),
    F.col("metacritic_score").alias("metacritic"),
    "windows", "mac", "linux",
)

resenas_src = spark.read.parquet(f"{origen}/resenas/").select(
    F.expr("try_cast(recommendationid AS BIGINT)").alias("resena_id"),
    F.expr("try_cast(appid AS BIGINT)").alias("appid"),
    F.sha2(F.expr("try_cast(try_cast(author_steamid AS DECIMAL(20,0)) AS STRING)"), 256).alias("usuario_hash"),
    F.col("language").alias("idioma"),
    (F.col("voted_up") == 1).alias("recomendado"),
    F.round(F.col("author_playtime_forever") / 60, 1).alias("horas_jugadas"),
    F.round(F.col("author_playtime_at_review") / 60, 1).alias("horas_al_resenar"),
    F.expr("try_cast(votes_up AS INT)").alias("votos_utiles"),
    F.expr("try_cast(votes_funny AS INT)").alias("votos_graciosos"),
    F.expr("timestamp_seconds(try_cast(timestamp_created AS BIGINT))").alias("fecha_creacion"),
    F.expr("timestamp_seconds(try_cast(timestamp_updated AS BIGINT))").alias("fecha_actualizacion"),
    (F.col("steam_purchase") == 1).alias("compra_steam"),
    (F.col("received_for_free") == 1).alias("recibido_gratis"),
    (F.col("written_during_early_access") == 1).alias("acceso_anticipado"),
    F.length("review").alias("longitud_resena"),
)

CLAVE = F.expr("appid div 10")              # en Steam los appid son múltiplos de 10
FUTUROS = CLAVE % 100 == 37                 # juegos que no existen hasta la carga 2

# Los errores de juegos se meten solo en juegos sin reseñas: si no, un juego rechazado dejaría huérfanas
# miles de reseñas y la carga superaría el umbral por un error del generador, no de los datos.
con_resenas = resenas_src.select("appid").distinct().withColumn("tiene_resenas", F.lit(True))
juegos_src = juegos_src.join(con_resenas, "appid", "left").fillna(False, ["tiene_resenas"])
SIN_RESENAS = ~F.col("tiene_resenas")
CORTE = "2023-01-01"                         # reseñas anteriores: carga 1; posteriores: carga 2


def escribir(df, fuente, formato):
    ruta = f"{landing}/{fuente}/{carga}"
    w = df.write.mode("overwrite")
    if formato == "csv":
        w.option("header", True).option("escape", '"').csv(ruta)  # comillas dobladas, como un CSV estándar
    else:
        w.parquet(ruta)
    n = spark.read.format(formato).option("header", True).option("multiLine", True).option("escape", '"').load(ruta).count()
    print(f"{fuente:8} {carga} -> {n:>10,} filas en {ruta}")

# COMMAND ----------

if carga == "carga_1":
    k = CLAVE % 2000
    base = juegos_src.filter(~FUTUROS)
    juegos = (
        base
        .withColumn("nombre", F.when((k == 1) & SIN_RESENAS, None).otherwise(F.col("nombre")))
        .withColumn("precio", F.when((k == 2) & SIN_RESENAS, F.lit(-1.0)).otherwise(F.col("precio")))
        .withColumn("appid", F.when((CLAVE % 5000 == 3) & SIN_RESENAS, None).otherwise(F.col("appid")))
        .unionByName(base.filter(k == 4))  # duplicados exactos
    )

    r = F.col("resena_id") % 20000
    base_r = resenas_src.filter((F.col("fecha_creacion") < CORTE) & ~FUTUROS)
    resenas = (
        base_r
        .withColumn("horas_jugadas", F.when(r == 11, F.lit(-1.0)).otherwise(F.col("horas_jugadas")))
        .withColumn("recomendado", F.when(r == 12, F.lit(None).cast("boolean")).otherwise(F.col("recomendado")))
        .withColumn("fecha_actualizacion",
                    F.when(r == 13, F.col("fecha_creacion") - F.expr("INTERVAL 1 DAY")).otherwise(F.col("fecha_actualizacion")))
        .unionByName(base_r.filter(r == 14))  # duplicados exactos
    )

elif carga == "carga_2":
    actuales = juegos_src.filter(~FUTUROS)
    rebajas = (
        actuales.filter((F.col("precio") > 0) & (CLAVE % 20 == 0)).orderBy("appid").limit(5000)
        .withColumn("precio", F.round(F.col("precio") * 0.5, 2))
    )
    nuevos = juegos_src.filter(FUTUROS)
    repetidos = actuales.filter((CLAVE % 20 != 0) & (CLAVE % 400 == 7)).orderBy("appid").limit(300)
    erroneos = (
        actuales.filter((CLAVE % 20 != 0) & (CLAVE % 400 == 9)).orderBy("appid").limit(50)
        .withColumn("nombre", F.lit(None).cast("string"))
    )
    correcciones = actuales.filter((CLAVE % 2000 == 1) & SIN_RESENAS)  # en la carga 1 llegaron sin nombre
    juegos = rebajas.unionByName(nuevos).unionByName(repetidos).unionByName(erroneos).unionByName(correcciones)

    base_r = resenas_src.filter((F.col("fecha_creacion") >= CORTE) | FUTUROS)
    r = F.col("resena_id") % 20000
    base_r = base_r.withColumn("horas_jugadas", F.when(r == 11, F.lit(-1.0)).otherwise(F.col("horas_jugadas")))
    anteriores = resenas_src.filter((F.col("fecha_creacion") < CORTE) & ~FUTUROS & (F.col("resena_id") % 20000 > 14))
    editadas = (
        anteriores.filter(F.col("resena_id") % 1000 == 500).orderBy("resena_id").limit(2000)
        .withColumn("recomendado", ~F.col("recomendado"))
        .withColumn("fecha_actualizacion", F.lit("2023-11-15 12:00:00").cast("timestamp"))
    )
    repetidas = anteriores.filter(F.col("resena_id") % 1000 == 501).orderBy("resena_id").limit(500)
    resenas = base_r.unionByName(editadas).unionByName(repetidas)

else:  # carga_3: entrada incorrecta para probar el control de errores
    juegos = (
        juegos_src.filter(~FUTUROS).orderBy("appid").limit(500)
        .withColumnRenamed("precio", "price")
        .withColumn("descuento", F.lit(20))
    )
    resenas = (
        resenas_src.filter(F.col("fecha_creacion") >= "2023-10-01").orderBy("resena_id").limit(1000)
        .withColumn("horas_jugadas", F.lit(-1.0))
        .withColumn("recomendado", F.lit(None).cast("boolean"))
    )

escribir(juegos.drop("tiene_resenas").coalesce(2), "juegos", "csv")
escribir(resenas.repartition(16), "resenas", "parquet")
