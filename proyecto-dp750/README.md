# Proyecto final DP-750: pedidos, clientes y envíos en Azure Databricks

Carlos Raúl Picón · Máster IA y Big Data (Tajamar) · noviembre 2026

## 1. Descripción

Una tienda online ficticia recibe cada día tres ficheros de su sistema de pedidos: clientes (CSV), pedidos (Parquet) y envíos (JSON). Los ficheros vienen con errores: duplicados, nulos, importes negativos, fechas incoherentes, envíos de pedidos que no existen y, a veces, columnas cambiadas. Además los clientes cambian de dirección o de segmento y los pedidos cambian de estado, así que no basta con sobrescribir.

La solución carga esos ficheros de forma incremental en Unity Catalog siguiendo bronze → silver → gold. Separa lo que no cumple las reglas de calidad, guarda el historial de los clientes (SCD tipo 2), actualiza pedidos y envíos (SCD tipo 1) y publica un modelo dimensional con tres data marts. Todo lo orquesta un Lakeflow Job desplegado con un Databricks Asset Bundle. El job valida el resultado y falla si algo no cuadra.

Resultado: con 7,5 millones de pedidos y 30 millones de líneas de TPC-H, el pipeline procesa la primera carga en unos 3,5 minutos de serverless. La segunda carga solo inserta y actualiza lo que cambia. Una carga con datos rotos queda detenida en la validación sin llegar a ensuciar las tablas de consumo.

Bloques DP-750 implementados: A (entorno y Unity Catalog), B (seguridad y gobierno), C (ingesta y transformación), D (Delta, modelado e incremental), E (calidad), F (orquestación), G (optimización) y H (bundle, tests y despliegue reproducible). Corresponde al nivel 3 del enunciado.

## 2. Arquitectura

![Arquitectura](docs/arquitectura.png)

1. `generar_datos.py` hace de sistema de origen: parte de `samples.tpch` y deja en el volumen `bronze.landing` los ficheros de cada carga, con errores metidos a propósito.
2. `01_ingesta_bronze` usa Auto Loader (`availableNow`) para leer solo los ficheros nuevos. Añade el fichero de origen, la carga y la fecha de ingesta. Lo que no encaja con el esquema va a `_rescued_data`.
3. `02a/02b/02c` aplican las reglas de `src/calidad.py`, mandan lo rechazado a `silver.rechazos` con el motivo, quitan duplicados y hacen `MERGE` en silver.
4. `03_gold` recalcula las dimensiones, la tabla de hechos y los tres data marts.
5. `04_validacion` cuadra bronze con silver y silver con gold y comprueba claves y umbrales. Si algo falla, el job termina en error.

## 3. Tecnologías

Azure Databricks (Premium, cómputo serverless), Unity Catalog (catálogo, esquemas, volumen, grants, máscaras de columna, filtros de fila, etiquetas, linaje), Delta Lake (MERGE, historial, time travel, liquid clustering, OPTIMIZE), Auto Loader, PySpark, Spark SQL, Lakeflow Jobs, Databricks Asset Bundles, Databricks CLI, pytest, SQL warehouse serverless, Git/GitHub.

## 4. Instalación y configuración

Requisitos: un workspace de Azure Databricks con Unity Catalog y cómputo serverless, permiso para crear catálogos (o un catálogo ya creado) y el Databricks CLI (probado con la v1.26.0) autenticado contra el workspace.

```bash
# 1. Autenticarse (abre el navegador; no se guarda ningún token en el repo)
databricks auth login --host https://<workspace>.azuredatabricks.net --profile proyecto
export DATABRICKS_CONFIG_PROFILE=proyecto

# 2. Crear catálogo, esquemas y volumen (en el editor SQL o con el CLI)
#    sql/01_catalogo_y_esquemas.sql  -> cambiar MANAGED LOCATION por la del workspace
#    o quitarla si el metastore tiene ubicación raíz.

# 3. Desplegar los dos jobs y el código
databricks bundle validate
databricks bundle deploy -t dev

# 4. Primera carga
databricks bundle run generar_datos    --params carga=carga_1
databricks bundle run pipeline_pedidos --params carga=carga_1

# 5. Segunda carga (incremental) y carga con errores
databricks bundle run generar_datos    --params carga=carga_2
databricks bundle run pipeline_pedidos --params carga=carga_2
databricks bundle run generar_datos    --params carga=carga_3
databricks bundle run pipeline_pedidos --params carga=carga_3   # termina en error a propósito

# 6. Seguridad y optimización
#    sql/03_seguridad.sql (después de la primera carga)
#    notebooks/05_preparar_optimizacion.py y luego sql/04_optimizacion.sql
```

