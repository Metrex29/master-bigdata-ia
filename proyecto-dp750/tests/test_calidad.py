from datetime import date, datetime

from calidad import (
    REGLAS_CLIENTES,
    REGLAS_ENVIOS,
    REGLAS_PEDIDOS,
    aplicar_reglas,
    deduplicar,
    hash_atributos,
)


def test_pedido_valido_pasa(spark):
    df = spark.createDataFrame(
        [(1, 10, "O", 100.0, date(1997, 1, 1))],
        "pedido_id long, cliente_id long, estado string, importe double, fecha_pedido date",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_PEDIDOS)
    assert validos.count() == 1
    assert rechazados.count() == 0


def test_importe_negativo_se_rechaza_con_motivo(spark):
    df = spark.createDataFrame(
        [(1, 10, "O", -5.0, date(1997, 1, 1))],
        "pedido_id long, cliente_id long, estado string, importe double, fecha_pedido date",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_PEDIDOS)
    assert validos.count() == 0
    assert rechazados.first()["_fallos"] == ["importe_no_positivo"]


def test_varios_fallos_se_acumulan(spark):
    df = spark.createDataFrame(
        [(None, 10, "X", 5.0, None)],
        "pedido_id long, cliente_id long, estado string, importe double, fecha_pedido date",
    )
    _, rechazados = aplicar_reglas(df, REGLAS_PEDIDOS)
    assert set(rechazados.first()["_fallos"]) == {"pedido_id_nulo", "fecha_pedido_nula", "estado_no_valido"}


def test_cliente_con_columna_inesperada_se_rechaza(spark):
    df = spark.createDataFrame(
        [(1, "Ana", "BUILDING", '{"email":"x"}'), (2, "Luis", "BUILDING", None)],
        "cliente_id long, nombre string, segmento string, _rescued_data string",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_CLIENTES)
    assert [r.cliente_id for r in validos.collect()] == [2]
    assert rechazados.first()["_fallos"] == ["columnas_inesperadas"]


def test_envio_con_entrega_anterior_al_envio_se_rechaza(spark):
    df = spark.createDataFrame(
        [(1, "MAIL", date(1997, 1, 10), date(1997, 1, 5)), (2, "MAIL", date(1997, 1, 10), None)],
        "pedido_id long, transportista string, fecha_envio date, fecha_entrega date",
    )
    validos, rechazados = aplicar_reglas(df, REGLAS_ENVIOS)
    assert [r.pedido_id for r in validos.collect()] == [2]
    assert rechazados.first()["_fallos"] == ["fechas_incoherentes"]


def test_deduplicar_se_queda_con_el_mas_reciente(spark):
    df = spark.createDataFrame(
        [(1, "O", datetime(2026, 1, 1)), (1, "F", datetime(2026, 1, 2)), (2, "O", datetime(2026, 1, 1))],
        "pedido_id long, estado string, _fecha_ingesta timestamp",
    )
    res = {r.pedido_id: r.estado for r in deduplicar(df, ["pedido_id"], "_fecha_ingesta").collect()}
    assert res == {1: "F", 2: "O"}


def test_hash_cambia_si_cambia_un_atributo(spark):
    df = spark.createDataFrame([("a", "x"), ("a", "y"), ("a", "x")], "nombre string, direccion string")
    hashes = [r.h for r in df.select(hash_atributos("nombre", "direccion").alias("h")).collect()]
    assert hashes[0] != hashes[1]
    assert hashes[0] == hashes[2]
