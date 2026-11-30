<div class="portada" markdown="1">

# Proyecto final DP-750

## Pedidos, clientes y envíos en Azure Databricks

Carlos Raúl Picón

Máster IA y Big Data · Tajamar · noviembre 2026

Repositorio: `master-bigdata-ia/proyecto-dp750`

</div>

## 1. Objetivo

Construir un pipeline de ingeniería de datos en Azure Databricks que cargue de forma incremental los ficheros diarios de una tienda online, separe los registros incorrectos, guarde el historial de cambios y publique datos fiables para informes. El pipeline tiene que ser reproducible desde el repositorio y demostrar que funciona con datos buenos, con cambios y con datos rotos.

Bloques DP-750 cubiertos: A, B, C, D, E, F, G y H (nivel 3).

## 2. Caso de uso y fuentes de datos

La tienda recibe tres ficheros por carga en el volumen `bronze.landing`:

| Fuente | Formato | Qué contiene |
|---|---|---|
| clientes | CSV con cabecera | id, nombre, dirección, país, teléfono, saldo, segmento |
| pedidos | Parquet | id, cliente, estado (O/F/P), importe, fecha, prioridad, empleado |
| envíos | JSON lines | pedido, transportista, fechas de envío, compromiso y entrega, estado |

Los datos son sintéticos y salen de `samples.tpch` (750.000 clientes, 7,5 M pedidos, 30 M líneas). `generar_datos.py` simula el sistema de origen y mete errores a propósito:

| Carga | Errores y cambios |
|---|---|
| carga_1 | nombres nulos, segmentos inventados, ids nulos, duplicados, importes negativos, fechas nulas, envíos con entrega antes del envío o sin transportista |
| carga_2 | 5.000 clientes cambian de dirección o segmento, 1.000 nuevos, 2.000 pedidos cambian de estado, 500 pedidos repetidos, pedidos y envíos de 1998 |
| carga_3 | cambio de esquema en clientes (`segmento` pasa a llamarse `segment` y aparece `email`) y 1.000 pedidos con importe negativo |

## 3. Arquitectura

![Arquitectura](arquitectura.png)

Todo se ejecuta en cómputo serverless: jobs y notebooks para el pipeline y SQL warehouse serverless para las consultas. Unity Catalog organiza los objetos en el catálogo `proyecto_dp750_carlos` con tres esquemas. Un Lakeflow Job definido en un Asset Bundle ejecuta 7 tareas: tests → ingesta → silver (clientes y pedidos en paralelo, envíos después de pedidos) → gold → validación.

![Catálogo](../capturas/01_catalogo_esquemas.png)

<img src="../capturas/02_arbol_objetos.png" style="width:30%">

## 4. Modelo de datos

| Capa | Tabla | Clave | Cómo se carga |
|---|---|---|---|
| bronze | clientes_raw, pedidos_raw, envios_raw | (sin clave) | Auto Loader, append, columnas `_archivo`, `_carga`, `_fecha_ingesta`, `_rescued_data` |
| silver | clientes | cliente_sk (identity), cliente_id | MERGE SCD2 con hash de atributos |
| silver | pedidos | pedido_id | MERGE SCD1, solo actualiza si cambia algo |
| silver | envios | pedido_id | MERGE SCD1 + integridad referencial con pedidos |
| silver | rechazos, metricas_calidad, validaciones | (sin clave) | append por carga |
| gold | dim_cliente, dim_fecha, fact_pedidos | cliente_id, fecha_id, pedido_id | CREATE OR REPLACE desde silver |
| gold | mart_ventas_mensuales, mart_rendimiento_envios, mart_top_clientes | (agregados) | CREATE OR REPLACE desde gold |

Todas las tablas son gestionadas (managed). El catálogo se crea con `MANAGED LOCATION` porque el metastore no tiene ubicación raíz.

![Volumen](../capturas/02b_volumen_pedidos_carga1.png)

## 5. Bloques DP-750 implementados

| Bloque | Dónde |
|---|---|
| A · Entorno y Unity Catalog | `sql/01_catalogo_y_esquemas.sql`, convenciones de nombres, cómputo serverless |
| B · Seguridad y gobierno | `sql/03_seguridad.sql`: grants, máscara, filtro de fila, comentarios, etiquetas, linaje |
| C · Ingesta y transformación | `01_ingesta_bronze`, `02a/b/c`: Auto Loader, tipos, nulos, duplicados, joins, columnas derivadas |
| D · Delta, modelado e incremental | MERGE SCD1/SCD2, modelo dimensional, historial y time travel |
| E · Calidad | `src/calidad.py`, `silver.rechazos`, `silver.metricas_calidad`, `04_validacion` |
| F · Orquestación | Lakeflow Job con 7 tareas, parámetros, programación, reintentos y aviso por correo |
| G · Optimización | `05_preparar_optimizacion` + `sql/04_optimizacion.sql`: liquid clustering y OPTIMIZE |
| H · SDLC | `databricks.yml`, `tests/` con pytest dentro del job, código en Git |

