# Práctica 21 - Ejercicio 1: Arquitectura Lambda con PySpark

| Recurso | Nombre |
|---|---|
| Databricks Free Edition | carpeta `practica21` del workspace |
| Google Colab | [`01_arquitectura_lambda_pyspark.ipynb`](01_arquitectura_lambda_pyspark.ipynb) |

## 1. Importar el notebook en Databricks

Creamos la carpeta `practica21` en el workspace e importamos los tres notebooks.

![Importar notebook](capturas/01_importar_notebook.png)

![Carpeta practica21](capturas/02_carpeta_practica21.png)

Run all. La celda de la capa batch falla porque Free Edition no deja escribir en `/tmp`.

![DBFS_DISABLED](capturas/03_incidencia_dbfs_disabled.png)

Cambiamos la ruta a un volumen como en el notebook 3 (`/Volumes/workspace/default/practica21`). La capa batch ya funciona, pero el stream de la capa speed falla porque Serverless no admite streams continuos.

![Trigger no soportado](capturas/04_incidencia_trigger_no_soportado.png)

## 2. Ejecución en Google Colab

Seguimos la opción B del notebook. Subimos el `.ipynb` original a Colab y ejecutamos todas las celdas. La primera celda crea la sesión de Spark en local.

![Sesión de Spark en Colab](capturas/05_colab_sesion_spark.png)

## 3. Capa batch

Guardamos las 10 ventas históricas en Parquet y calculamos la vista batch.

![Capa batch](capturas/06_capa_batch.png)

## 4. Capa speed

Arrancamos el stream sobre la carpeta de JSON con salida en memoria.

![Stream iniciado](capturas/07_stream_iniciado.png)

Escribimos los dos lotes de eventos de hoy. Aparece la categoría Gaming.

![Capa speed](capturas/08_capa_speed.png)

## 5. Capa serving

Full outer join entre la vista batch y la vista en tiempo real.

![Capa serving](capturas/09_capa_serving.png)

## 6. Cierre del día

Pasamos los eventos de hoy al master dataset, recalculamos la vista batch y paramos el stream.

![Cierre batch nocturno](capturas/10_cierre_batch_nocturno.png)
