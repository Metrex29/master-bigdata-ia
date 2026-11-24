# Práctica 21 - Ejercicio 2: Arquitectura Kappa con PySpark

| Recurso | Nombre |
|---|---|
| Google Colab | [`02_arquitectura_kappa_pyspark.ipynb`](02_arquitectura_kappa_pyspark.ipynb) |

## 1. Entorno

Como en el ejercicio 1, Databricks Free Edition no admite el stream continuo, así que usamos la opción B del notebook. Subimos el `.ipynb` a Colab y ejecutamos todas las celdas.

![Sesión de Spark en Colab](capturas/01_colab_sesion_spark.png)

## 2. Stream sobre el log de eventos

Publicamos las 10 ventas de ayer en el log inmutable y arrancamos el stream V1 con su checkpoint.

![Kappa V1 histórico](capturas/02_kappa_v1_historico.png)

## 3. Eventos en tiempo real

Publicamos dos bloques de compras de hoy. El mismo stream actualiza la vista sin joins.

![Kappa V1 eventos en vivo](capturas/03_kappa_v1_eventos_vivo.png)

## 4. Replay con la lógica V2

Lanzamos el stream V2 con un checkpoint nuevo. Relee el log desde el principio y añade ingresos sin IVA y ticket promedio. Paramos los dos streams.

![Kappa V2 replay](capturas/04_kappa_v2_replay.png)
