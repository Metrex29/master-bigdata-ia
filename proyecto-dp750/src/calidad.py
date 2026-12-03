"""Reglas de calidad y utilidades comunes del pipeline.

Cada regla es una expresión SQL booleana que debe cumplirse. Si da False o NULL,
el registro se rechaza y se anota el nombre de la regla en `_fallos`.
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

REGLAS_JUEGOS = {
    "appid_nulo": "appid IS NOT NULL",
    "nombre_nulo": "nombre IS NOT NULL AND trim(nombre) <> ''",
    "precio_no_valido": "precio >= 0 AND precio < 1000",
    "columnas_inesperadas": "_rescued_data IS NULL",
}

REGLAS_RESENAS = {
    "resena_id_nulo": "resena_id IS NOT NULL",
    "appid_nulo": "appid IS NOT NULL",
    "recomendado_nulo": "recomendado IS NOT NULL",
    "horas_negativas": "horas_jugadas >= 0",
    "fechas_incoherentes": "fecha_actualizacion >= fecha_creacion",
}


def aplicar_reglas(df: DataFrame, reglas: dict) -> tuple[DataFrame, DataFrame]:
    """Devuelve (validos, rechazados). Los rechazados llevan `_fallos` (array de reglas incumplidas)."""
    fallos = F.array_compact(
        F.array(*[
            F.when(~F.coalesce(F.expr(expr), F.lit(False)), F.lit(nombre))
            for nombre, expr in reglas.items()
        ])
    )
    marcado = df.withColumn("_fallos", fallos)
    validos = marcado.filter(F.size("_fallos") == 0).drop("_fallos")
    rechazados = marcado.filter(F.size("_fallos") > 0)
    return validos, rechazados


def deduplicar(df: DataFrame, claves: list, orden: str) -> DataFrame:
    """Se queda con una fila por clave: la más reciente según `orden` (descendente)."""
    w = Window.partitionBy(*claves).orderBy(F.col(orden).desc())
    return df.withColumn("_rn", F.row_number().over(w)).filter("_rn = 1").drop("_rn")


def a_rechazos(df: DataFrame, fuente: str, carga: str) -> DataFrame:
    """Formato común de la tabla silver.rechazos."""
    datos = [c for c in df.columns if c != "_fallos"]
    return df.select(
        F.lit(fuente).alias("fuente"),
        F.lit(carga).alias("carga"),
        F.concat_ws(",", "_fallos").alias("motivo"),
        F.to_json(F.struct(*datos)).alias("registro"),
        F.current_timestamp().alias("fecha_rechazo"),
    )


def hash_atributos(*columnas: str):
    """Hash de los atributos de negocio, para detectar cambios en SCD2."""
    return F.sha2(F.concat_ws("|", *[F.coalesce(F.col(c).cast("string"), F.lit("~")) for c in columnas]), 256)


def guardar_carga(spark, df: DataFrame, tabla: str, fuente: str, carga: str) -> None:
    """Añade las filas de una fuente y carga borrando antes las que ya hubiera de esa misma fuente y carga.

    Así repetir una carga no duplica rechazos ni métricas (escritura idempotente).
    """
    spark.sql(f"DELETE FROM {tabla} WHERE fuente = '{fuente}' AND carga = '{carga}'")
    df.write.mode("append").saveAsTable(tabla)
