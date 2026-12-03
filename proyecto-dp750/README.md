# Proyecto final DP-750: catálogo y reseñas de Steam en Azure Databricks

Carlos Raúl Picón · Máster IA y Big Data (Tajamar) · diciembre 2026

## 1. Descripción

Un estudio de análisis de mercado de videojuegos (ficticio) quiere saber qué géneros y qué juegos gustan más en Steam, cómo evoluciona la opinión de los jugadores y si las rebajas cambian algo. Cada día recibe dos ficheros: el **catálogo de juegos** (CSV) y las **reseñas nuevas** (Parquet). Los datos son reales y públicos (Hugging Face), pero llegan con errores: juegos sin nombre o con precio negativo, reseñas duplicadas, horas de juego negativas, fechas incoherentes, reseñas de juegos que ya no están en el catálogo y, a veces, columnas cambiadas. Además los juegos cambian de precio y los usuarios editan sus reseñas, así que no basta con sobrescribir.

La solución carga esos ficheros de forma incremental en Unity Catalog siguiendo bronze → silver → gold. Separa lo que no cumple las reglas de calidad, guarda el historial de precios de cada juego (SCD tipo 2), actualiza las reseñas editadas (SCD tipo 1) y publica un modelo dimensional con tres data marts. Todo lo orquesta un Lakeflow Job desplegado con un Databricks Asset Bundle. El job valida silver **antes** de publicar gold y, si algo no cuadra, se detiene sin tocar las tablas de consumo.

Resultado: con 5,35 millones de reseñas y 124.146 juegos, el pipeline procesa la primera carga en 3,5 minutos de serverless. La segunda carga solo inserta y actualiza lo que cambia. Una carga con datos rotos queda detenida en la validación y gold se queda como estaba.

Bloques DP-750 implementados: A (entorno y Unity Catalog), B (seguridad y gobierno), C (ingesta y transformación), D (Delta, modelado e incremental), E (calidad), F (orquestación), G (optimización) y H (bundle, tests y despliegue reproducible). Corresponde al nivel 3 del enunciado.

## 2. Arquitectura

![Arquitectura](docs/arquitectura.png)

1. Los datasets de Hugging Face se suben una vez al volumen `bronze.origen`. `generar_datos.py` hace de sistema de origen: deja en `bronze.landing` los ficheros de cada carga, con errores metidos a propósito.
2. `01_ingesta_bronze` usa Auto Loader (`availableNow`) para leer solo los ficheros nuevos. Añade el fichero de origen, la carga y la fecha de ingesta. Lo que no encaja con el esquema va a `_rescued_data`.
3. `02a_silver_juegos` y `02b_silver_resenas` aplican las reglas de `src/calidad.py`, mandan lo rechazado a `silver.rechazos` con el motivo, quitan duplicados y hacen `MERGE` en silver.
4. `04_validacion` (fase silver) cuadra bronze con silver, comprueba claves y el umbral de rechazos. Si falla, el job se para aquí.
5. `03_gold` recalcula las dimensiones, la tabla de hechos y los tres data marts.
6. `04_validacion` (fase gold) cuadra gold con silver.

## 3. Tecnologías

Azure Databricks (Premium, workspace serverless), Unity Catalog (catálogo, esquemas, volúmenes, grants, máscaras de columna, filtros de fila, etiquetas, linaje), Delta Lake (MERGE, historial, time travel, liquid clustering, OPTIMIZE), Auto Loader, PySpark, Spark SQL, Lakeflow Jobs, Databricks Asset Bundles, Databricks CLI, pytest, SQL warehouse serverless, Git/GitHub.

## 4. Instalación y configuración

Requisitos: un workspace de Azure Databricks con Unity Catalog y cómputo serverless, permiso para crear catálogos, un SQL warehouse y el Databricks CLI (probado con la v1.26.0).

```bash
# 1. Autenticarse (abre el navegador; no se guarda ningún token en el repo)
databricks auth login --host https://<workspace>.azuredatabricks.net --profile steam
export DATABRICKS_CONFIG_PROFILE=steam

# 2. Crear catálogo, esquemas y volúmenes: sql/01_catalogo_y_esquemas.sql en el editor SQL

# 3. Descargar los datos (unos 1,2 GB) y subirlos al volumen origen
mkdir -p datos/juegos datos/resenas
curl -L -o datos/juegos/games.parquet \
  https://huggingface.co/datasets/FronkonGames/steam-games-dataset/resolve/main/data/train-00000-of-00001.parquet
for i in $(seq 0 29); do curl -L -o datos/resenas/part.$i.parquet \
  https://huggingface.co/datasets/adde023/steam-reviews/resolve/main/part.$i.parquet; done
databricks fs cp -r datos/juegos  dbfs:/Volumes/proyecto_dp750_steam/bronze/origen/juegos
databricks fs cp -r datos/resenas dbfs:/Volumes/proyecto_dp750_steam/bronze/origen/resenas

# 4. Desplegar los dos jobs y el código
databricks bundle validate
databricks bundle deploy -t dev

# 5. Primera carga, segunda (incremental) y tercera (con errores)
databricks bundle run generar_datos  --params carga=carga_1
databricks bundle run pipeline_steam --params carga=carga_1
databricks bundle run generar_datos  --params carga=carga_2
databricks bundle run pipeline_steam --params carga=carga_2
databricks bundle run generar_datos  --params carga=carga_3
databricks bundle run pipeline_steam --params carga=carga_3   # termina en error a propósito

# 6. Seguridad y optimización
#    sql/03_seguridad.sql (después de la primera carga)
#    notebooks/05_preparar_optimizacion.py y luego sql/04_optimizacion.sql
```