## 6. Código más importante

Reglas de calidad: cada regla es una expresión SQL y los fallos se acumulan en un array.

```python
REGLAS_PEDIDOS = {
    "pedido_id_nulo": "pedido_id IS NOT NULL",
    "importe_no_positivo": "importe > 0",
    "fecha_pedido_nula": "fecha_pedido IS NOT NULL",
    "estado_no_valido": "estado IN ('O', 'F', 'P')",
    ...
}

def aplicar_reglas(df, reglas):
    fallos = F.array_compact(F.array(*[
        F.when(~F.coalesce(F.expr(e), F.lit(False)), F.lit(n)) for n, e in reglas.items()]))
    marcado = df.withColumn("_fallos", fallos)
    return marcado.filter(F.size("_fallos") == 0).drop("_fallos"), marcado.filter(F.size("_fallos") > 0)
```

Ingesta incremental con Auto Loader: el checkpoint recuerda los ficheros ya leídos y el modo `rescue` evita que un cambio de esquema rompa la carga.

```python
spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.schemaLocation", f"{landing}/_esquemas/clientes")
    .option("cloudFiles.schemaEvolutionMode", "rescue")
    .load(f"{landing}/clientes/")
    .writeStream.option("checkpointLocation", f"{landing}/_checkpoints/clientes")
    .trigger(availableNow=True).toTable("bronze.clientes_raw")
```

SCD2 en un solo MERGE: las filas que cambian entran dos veces, una para cerrar la versión actual y otra (con `merge_key` nulo) para insertar la nueva.

```sql
MERGE INTO silver.clientes t
USING (
  SELECT e.cliente_id AS merge_key, e.* FROM clientes_entrada e
  UNION ALL
  SELECT NULL AS merge_key, e.* FROM clientes_entrada e
  JOIN silver.clientes c ON c.cliente_id = e.cliente_id AND c.es_actual AND c.hash <> e.hash
) s
ON t.cliente_id = s.merge_key AND t.es_actual
WHEN MATCHED AND t.hash <> s.hash THEN
  UPDATE SET t.es_actual = false, t.valido_hasta = s._fecha_ingesta
WHEN NOT MATCHED THEN INSERT (...) VALUES (..., s._fecha_ingesta, NULL, true)
```

Job en el bundle (extracto de `databricks.yml`):

```yaml
pipeline_pedidos:
  parameters: [catalogo, carga, umbral_rechazo]
  schedule: {quartz_cron_expression: "0 0 6 * * ?", timezone_id: Europe/Madrid, pause_status: PAUSED}
  email_notifications: {on_failure: ["${workspace.current_user.userName}"]}
  tasks:
    - task_key: ingesta_bronze
      depends_on: [{task_key: tests}]
      max_retries: 1
      min_retry_interval_millis: 60000
    - task_key: validacion
      depends_on: [{task_key: gold}]
      max_retries: 0
```

## 7. Calidad

Primera tarea del job: 7 tests de pytest sobre las reglas, ejecutados en serverless.

![Tests](../capturas/03_tests_pytest.png)

Resultado de la carga 1: lo que se lee en bronze cuadra con lo validado, lo rechazado y lo duplicado.

![Métricas carga 1](../capturas/05_metricas_carga1.png)

![Rechazos carga 1](../capturas/06_rechazos_carga1.png)

Los 95 envíos con `pedido_inexistente` corresponden a pedidos que se rechazaron en silver (importe negativo o fecha nula). La integridad referencial impide que entre un envío sin pedido.

![Validaciones carga 1](../capturas/07_validaciones_carga1.png)

## 8. Carga incremental, seguridad, automatización y optimización

### Segunda carga

![Conteos antes](../capturas/08_conteos_antes_carga2.png)
![Conteos después](../capturas/10_conteos_despues_carga2.png)

![Métricas carga 2](../capturas/09_metricas_carga2.png)

En clientes se insertan 6.150 filas: 5.000 versiones nuevas por cambios, 1.000 clientes nuevos y 150 que en la carga 1 se rechazaron por nombre nulo y ahora llegan corregidos. Además se cierran 5.000 versiones. Los 300 repetidos no hacen nada porque su hash coincide. En pedidos se insertan 668.079 y se actualizan 2.000. Los 500 repetidos no se tocan. Así no hay duplicados ni se pierde la versión anterior de un cliente.

![SCD2](../capturas/11_scd2_clientes.png)

![Historial](../capturas/12_historial_delta_pedidos.png)

![Time travel](../capturas/12b_time_travel_pedido.png)

### Orquestación y control de errores

![Job carga 2](../capturas/08b_job_carga2_ok.png)

![Programación y parámetros](../capturas/13_job_programacion_parametros.png)

La carga 3 trae un fichero de clientes con el esquema cambiado y un lote de pedidos con importes negativos. Auto Loader no falla: las columnas desconocidas van a `_rescued_data`, los registros se rechazan y la validación detiene el job.

