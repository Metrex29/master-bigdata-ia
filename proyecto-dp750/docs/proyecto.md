<div class="portada" markdown="1">

# Proyecto final DP-750

## Catálogo y reseñas de Steam en Azure Databricks

Carlos Raúl Picón

Máster IA y Big Data · Tajamar · diciembre 2026

Repositorio: `master-bigdata-ia/proyecto-dp750`

</div>

## 1. Objetivo

Construir un pipeline de ingeniería de datos en Azure Databricks que cargue de forma incremental el catálogo de juegos y las reseñas de Steam, separe los registros incorrectos, guarde el historial de precios y publique datos fiables para analizar qué géneros y juegos gustan más. El pipeline tiene que ser reproducible desde el repositorio y demostrar que funciona con datos buenos, con cambios y con datos rotos.

Bloques DP-750 cubiertos: A, B, C, D, E, F, G y H (nivel 3).

## 2. Caso de uso y fuentes de datos

Un estudio de análisis de mercado de videojuegos (ficticio) recibe cada día dos ficheros en el volumen `bronze.landing`:

| Fuente | Formato | Qué contiene |
|---|---|---|
| juegos | CSV con cabecera | appid, nombre, fecha de lanzamiento, precio, desarrolladora, editora, géneros, reseñas positivas y negativas, jugadores, plataformas |
| reseñas | Parquet | id, appid, autor (hash), idioma, recomendado, horas jugadas, votos, fechas de creación y actualización |

Los datos son reales y públicos, de Hugging Face:

- `FronkonGames/steam-games-dataset` (licencia MIT): 124.146 juegos.
- `adde023/steam-reviews` (CC BY-NC 4.0, de *kieranpoc* en Kaggle): 30 de sus 663 ficheros, 5.348.501 reseñas de 4.795 juegos entre 2011 y 2023.

El `steamid` del autor se convierte en un hash SHA-256 y el texto de la reseña no se copia. `generar_datos.py` simula el sistema de origen y mete errores a propósito:

| Carga | Errores y cambios |
|---|---|
| carga_1 | catálogo sin ~1.200 juegos "futuros"; juegos con nombre nulo, precio negativo, id nulo o duplicados; reseñas hasta 2022 con horas negativas, sin recomendación, con fechas incoherentes o duplicadas |
| carga_2 | 5.000 rebajas del 50 %, juegos nuevos, 300 repetidos y 50 erróneos; reseñas de 2023, 2.000 reseñas editadas y 500 repetidas |
| carga_3 | cambio de esquema en juegos (`precio` pasa a llamarse `price` y aparece `descuento`) y 1.000 reseñas con horas negativas y sin recomendación |

Además hay un error real: el 4,4 % de las reseñas son de juegos que ya no están en el catálogo.

## 3. Arquitectura

![Arquitectura](arquitectura.png)

Todo se ejecuta en un workspace serverless de Azure Databricks (France Central, Premium) con Unity Catalog. El catálogo `proyecto_dp750_steam` tiene tres esquemas (bronze, silver y gold) y dos volúmenes: `origen`, con los datasets descargados, y `landing`, donde llegan los ficheros de cada carga.

![Catálogo](../capturas/01_catalogo_esquemas_volumenes.jpg)

## 4. Modelo de datos

| Capa | Tabla | Clave | Notas |
|---|---|---|---|
| bronze | juegos_raw, resenas_raw | — | tal cual llegan + `_archivo`, `_carga`, `_fecha_ingesta`, `_rescued_data` |
| silver | juegos | juego_sk (identity) | SCD2: hash, valido_desde, valido_hasta, es_actual |
| silver | resenas | resena_id | SCD1: fecha_alta, fecha_modificacion |
| silver | rechazos, metricas_calidad, validaciones | — | control de calidad |
| gold | dim_juego, dim_fecha | juego_sk, fecha_id | dim_juego guarda todas las versiones |
| gold | fact_resenas | resena_id | apunta al `juego_sk` vigente cuando se cargó la reseña |
| gold | mart_valoracion_generos, mart_resenas_mensuales, mart_top_juegos | — | data marts |

## 5. Bloques DP-750 implementados