Si el catálogo se llama distinto, se cambia la variable `catalogo` en `databricks.yml` o se pasa `--var catalogo=<nombre>`. El host del workspace sale del perfil del CLI.

Configuración manual que no está en el bundle: la creación del catálogo y los volúmenes, la subida de los datasets y los grupos `pii_lectores` y `analistas_global`, que se usan en la demostración de la máscara y del filtro de fila.

## 5. Datos y modelo

### Fuentes

| Dataset (Hugging Face) | Contenido | Licencia | Uso |
|---|---|---|---|
| `FronkonGames/steam-games-dataset` | 124.146 juegos: precio, géneros, desarrolladora, editora, reseñas positivas y negativas, jugadores | MIT | catálogo de juegos |
| `adde023/steam-reviews` (de *kieranpoc* en Kaggle) | 113 M reseñas de Steam; se usan 30 de sus 663 ficheros: **5.348.501 reseñas de 4.795 juegos** (2011-2023) | CC BY-NC 4.0 | reseñas |

Privacidad: el `steamid` del autor se transforma en un hash SHA-256 al generar los ficheros y el texto de la reseña no se copia (solo su longitud). En GitHub solo hay 20 filas de muestra de cada fuente (`data/sample/`), ya seudonimizadas.

`notebooks/generar_datos.py` convierte los datasets en las cargas de cada día y les mete errores a propósito, eligiendo las filas con restos sobre la clave para que el resultado sea siempre el mismo:

| Carga | juegos (CSV) | reseñas (Parquet) |
|---|---|---|
| carga_1 | 122.986 filas: catálogo sin los ~1.200 juegos "futuros", con 54 nombres nulos, 62 precios negativos, 29 ids nulos y 64 duplicados | 4.354.958 reseñas hasta 2022: 214 con horas negativas, 198 sin recomendación, 216 con fechas incoherentes, 211 duplicadas |
| carga_2 | 6.627 filas: 5.000 rebajas del 50 %, los juegos nuevos, 300 repetidos sin cambios, 50 erróneos y las correcciones de la carga 1 | 996.263 reseñas de 2023 y de los juegos nuevos, 2.000 reseñas editadas y 500 repetidas |
| carga_3 | 500 filas con la columna `precio` renombrada a `price` y una columna nueva `descuento` | 1.000 reseñas con horas negativas y sin recomendación |

Las reseñas tienen además un error **real**: 192.116 reseñas (4,4 %) son de juegos que ya no están en el catálogo. Por eso el umbral de rechazo es del 5 % y no del 1 %.

### Modelo

```
bronze (tal cual llega + auditoría)      silver (validado, con historial)                gold (consumo)
juegos_raw   ──────────────────────────► juegos   SCD2: juego_sk, valido_desde,          ► dim_juego (todas las versiones)
                                                  valido_hasta, es_actual, hash
resenas_raw  ──────────────────────────► resenas  SCD1: fecha_alta, fecha_modificacion    ► fact_resenas ◄─ dim_fecha
                                         rechazos (fuente, carga, motivo, registro)      ► mart_valoracion_generos
                                         metricas_calidad (leídos, rechazados, ...)     ► mart_resenas_mensuales
                                         validaciones (fase, comprobación, ok)          ► mart_top_juegos
```

Columnas de auditoría en bronze: `_archivo`, `_carga`, `_fecha_ingesta` y `_rescued_data`.

`fact_resenas` guarda el `juego_sk` de la versión del juego vigente cuando se cargó la reseña (y su precio, `precio_en_carga`). Así el historial del SCD2 se usa también en gold: una reseña de 2022 conserva el precio de 2022 aunque el juego se rebaje después.

### Reglas de calidad (`src/calidad.py`)

