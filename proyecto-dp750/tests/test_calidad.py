from datetime import datetime

from calidad import REGLAS_JUEGOS, REGLAS_RESENAS, aplicar_reglas, deduplicar, hash_atributos

ESQUEMA_RESENA = "resena_id long, appid long, recomendado boolean, horas_jugadas double, fecha_creacion timestamp, fecha_actualizacion timestamp"
T1, T2 = datetime(2023, 1, 1), datetime(2023, 1, 5)


def test_resena_valida_pasa(spark):
    df = spark.createDataFrame([(1, 570, True, 12.5, T1, T2)], ESQUEMA_RESENA)
    validos, rechazados = aplicar_reglas(df, REGLAS_RESENAS)
    assert validos.count() == 1
    assert rechazados.count() == 0


def test_horas_negativas_se_rechazan_con_motivo(spark):
    df = spark.createDataFrame([(1, 570, True, -3.0, T1, T2)], ESQUEMA_RESENA)
    validos, rechazados = aplicar_reglas(df, REGLAS_RESENAS)
    assert validos.count() == 0
    assert rechazados.first()["_fallos"] == ["horas_negativas"]


def test_varios_fallos_se_acumulan(spark):
    df = spark.createDataFrame([(None, 570, None, 1.0, T2, T1)], ESQUEMA_RESENA)
    _, rechazados = aplicar_reglas(df, REGLAS_RESENAS)
    assert set(rechazados.first()["_fallos"]) == {"resena_id_nulo", "recomendado_nulo", "fechas_incoherentes"}


def test_juego_con_columna_inesperada_se_rechaza(spark):
    df = spark.createDataFrame(
        [(10, "Portal", 9.99, '{"descuento":"50"}'), (20, "Half-Life", 9.99, None)],
        "appid long, nombre string, precio double, _rescued_data string",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_JUEGOS)
    assert [r.appid for r in validos.collect()] == [20]
    assert rechazados.first()["_fallos"] == ["columnas_inesperadas"]


def test_precio_negativo_y_nombre_vacio_se_rechazan(spark):
    df = spark.createDataFrame(
        [(10, "  ", 9.99, None), (20, "Dota 2", -1.0, None), (30, "Gratis", 0.0, None)],
        "appid long, nombre string, precio double, _rescued_data string",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_JUEGOS)
    assert [r.appid for r in validos.collect()] == [30]
    assert {r.appid: r._fallos for r in rechazados.collect()} == {10: ["nombre_nulo"], 20: ["precio_no_valido"]}


def test_deduplicar_se_queda_con_el_mas_reciente(spark):
    df = spark.createDataFrame(
        [(1, True, datetime(2026, 1, 1)), (1, False, datetime(2026, 1, 2)), (2, True, datetime(2026, 1, 1))],
        "resena_id long, recomendado boolean, _fecha_ingesta timestamp",
    )
    res = {r.resena_id: r.recomendado for r in deduplicar(df, ["resena_id"], "_fecha_ingesta").collect()}
    assert res == {1: False, 2: True}


def test_hash_cambia_si_cambia_un_atributo(spark):
    df = spark.createDataFrame([("Portal", 9.99), ("Portal", 4.99), ("Portal", 9.99)], "nombre string, precio double")
    hashes = [r.h for r in df.select(hash_atributos("nombre", "precio").alias("h")).collect()]
    assert hashes[0] != hashes[1]
    assert hashes[0] == hashes[2]