| Bloque | Qué se ha hecho |
|---|---|
| A · Entorno y Unity Catalog | workspace serverless, catálogo, esquemas, volúmenes, tablas gestionadas, SQL warehouse |
| B · Seguridad y gobierno | GRANT sobre gold, máscara de columna, filtro de fila, comentarios, etiquetas PII, linaje |
| C · Ingesta y transformación | Auto Loader con CSV y Parquet, limpieza y tipado en PySpark |
| D · Delta e incremental | MERGE SCD1 y SCD2, historial, time travel, modelo en estrella |
| E · Calidad | reglas, rechazos con motivo, métricas por carga, umbral, schema drift |
| F · Orquestación | Lakeflow Job de 8 tareas, parámetros, programación, notificación, historial |
| G · Optimización | liquid clustering + OPTIMIZE medido en el warehouse |
| H · SDLC | Asset Bundle, código reutilizable en `src/`, pytest dentro del job, Git |

## 6. Código más importante

Reglas de calidad: cada regla es una expresión SQL y los fallos se acumulan en un array.

```python
REGLAS_RESENAS = {
    "resena_id_nulo": "resena_id IS NOT NULL",
    "appid_nulo": "appid IS NOT NULL",
    "recomendado_nulo": "recomendado IS NOT NULL",
    "horas_negativas": "horas_jugadas >= 0",
    "fechas_incoherentes": "fecha_actualizacion >= fecha_creacion",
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
    .option("cloudFiles.schemaLocation", f"{landing}/_esquemas/juegos")
    .option("cloudFiles.schemaEvolutionMode", "rescue")
    .load(f"{landing}/juegos/")
    .writeStream.option("checkpointLocation", f"{landing}/_checkpoints/juegos")
    .trigger(availableNow=True).toTable("bronze.juegos_raw")
```

SCD2 en un solo MERGE: las filas que cambian entran dos veces, una para cerrar la versión actual y otra (con `merge_key` nulo) para insertar la nueva.

```sql
MERGE INTO silver.juegos t
USING (
  SELECT e.appid AS merge_key, e.* FROM juegos_entrada e
  UNION ALL
  SELECT NULL AS merge_key, e.* FROM juegos_entrada e
  JOIN silver.juegos j ON j.appid = e.appid AND j.es_actual AND j.hash <> e.hash
) s
ON t.appid = s.merge_key AND t.es_actual
WHEN MATCHED AND t.hash <> s.hash THEN
  UPDATE SET t.es_actual = false, t.valido_hasta = s._fecha_ingesta
WHEN NOT MATCHED THEN INSERT (...) VALUES (..., s._fecha_ingesta, NULL, true)
```

La tabla de hechos usa el historial: cada reseña apunta a la versión del juego vigente cuando se cargó.

```sql
FROM silver.resenas r
JOIN silver.juegos j
  ON j.appid = r.appid
 AND r.fecha_alta >= j.valido_desde
 AND r.fecha_alta < coalesce(j.valido_hasta, TIMESTAMP'9999-12-31')
```

Job en el bundle (extracto de `databricks.yml`): la validación de silver va antes de gold.

```yaml
pipeline_steam:
  parameters: [catalogo, carga, umbral_rechazo]
  schedule: {quartz_cron_expression: "0 0 6 * * ?", timezone_id: Europe/Madrid, pause_status: PAUSED}
  email_notifications: {on_failure: ["${workspace.current_user.userName}"]}
  tasks: tests -> ingesta_bronze -> silver_juegos -> silver_resenas
         -> validacion_silver (max_retries: 0) -> gold -> validacion_gold
```

## 7. Calidad

Primera tarea del job: 7 tests de pytest sobre las reglas, ejecutados en serverless.

![Tests](../capturas/02_tests_pytest.jpg)

Carga 1: cada fuente deja sus métricas y cada rechazo su motivo. El 4,4 % de rechazos de reseñas es casi todo `juego_inexistente` (reseñas de juegos retirados de la tienda); por eso el umbral es del 5 %.

![Métricas carga 1](../capturas/04_metricas_carga1.png)

![Rechazos carga 1](../capturas/05_rechazos_carga1.png)

![Validaciones carga 1](../capturas/06_validaciones_carga1.png)

## 8. Carga incremental, automatización, seguridad y optimización

### Carga 1

![Job carga 1](../capturas/03_job_carga1_ok.jpg)

### Segunda carga

Solo se inserta y se actualiza lo que cambia: 5.000 juegos rebajados generan versión nueva (SCD2), 979.385 reseñas nuevas y 1.866 editadas (SCD1). Los repetidos no tocan las tablas. `silver.resenas` pasa de 4.161.970 a 5.141.355 filas.