| Fuente | Reglas |
|---|---|
| juegos | appid no nulo, nombre no vacío, precio entre 0 y 1.000, sin columnas inesperadas (`_rescued_data` nulo) |
| reseñas | id, appid y recomendación no nulos, horas jugadas >= 0, actualización >= creación, el juego existe en `silver.juegos` |

Un registro que incumple alguna regla va a `silver.rechazos` con todos los motivos separados por comas y el registro completo en JSON. Además, `04_validacion` para el job antes de gold si el porcentaje de rechazos de una fuente supera el umbral (`umbral_rechazo`, 5 % por defecto).

### Decisiones

- Objetos gestionados: todas las tablas y los volúmenes son managed. Unity Catalog se encarga del almacenamiento y del borrado.
- Nombres: catálogo `proyecto_dp750_steam`, porque el metastore es compartido con otros alumnos. Las tablas de bronze terminan en `_raw`, en gold se usan los prefijos `dim_`, `fact_` y `mart_`, todo en minúsculas y en español.
- Cómputo: workspace serverless; jobs y notebooks en serverless y un SQL warehouse serverless 2X-Small para las consultas. El enunciado permite usar clúster o no, y en Azure for Students no hay cuota para clústeres clásicos.
- Validación en dos fases: la de silver va antes de gold, así que una carga que supera el umbral no llega a las tablas de consumo.
- Escrituras idempotentes: repetir una carga borra antes sus rechazos y métricas, y los `MERGE` no cambian nada si los datos son los mismos.
- Gold se recalcula entero en cada ejecución. El historial ya está en silver y así gold no se puede desalinear. La máscara y el filtro de fila se conservan después del `CREATE OR REPLACE`.

## 6. Ejemplos de ejecución

Todas las capturas están en `capturas/`. El recorrido completo, con explicaciones, está en `docs/proyecto.pdf`.

### Carga 1

`databricks bundle run pipeline_steam --params carga=carga_1`: 8 tareas en serverless y 3 min 30 s.

![Job carga 1](capturas/03_job_carga1_ok.jpg)

| fuente | leídos | rechazados | duplicados | insertados |
|---|---|---|---|---|
| juegos | 122.986 | 145 | 64 | 122.777 |
| reseñas | 4.354.958 | 192.777 | 211 | 4.161.970 |

Las 10 comprobaciones de `04_validacion` salen OK.

### Carga 2 (incremental)

| fuente | leídos | rechazados | insertados | actualizados |
|---|---|---|---|---|
| juegos | 6.627 | 50 | 6.277 | 5.000 |
| reseñas | 996.263 | 14.541 | 979.385 | 1.866 |

- Juegos: las 5.000 rebajas cierran su versión anterior (`es_actual = false`, `valido_hasta` informado) e insertan una nueva. Se insertan 6.277 filas: 5.000 versiones nuevas y 1.277 juegos nuevos o que en la carga 1 se rechazaron por nombre nulo y ahora llegan bien. Los 300 repetidos no generan versión porque su hash no cambia. Por ejemplo, Terraria pasa de 4,99 a 2,50 USD.
- Reseñas: 979.385 nuevas y 1.866 actualizadas (SCD1). De las 2.000 reseñas editadas, 134 son de juegos que no están en el catálogo y se rechazan. Las 500 repetidas sin cambios no tocan la tabla porque el `WHEN MATCHED` solo actualiza si `fecha_actualizacion` es posterior.
- En gold, las reseñas de 2022 de Terraria conservan `precio_en_carga = 4,99` y las nuevas tienen 2,50 (`capturas/11_precio_en_carga.png`).
- Antes y después: `silver.resenas` pasa de 4.161.970 a 5.141.355 filas y `silver.juegos` de 122.777 juegos actuales a 124.054 actuales más 5.000 versiones históricas.

![SCD2](capturas/10_scd2_juegos.png)

`DESCRIBE HISTORY silver.resenas` muestra un `MERGE` por carga, y con `VERSION AS OF 1` se ve una reseña editada tal como estaba antes de la carga 2.

### Carga 3 (entrada incorrecta)

El job falla en `validacion_silver`: `juegos: rechazos <= 5% (500/500 = 100.00%)` y `resenas: rechazos <= 5% (1000/1000 = 100.00%)`. Auto Loader no se rompe con el cambio de esquema: `price` y `descuento` acaban en `_rescued_data` y los juegos se rechazan con `precio_no_valido,columnas_inesperadas`. Las reseñas se rechazan con `recomendado_nulo,horas_negativas`. Las tareas `gold` y `validacion_gold` quedan en *Upstream failed*: gold no se recalcula y se queda como tras la carga 2. El job tiene configurado un aviso por correo al propietario si falla.

![Fallo carga 3](capturas/15_job_carga3_fallo.jpg)

### Seguridad