Si el catálogo se llama distinto, se cambia la variable `catalogo` en `databricks.yml` o se pasa `--var catalogo=<nombre>`.

Configuración manual que no está en el bundle: la creación del catálogo (necesita una ubicación gestionada del workspace) y los grupos de workspace `pii_lectores` y `ventas_global`, que se usan en la demostración de la máscara y del filtro de fila.

## 5. Datos y modelo

### Fuentes

Los datos son sintéticos. Salen del dataset público TPC-H que trae Databricks (`samples.tpch`): 750.000 clientes, 7,5 millones de pedidos y 30 millones de líneas de pedido. No hay datos personales reales: los nombres son del tipo `Customer#000000001` y el correo de la carga 3 es `cliente@ejemplo.com`.

`notebooks/generar_datos.py` los convierte en ficheros y les mete errores a propósito, eligiendo las filas con módulos sobre la clave para que el resultado sea siempre el mismo:

| Carga | clientes (CSV) | pedidos (Parquet) | envíos (JSON) |
|---|---|---|---|
| carga_1 | 750.150 filas: 150 nombres nulos, 150 segmentos `DESCONOCIDO`, 75 ids nulos, 150 duplicados | 6.832.173 filas (hasta 1997): 278 importes negativos, 280 fechas nulas, 274 duplicados | 1.137.325 envíos de pedidos de 1997: 50 con entrega anterior al envío, 47 sin transportista |
| carga_2 | 6.350 filas: 5.000 cambios de dirección o segmento, 1.000 clientes nuevos, 300 repetidos, 50 nombres nulos | 670.101 filas: pedidos de 1998, 2.000 cambios de estado, 500 repetidos de la carga 1 | 668.148 envíos de 1998 (algunos en tránsito) y correcciones de la carga 1 |
| carga_3 | 500 filas con la columna `segmento` renombrada a `segment` y una columna nueva `email` | 1.000 pedidos con importe negativo | (sin fichero) |

En `data/sample/` hay muestras pequeñas de cada fichero.

### Modelo

```
bronze (tal cual llega + auditoría)      silver (validado, con historial)               gold (consumo)
clientes_raw  ─────────────────────────► clientes  SCD2: cliente_sk, valido_desde,     ► dim_cliente (+ país y región)
                                                     valido_hasta, es_actual, hash
pedidos_raw   ─────────────────────────► pedidos   SCD1: fecha_alta, fecha_actualiz.   ► fact_pedidos ◄─ dim_fecha
envios_raw    ─────────────────────────► envios    SCD1: dias_entrega, con_retraso    ┘
                                         rechazos (fuente, carga, motivo, registro)     ► mart_ventas_mensuales
                                         metricas_calidad (leídos, rechazados, ...)    ► mart_rendimiento_envios
                                         validaciones (comprobación, ok, detalle)      ► mart_top_clientes
```

Columnas de auditoría en bronze: `_archivo`, `_carga`, `_fecha_ingesta` y `_rescued_data`.

### Reglas de calidad (`src/calidad.py`)

| Fuente | Reglas |
|---|---|
| clientes | id no nulo, nombre no vacío, segmento dentro de los 5 válidos, sin columnas inesperadas (`_rescued_data` nulo) |
| pedidos | id y cliente no nulos, importe > 0, fecha no nula, estado en O/F/P |
| envíos | id no nulo, transportista no nulo, entrega >= envío, el pedido existe en `silver.pedidos` |

Un registro que incumple alguna regla va a `silver.rechazos` con todos los motivos separados por comas y el registro completo en JSON. Además, `04_validacion` para el job si el porcentaje de rechazos de una fuente supera el umbral (`umbral_rechazo`, 1 % por defecto).