![Job carga 3](../capturas/14_job_carga3_fallo.png)

![Error validación](../capturas/15_validacion_error.png)

![Rescued data](../capturas/16_rechazos_carga3_rescued.png)

![Historial de ejecuciones](../capturas/17_historial_ejecuciones.png)

La primera ejecución del historial (09:10) es la carga 1 original. Se repitió desde cero a las 09:16 tras corregir el generador (ver problemas).

### Seguridad y gobierno

![Grants](../capturas/23_grants_gold.png)

Máscara de columna sobre el teléfono y filtro de fila sobre `mart_top_clientes`. Con un solo usuario, el efecto se demuestra cambiando su pertenencia a los grupos:

![Antes](../capturas/21_seguridad_antes.png)

![Después](../capturas/22_seguridad_despues.png)

![Etiquetas](../capturas/24_etiquetas.png)

![Linaje](../capturas/25_linaje_fact_pedidos.png)

### Optimización

`gold.lineas_pedido` es una copia de las 30 M líneas de TPC-H escrita en 400 ficheros con las fechas mezcladas. La consulta filtra un mes de `l_shipdate`. Antes tiene que leer los 400 ficheros. Después de `ALTER TABLE ... CLUSTER BY (l_shipdate)` y `OPTIMIZE ... FULL` la tabla queda en 16 ficheros y la consulta lee 1.

![Optimización](../capturas/26_optimizacion_antes_despues.png)

| | ficheros leídos | bytes | tiempo en frío | tiempo con caché |
|---|---|---|---|---|
| Antes | 400 de 400 | 812 MB | 1,62 s | 0,54 s |
| Después | 1 de 16 | 10,8 MB | 0,74 s | 0,36 s |

El volumen de bytes leídos baja un 98 %. El tiempo mejora menos porque la consulta ya era corta y en serverless una parte fija es planificación. Con tablas más grandes la diferencia sería mayor. No se ejecuta `VACUUM`: los ficheros antiguos se quedan para poder volver a versiones anteriores.

### Data marts

![Ventas](../capturas/18_mart_ventas.png)

![Envíos](../capturas/19_mart_envios.png)

![Top clientes Francia](../capturas/20_mart_top_clientes_francia.png)

1998 sale con menos ventas porque los datos de TPC-H terminan en agosto de ese año. En envíos, el transportista es el del modo de envío "mayor" de las líneas del pedido y los días van desde la primera salida hasta la última recepción. Por eso son altos.

## 9. Problemas encontrados y soluciones

| Problema | Solución |
|---|---|
| `CREATE CATALOG` falla: el metastore no tiene ubicación raíz | Crear el catálogo con `MANAGED LOCATION` sobre la ubicación externa del workspace |
| Azure for Students no tiene cuota para clústeres clásicos | Todo en serverless. Sin Spark UI, la optimización se mide con el Query Profile |
| `GRANT ... TO analistas_ventas` da `PRINCIPAL_DOES_NOT_EXIST`: los grupos de workspace no valen en Unity Catalog | Grants a `account users`. Máscara y filtro con `is_member()`, que sí reconoce grupos de workspace |
| Algunos errores del generador no aparecían: en TPC-H las claves de pedido no son consecutivas | Cambiar los restos usados, borrar los esquemas y repetir la carga 1 |
| En la carga 3 la validación se ejecutó dos veces: serverless la reintentó sola | `max_retries: 0` en la tarea de validación del bundle (no se ha vuelto a probar con otra carga errónea) |
| `is_member()` seguía devolviendo `false` justo después de añadir el usuario al grupo | Esperar unos minutos a que se propague |
| El editor SQL corta las columnas largas en las capturas | Consultas guardadas creadas con la API y columnas ensanchadas antes de capturar |

## 10. Cómo reproducirlo

1. `databricks auth login` contra el workspace.
2. Ejecutar `sql/01_catalogo_y_esquemas.sql` (ajustando `MANAGED LOCATION`).
3. `databricks bundle deploy -t dev`.
4. `databricks bundle run generar_datos --params carga=carga_1` y después `databricks bundle run pipeline_pedidos --params carga=carga_1`. Lo mismo con `carga_2` y `carga_3`.
5. `sql/03_seguridad.sql`, `notebooks/05_preparar_optimizacion.py` y `sql/04_optimizacion.sql`.

## 11. Conclusiones

El pipeline procesa 7,5 M de pedidos en unos 3 minutos de serverless. Una segunda carga solo inserta y actualiza lo que cambia, y una carga rota se queda en bronze y en la tabla de rechazos sin llegar a gold. Lo que más ha aportado es medirlo todo: métricas por carga, motivo de cada rechazo y una validación final que cuadra las tres capas.

Si siguiera, pasaría silver a Lakeflow Declarative Pipelines con expectations y `APPLY CHANGES` para el SCD2. También probaría los permisos con una segunda identidad (una cuenta de servicio con grupos de cuenta) y cambiaría la programación diaria por un trigger de llegada de ficheros.
