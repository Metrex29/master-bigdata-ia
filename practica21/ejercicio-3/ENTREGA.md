# Práctica 21 - Ejercicio 3: Formatos de datos con PySpark

| Recurso | Nombre |
|---|---|
| Databricks Free Edition | Serverless, carpeta `practica21` |
| Volumen | `workspace.default.formatos_datos` |
| Notebook | [`03_formatos_datos_pyspark.ipynb`](03_formatos_datos_pyspark.ipynb) |

Importamos el notebook en Databricks y lo ejecutamos entero con Run all en Serverless. 47 celdas, todas correctas. El código de los cuatro retos está en las celdas `# Reto ...`.

## 1. Dataset de ventas

Generamos el CSV sintético `pdi_sales.csv` en el volumen. 841.147 filas, 31,40 MiB.

![CSV generado](capturas/01_csv_generado.png)

## 2. Reto 2.1

Leemos el JSONL sin esquema. Spark infiere `bigint` en `altura` y `edad` en vez de `int`. En Parquet o Avro ocuparían el doble.

![Reto 2.1](capturas/02_reto_2_1_esquema_inferido.png)

## 3. Filas frente a columnas

Guardamos las ventas en Parquet. Para `SUM(Revenue)` el CSV lee 31,40 MiB y Parquet solo 2,12 MiB.

![Bytes por columna](capturas/03_parquet_bytes_por_columna.png)

## 4. Avro

Escribimos los empleados con el esquema `empleado.avsc` y probamos la evolución del esquema. Si añadimos un campo sin `default`, falla.

![Campo sin default](capturas/04_avro_campo_sin_default.png)

### Reto 4.3

Escribimos dos empleados nuevos con el esquema v2 (con `departamento`) y los leemos con el v1. Se leen bien y `departamento` se ignora: compatibilidad hacia delante.

![Reto 4.3](capturas/05_reto_4_3_compatibilidad_delante.png)

## 5. Parquet

Con el fichero ordenado por país y fecha (11 row groups), el filtro por `Country` descarta row groups y lee el 49% de las filas.

![Pushdown](capturas/06_pushdown_parquet_ordenado.png)

### Reto 6.5

En `RUTA_PARQUET`, que está sin ordenar, los 8 ficheros tienen `min=Canada` y `max=Mexico`. El filtro `Country = 'Germany'` no puede descartar ninguno (0 de 8).

![Reto 6.5 sin ordenar](capturas/07_reto_6_5_sin_ordenar.png)

Escribimos otra versión ordenada por `Date` (11 row groups). Ahora el filtro por fecha solo lee 2 row groups (19% de las filas) y el de país lo lee todo.

![Reto 6.5 ordenado por fecha](capturas/08_reto_6_5_ordenado_por_fecha.png)

### Particionado

`partitionBy("Country")` crea una carpeta por país. El filtro aparece como `PartitionFilters`.

![Particionado](capturas/09_particionado_hive.png)

![PartitionFilters](capturas/10_partition_filters.png)

## 6. Compresión

Escribimos las ventas en cada formato y códec. Parquet sin comprimir (5,95 MiB) ya ocupa menos que Avro con Snappy (15,32). Lo que más ocupa es JSONL (78,27).

![Comparativa formato y códec](capturas/11_comparativa_formato_codec.png)

### Reto 7.3

Parquet con zstd ordenado por `Country`, `Date` y `ProductID` ocupa 4,35 MiB en vez de 5,44. `Country` y `Date` casi desaparecen porque al estar ordenadas el RLE las comprime mucho. `ProductID` baja un 7% y el resto igual.

![Reto 7.3](capturas/12_reto_7_3_orden_y_compresion.png)
