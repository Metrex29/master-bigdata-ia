"""Reglas de calidad y utilidades comunes del pipeline.

Cada regla es una expresión SQL booleana que debe cumplirse. Si da False o NULL,
el registro se rechaza y se anota el nombre de la regla en `_fallos`.
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

SEGMENTOS_VALIDOS = ("AUTOMOBILE", "BUILDING", "FURNITURE", "HOUSEHOLD", "MACHINERY")

REGLAS_CLIENTES = {
    "cliente_id_nulo": "cliente_id IS NOT NULL",
    "nombre_nulo": "nombre IS NOT NULL AND trim(nombre) <> ''",
    "segmento_no_valido": "segmento IN ('" + "','".join(SEGMENTOS_VALIDOS) + "')",
    "columnas_inesperadas": "_rescued_data IS NULL",
}

REGLAS_PEDIDOS = {
    "pedido_id_nulo": "pedido_id IS NOT NULL",
    "cliente_id_nulo": "cliente_id IS NOT NULL",
    "importe_no_positivo": "importe > 0",
    "fecha_pedido_nula": "fecha_pedido IS NOT NULL",
    "estado_no_valido": "estado IN ('O', 'F', 'P')",
}

REGLAS_ENVIOS = {
    "pedido_id_nulo": "pedido_id IS NOT NULL",
    "transportista_nulo": "transportista IS NOT NULL",
    "fechas_incoherentes": "fecha_entrega IS NULL OR fecha_entrega >= fecha_envio",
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