### Decisiones

- Objetos gestionados: todas las tablas y el volumen son managed. No hacía falta compartir los ficheros con otro sistema y así Unity Catalog se encarga del almacenamiento y del borrado.
- Nombres: catálogo `proyecto_dp750_carlos`, porque el metastore es compartido. Las tablas de bronze terminan en `_raw`, en gold se usan los prefijos `dim_`, `fact_` y `mart_`, y todo va en minúsculas y en español.
- Cómputo: serverless para jobs y notebooks y SQL warehouse serverless para las consultas. En Azure for Students no hay cuota para clústeres clásicos y además serverless arranca en segundos y solo cobra mientras se usa.
- Gold se recalcula entero en cada ejecución. El historial ya está en silver y así gold no se puede desalinear. La máscara y el filtro de fila se conservan después del `CREATE OR REPLACE` (comprobado con una tabla de prueba).

## 6. Ejemplos de ejecución

Todas las capturas están en `capturas/`. El recorrido completo, con explicaciones, está en `docs/proyecto.pdf`.

### Carga 1

`databricks bundle run pipeline_pedidos --params carga=carga_1`: 7 tareas en serverless y 3 min 32 s.

![Job carga 1](capturas/04_job_carga1_ok.png)

| fuente | leídos | rechazados | duplicados | insertados |
|---|---|---|---|---|
| clientes | 750.150 | 375 | 150 | 749.625 |
| pedidos | 6.832.173 | 558 | 274 | 6.831.341 |
| envíos | 1.137.325 | 192 | 0 | 1.137.133 |

Los 192 envíos rechazados son 50 con fechas incoherentes, 47 sin transportista y 95 cuyo pedido se había rechazado antes. Las 11 comprobaciones de `04_validacion` salen OK.

### Carga 2 (incremental)

| fuente | leídos | rechazados | insertados | actualizados |
|---|---|---|---|---|
| clientes | 6.350 | 50 | 6.150 | 5.000 |
| pedidos | 670.101 | 22 | 668.079 | 2.000 |
| envíos | 668.148 | 22 | 668.126 | 0 |

- Clientes: los 5.000 cambios cierran su versión anterior (`es_actual = false`, `valido_hasta` informado) e insertan una nueva. Se insertan 6.150 filas: 5.000 versiones nuevas, 1.000 clientes nuevos y 150 clientes que en la carga 1 se rechazaron por nombre nulo y ahora llegan bien. Los 300 repetidos no generan versión porque su hash no cambia.
- Pedidos: 2.000 pasan a estado `F` (SCD1). Los 500 repetidos sin cambios no tocan la tabla porque el `WHEN MATCHED` solo actualiza si cambia algo.
- Antes y después: `silver.pedidos` pasa de 6.831.341 a 7.499.420 filas y `silver.clientes` de 749.625 actuales a 750.775 actuales más 5.000 históricas.

```sql
SELECT cliente_id, direccion, segmento, valido_desde, valido_hasta, es_actual
FROM silver.clientes WHERE cliente_id IN (150, 300) ORDER BY cliente_id, valido_desde;
```

![SCD2](capturas/11_scd2_clientes.png)

`DESCRIBE HISTORY silver.pedidos` muestra un `MERGE` por carga, y con `VERSION AS OF 1` se ve el pedido 102 en estado `O` antes de la carga 2 (ahora está en `F`).

### Carga 3 (entrada incorrecta)

El job falla en `validacion`: `clientes: rechazos <= 1% (500/500 = 100%)` y `pedidos: rechazos <= 1% (1000/1000 = 100%)`. Auto Loader no se rompe con el cambio de esquema: `segment` y `email` acaban en `_rescued_data` y los registros se rechazan con `segmento_no_valido,columnas_inesperadas`. Silver no recibe ninguno de esos registros y el job queda en rojo en el historial. El job tiene configurado un aviso por correo al propietario si falla.

![Fallo carga 3](capturas/15_validacion_error.png)

### Seguridad

