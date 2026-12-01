# Práctica 25: ETL en Azure Databricks (Medallion)

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-databricks-curso` | France Central |
| Workspace | `databricks-techventas-carlosfr` (Premium, Híbrido) | France Central |
| Grupo administrado | `databricks-rg-techventas-fr2` | France Central |
| Catálogo | `databricks_techventas_carlosfr` | |
| Cómputo | Serverless (entorno Standard v6, Spark 4.2.0) | |

## 0. Comprobación previa

Cuota de la suscripción Azure for Students: 6 vCPU en total; DSv2, DDSv4, Dv2 y DSv3 con límite 4; DDSv5, DASv5 y las v7 con límite 0.

![Cuota de vCPU](capturas/00_cuota_vcpu.png)

El plan Evaluación (Trial) no se admite en Azure for Students, así que usamos Premium.

![Trial no soportado](capturas/ERROR_01_trial_no_soportado.png)

## 1. Workspace

Creamos el workspace en France Central, Premium, tipo Híbrido, con el grupo administrado `databricks-rg-techventas-fr2`.

![Formulario del workspace](capturas/01_workspace_francecentral.png)

Esperamos a que termine el despliegue.

![Despliegue completado](capturas/02_despliegue_ok.png)

## 2. Clúster

Creamos `curso-scala-etl`: nodo único, 16.4 LTS (Scala 2.13, Spark 3.5.2), sin Photon, terminar a los 30 minutos.

El nodo que deja elegir es Standard_D4ds_v5 y falla por cuota (familia DDSv5 con límite 0).

![Error de cuota](capturas/ERROR_02_cluster_quota_D4ds_v5.png)

Standard_DS3_v2, D3_v2 y el resto de v2 salen como no disponibles para la suscripción. En Germany West Central pasaba lo mismo.

![DS3_v2 no disponible](capturas/ERROR_03_DS3_v2_no_disponible.png)

Terminamos el clúster. Como dice el profesor, pasamos a serverless.

## 3. Notebooks

Importamos [`01_generar_datos.scala`](notebooks/01_generar_datos.scala) y lo ejecutamos en serverless. Scala no está soportado en serverless en este workspace (probado también con el entorno v6).

![Scala en serverless](capturas/ERROR_04_scala_serverless.png)

Pasamos los cinco notebooks a PySpark ([`notebooks/pyspark/`](notebooks/pyspark/)) y los importamos en `etl-techventas/pyspark`.

![Notebooks importados](capturas/03_notebooks_importados.png)

## 4. Datos sintéticos

Ejecutamos [`01_generar_datos.py`](notebooks/pyspark/01_generar_datos.py). Catálogo `databricks_techventas_carlosfr`, volumen `default.techventas` con las carpetas raw, bronze, silver y gold.

![Volumen y rutas](capturas/04_volumen_rutas.png)

100 clientes, 20 productos y 2000 ventas con datos sucios.

![Productos](capturas/05b_productos.png)

![Ventas generadas](capturas/05_ventas_generadas.png)

## 5. Bronze

Ejecutamos [`02_etl_bronze.py`](notebooks/pyspark/02_etl_bronze.py). bronze.ventas 2000, clientes 100, productos 20.

![Tablas Bronze](capturas/06_bronze_tablas.png)

## 6. Silver

Ejecutamos [`03_etl_silver.py`](notebooks/pyspark/03_etl_silver.py). Quitamos NULL, negativos y duplicados y normalizamos fechas. 1848 ventas de 2000 (92,4 %).

![Tablas Silver](capturas/07_silver_tablas.png)

![Informe de calidad](capturas/08_silver_informe_calidad.png)

## 7. Gold

Ejecutamos [`04_etl_gold.py`](notebooks/pyspark/04_etl_gold.py). Cuatro tablas: ventas_mensual_categoria, kpi_segmento, ranking_productos y ventas_canal.

![KPIs por segmento](capturas/09b_gold_kpi_segmento.png)

Facturación total 1.953.741,60 €, categoría top Deportes, canal principal Teléfono.

![Resumen ejecutivo](capturas/09_gold_resumen.png)

## 8. Delta Lake avanzado

Ejecutamos [`05_delta_avanzado.py`](notebooks/pyspark/05_delta_avanzado.py). Historial con la versión 0 y lectura con `versionAsOf`. MERGE sobre V5, V12 y V23.

![MERGE](capturas/10_merge.png)

OPTIMIZE sobre silver.ventas: 1 fichero.

![OPTIMIZE](capturas/11_optimize.png)

Inventario de las 10 tablas.

![Inventario](capturas/12_inventario.png)

## 9. Dashboard en Databricks

Power BI Desktop no está instalado y publicar en Power BI desde Databricks pide Power BI Premium, así que hacemos el dashboard en Databricks (AI/BI) con el SQL warehouse `Serverless Starter Warehouse`.

![Conexión del warehouse](capturas/13_warehouse_conexion.png)

Importamos [`Dashboard_TechVentas.lvdash.json`](Dashboard_TechVentas.lvdash.json) en `etl-techventas` y lo publicamos. Tres tarjetas (facturación total, transacciones, ticket medio), ventas por mes por categoría, revenue por segmento y ciudad apilado, top productos y facturación por canal, con filtros de trimestre y categoría. El treemap lo cambiamos por barras porque Databricks no lo tiene.

![Dashboard parte 1](capturas/14_dashboard_1.png)

![Dashboard parte 2](capturas/15_dashboard_2.png)

Filtramos trimestre 1: la facturación baja a 482,98 mil y la línea muestra solo enero a marzo.

![Filtro trimestre 1](capturas/16_dashboard_filtro_t1.png)

## 10. Power BI Desktop

Creamos un workspace serverless `databricks-techventas-carlospbi` en France Central, ejecutamos los notebooks 01 a 04 y creamos el SQL warehouse `techventas-pbi` (2X-Small, parada a los 10 minutos).

![Conexión del warehouse](capturas/13b_warehouse_pbi_conexion.png)

En Power BI Desktop: Obtener datos, Azure Databricks, con el host y la ruta HTTP del warehouse, modo Importar y catálogo `databricks_techventas_carlospbi`. Autenticación con la cuenta de Microsoft Entra ID.

![Conexión en Power BI](capturas/17_powerbi_conexion.png)

Cargamos las 4 tablas de `gold` y montamos el informe: tarjeta de transacciones, líneas de facturación por categoría, área por canal, treemap de revenue por categoría y producto, barras de revenue por segmento y ciudad y un segmentador de ticket medio.

![Dashboard en Power BI](capturas/19_powerbi_dashboard.png)