`sql/03_seguridad.sql`: `GRANT USE CATALOG` y `SELECT` sobre gold a `account users` (bronze y silver sin permisos), una máscara en `fact_resenas.usuario_hash`, un filtro de fila en `mart_top_juegos`, comentarios y etiquetas `pii`.

| | en pii_lectores | en analistas_global | usuario_hash de la reseña 54 | géneros visibles en top juegos | filas |
|---|---|---|---|---|---|
| Antes de entrar en los grupos | false | false | `****6d1a` | 2 (Action, Indie) | 20 |
| Después | true | true | `2f8d1bfd…7c6d1a` (completo) | 20 | 168 |

### Optimización

Consulta de reseñas de marzo de 2022 por idioma sobre `gold.resenas_opt` (copia de `fact_resenas` escrita en 400 ficheros desordenados, 4,16 M filas), en el SQL warehouse y sin caché:

| | ficheros de la tabla | ficheros leídos | bytes leídos | tiempo |
|---|---|---|---|---|
| Antes: 400 ficheros con fechas mezcladas | 400 | 400 | 107,9 MB | 5,10 s |
| Después: `CLUSTER BY (fecha_creacion)` + `OPTIMIZE FULL` | 2 | 2 | 28,3 MB | 0,87 s |

El resultado es idéntico. La tabla es pequeña (87 MB comprimida), así que después del `OPTIMIZE` quedan solo 2 ficheros y no hay ficheros que podar. La mejora viene de quitar el problema de los ficheros pequeños y de que, al estar ordenados por fecha, Delta se salta los grupos de filas de otros meses: se lee una cuarta parte de los bytes. No se ejecuta `VACUUM` para conservar el historial.

### Tests

`00_tests` ejecuta 7 tests de pytest sobre `src/calidad.py` como primera tarea del job: `7 passed in 13.54s`.

## 7. Conclusiones

Con datos reales los problemas no son los que uno mete a propósito. El 4,4 % de las reseñas son de juegos retirados de la tienda, y un juego con un error en el catálogo puede dejar huérfanas cientos de miles de reseñas. La validación antes de gold lo detectó en una de las pruebas (9,4 % de rechazos) y paró el job antes de publicar nada.

Dificultades y cómo se resolvieron:

- En Steam todos los `appid` son múltiplos de 10, así que los restos que usaba el generador para elegir filas con errores no se cumplían nunca. Se cambió a `appid div 10`.
- Al meter errores en juegos populares, sus reseñas se rechazaban por `juego_inexistente` y la carga superaba el umbral. Los errores del catálogo se meten ahora solo en juegos sin reseñas.
- El modo ANSI de serverless falla con `element_at` sobre listas vacías y con conversiones que desbordan (hay votos con valor 4.294.967.295). Se usan `try_element_at` y `try_cast`.
- El dataset de reseñas guarda los enteros como `double`; se convierten a `BIGINT` e `INT` al generar los ficheros.
- En la carga 3 serverless reintentó una vez la tarea `validacion_silver` aunque el bundle tiene `max_retries: 0` (en el historial aparece "By retry scheduler"). El reintento vuelve a fallar, que es lo correcto: una validación fallida no se arregla reintentando.
- Sin cuota para clústeres clásicos no hay Spark UI. La optimización se mide con el Query Profile y el historial de consultas del SQL warehouse.

Mejoras posibles: pasar silver a Lakeflow Declarative Pipelines con expectations y `APPLY CHANGES` para el SCD2, reprocesar los rechazos por `juego_inexistente` cuando llegue el juego, usar más ficheros de reseñas (el dataset completo tiene 113 M) y añadir un trigger por llegada de ficheros en vez de la programación diaria.

## Estructura del repositorio

```
proyecto-dp750/
├── README.md
├── databricks.yml              # Asset Bundle: jobs generar_datos y pipeline_steam
├── requirements.txt            # solo para ejecutar los tests en local
├── notebooks/
│   ├── generar_datos.py        # simula el origen (carga_1, carga_2, carga_3)
│   ├── 00_tests.py             # pytest dentro del job
│   ├── 01_ingesta_bronze.py    # Auto Loader
│   ├── 02a_silver_juegos.py    # SCD2
│   ├── 02b_silver_resenas.py   # SCD1 + integridad referencial
│   ├── 03_gold.py              # dimensiones, hechos y data marts
│   ├── 04_validacion.py        # comprobaciones (fase silver y fase gold)
│   └── 05_preparar_optimizacion.py
├── src/calidad.py              # reglas de calidad y utilidades
├── tests/                      # pytest
├── sql/                        # catálogo, consultas, seguridad, optimización
├── data/sample/                # muestras pequeñas y seudonimizadas
├── capturas/                   # evidencias
├── docs/                       # arquitectura, proyecto.md / proyecto.pdf, scripts
└── presentation/               # PowerPoint
```