`sql/03_seguridad.sql`: `GRANT USE CATALOG` y `SELECT` sobre gold a `account users` (bronze y silver sin permisos), una máscara en `dim_cliente.telefono`, un filtro de fila en `mart_top_clientes`, comentarios y etiquetas `pii`.

| | en pii_lectores | en ventas_global | teléfono cliente 1 | regiones visibles | filas top clientes |
|---|---|---|---|---|---|
| Antes de entrar en los grupos | false | false | `***-***-2988` | 1 (EUROPE) | 50 |
| Después | true | true | `25-989-741-2988` | 5 | 250 |

### Optimización

Consulta de ingresos por modo de envío de marzo de 1996 sobre `gold.lineas_pedido` (30 M de filas), en el SQL warehouse:

| | ficheros de la tabla | ficheros leídos | bytes leídos | tiempo (primera / segunda vez) |
|---|---|---|---|---|
| Antes: 400 ficheros con fechas mezcladas | 400 | 400 (0 % podado) | 812 MB | 1,62 s / 0,54 s |
| Después: `CLUSTER BY (l_shipdate)` + `OPTIMIZE FULL` | 16 | 1 (94 % podado) | 10,8 MB | 0,74 s / 0,36 s |

El resultado de la consulta es idéntico en los dos casos.

### Tests

`00_tests` ejecuta 7 tests de pytest sobre `src/calidad.py` como primera tarea del job: `7 passed in 16.45s`.

## 7. Conclusiones

Lo que más trabajo ha dado no es mover los datos sino demostrar que están bien. Por eso cada fuente deja métricas, cada rechazo guarda su motivo y el job termina con una validación que cuadra bronze, silver y gold.

Dificultades y cómo se resolvieron:

- El metastore no tiene ubicación raíz y `CREATE CATALOG` falla. Se crea con `MANAGED LOCATION` sobre la ubicación externa del workspace.
- Los grupos creados en el workspace no se pueden usar en un `GRANT` de Unity Catalog (`PRINCIPAL_DOES_NOT_EXIST`). Los permisos se dan a `account users` y la máscara y el filtro usan `is_member()`, que sí reconoce grupos de workspace.
- En TPC-H las claves de pedido no son consecutivas, así que algunos errores que el generador debía meter no aparecían. Se cambiaron los restos y se repitió la carga 1 desde cero.
- En serverless la tarea de validación se reintentó sola tras fallar. Un reintento no arregla datos malos, así que en el bundle queda `max_retries: 0`. No se ha vuelto a probar con otra carga errónea.
- `is_member()` tardó unos minutos en reflejar que el usuario ya estaba en los grupos.
- Sin cuota para clústeres clásicos no hay Spark UI. La optimización se mide con el Query Profile y el historial de consultas del SQL warehouse.

Mejoras posibles: pasar silver a Lakeflow Declarative Pipelines con expectations, usar `APPLY CHANGES` para el SCD2, tener una cuenta de servicio con grupos de cuenta para probar los permisos con otra identidad y añadir un trigger por llegada de ficheros en vez de la programación diaria.

## Estructura del repositorio

```
proyecto-dp750/
├── README.md
├── databricks.yml              # Asset Bundle: jobs generar_datos y pipeline_pedidos
├── requirements.txt            # solo para ejecutar los tests en local
├── notebooks/
│   ├── generar_datos.py        # simula el origen (carga_1, carga_2, carga_3)
│   ├── 00_tests.py             # pytest dentro del job
│   ├── 01_ingesta_bronze.py    # Auto Loader
│   ├── 02a_silver_clientes.py  # SCD2
│   ├── 02b_silver_pedidos.py   # SCD1
│   ├── 02c_silver_envios.py    # SCD1 + integridad referencial
│   ├── 03_gold.py              # dimensiones, hechos y data marts
│   ├── 04_validacion.py        # comprobaciones finales
│   └── 05_preparar_optimizacion.py
├── src/calidad.py              # reglas de calidad y utilidades
├── tests/                      # pytest
├── sql/                        # catálogo, consultas, seguridad, optimización
├── data/sample/                # muestras pequeñas de los ficheros de entrada
├── capturas/                   # evidencias
├── docs/                       # arquitectura, proyecto.md / proyecto.pdf
└── presentation/               # PowerPoint
```