![Métricas carga 2](../capturas/08_metricas_carga2.png)

![SCD2](../capturas/10_scd2_juegos.png)

![Precio en carga](../capturas/11_precio_en_carga.png)

![Historial Delta](../capturas/12_historial_delta.png)

![Time travel](../capturas/13_time_travel.png)

### Orquestación y control de errores

El job tiene 8 tareas con dependencias, parámetros (`catalogo`, `carga`, `umbral_rechazo`), programación diaria a las 6:00 (en pausa) y aviso por correo si falla.

![Job](../capturas/14_job_tareas_programacion_parametros.jpg)

Carga 3: el cambio de esquema no rompe Auto Loader (las columnas nuevas van a `_rescued_data`), pero el 100 % de los registros se rechaza y `validacion_silver` detiene el job. Gold no se recalcula.

![Fallo carga 3](../capturas/15_job_carga3_fallo.jpg)

![Error de validación](../capturas/16_validacion_error.jpg)

![Rechazos carga 3](../capturas/17_rechazos_carga3.png)

![Historial de ejecuciones](../capturas/19_historial_ejecuciones.jpg)

### Seguridad y gobierno

`account users` solo lee gold. `fact_resenas.usuario_hash` tiene una máscara (solo `pii_lectores` lo ve completo) y `mart_top_juegos` un filtro de fila (fuera de `analistas_global` solo se ven Action e Indie).

![Grants](../capturas/25_grants_gold.png)

![Seguridad antes](../capturas/23_seguridad_antes.png)

![Seguridad después](../capturas/24_seguridad_despues.png)

![Máscara y etiquetas](../capturas/26b_fact_resenas_mascara_etiquetas.jpg)

![Etiquetas PII](../capturas/26_etiquetas_pii.png)

![Linaje](../capturas/28_linaje_fact_resenas.jpg)

### Optimización

![Optimización](../capturas/27_optimizacion_antes_despues.png)

La tabla queda en 2 ficheros, así que no hay ficheros que podar: la mejora (de 5,1 s a 0,87 s y de 108 MB a 28 MB leídos) viene de quitar los ficheros pequeños y de saltar grupos de filas de otros meses gracias al orden por fecha. No se ejecuta `VACUUM`.

### Data marts

![Géneros](../capturas/20_mart_generos.png)

![Mensual](../capturas/21_mart_mensual.png)

![Top juegos](../capturas/22_mart_top_juegos.png)

## 9. Problemas encontrados y soluciones

| Problema | Solución |
|---|---|
| En Steam todos los `appid` son múltiplos de 10, así que los restos del generador nunca elegían filas | usar `appid div 10` |
| Un error en un juego popular dejaba huérfanas cientos de miles de reseñas; la validación paró la carga (9,4 % de rechazos) | meter los errores de catálogo solo en juegos sin reseñas |
| Modo ANSI: `element_at` sobre listas vacías y casts que desbordan (votos de 4.294.967.295) | `try_element_at` y `try_cast` |
| 4,4 % de reseñas de juegos retirados de la tienda | regla `juego_inexistente` y umbral del 5 % |
| Serverless reintentó `validacion_silver` aunque `max_retries: 0` | el reintento vuelve a fallar; queda documentado |
| Sin cuota de clústeres clásicos en Azure for Students, sin Spark UI | workspace serverless y medición con el historial de consultas del warehouse |
| `is_member()` tarda unos minutos en ver los grupos nuevos | repetir la comprobación pasados unos minutos |

## 10. Cómo reproducirlo

Ver el README: login con el CLI, `sql/01_catalogo_y_esquemas.sql`, descarga y subida de los datasets, `databricks bundle deploy`, y `databricks bundle run` de `generar_datos` y `pipeline_steam` para cada carga. Después `sql/03_seguridad.sql` y la optimización.

## 11. Conclusiones

Con datos reales los problemas no son solo los que uno mete a propósito: juegos retirados, enteros guardados como decimales y valores desbordados. Medirlo todo (métricas por carga, motivo de cada rechazo y validación antes y después de gold) es lo que permite fiarse del resultado, y la validación antes de gold evitó publicar datos malos tanto en la carga 3 como en una de las pruebas.

Siguientes pasos: Lakeflow Declarative Pipelines con expectations y `APPLY CHANGES`, reprocesar los rechazos por `juego_inexistente` cuando llegue el juego, usar más ficheros de reseñas y disparar el job por llegada de ficheros.
