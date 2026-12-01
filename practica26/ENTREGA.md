# Práctica 26: Dengeki Senmetsusen (Lakehouse Medallion + Power BI + ML con PySpark)

| Recurso | Nombre |
|---|---|
| Imagen | `spark-curso:4.1.4` (Spark 4.1.4) |
| Contenedor | `jupyter`, Spark en `local[*]` |
| Catálogo | Hive metastore (Derby) |
| Bases de datos | `nebula_bronze`, `nebula_silver`, `nebula_gold`, `nebula_ml` |
| Datos | `C:\cursos\spark-cluster\datos\nebulaplay` |
| Dashboard | `Dashboard_NebulaPlay` |

## 0. Preparación

Como dice el profesor, la hacemos en local sin clúster. Levantamos solo el contenedor `jupyter` y en cada `SparkSession` ponemos `.master("local[*]")` y `spark.driver.memory` a 6g.

Añadimos matplotlib, seaborn y scikit-learn al bloque 4 del `Dockerfile`, reconstruimos la imagen y recreamos el contenedor.

```plain text
matplotlib 3.10.9 | seaborn 0.13.2 | sklearn 1.7.2 | pandas 2.3.3
```

Creamos la carpeta `nebulaplay` con los 6 notebooks y los ejecutamos en orden, uno cada vez.

## 1. Generación de datos

Ejecutamos [`01_generacion_datos.ipynb`](notebooks/01_generacion_datos.ipynb). 15.000 clientes, 400 contenidos, 147.700 pagos, 780.638 visualizaciones y 20.896 tickets. El 40,4 % de los clientes se dio de baja.

```plain text
2026-02: activos= 8680  bajas= 345  sesiones=  46489
2026-03: activos= 8854  bajas= 503  sesiones=  44285
2026-04: activos= 8884  bajas= 523  sesiones=  43608
2026-08: activos= 9365  bajas= 419  sesiones=  38287
```

En marzo de 2026 suben las bajas por la subida de precio.

Al exportar el enunciado se perdió un espacio en `f"{p} {n}"` de la celda 3 y salían títulos como «OperaciónOrión». Lo corregimos (no cambia ningún número).

## 2. Bronze

Ejecutamos [`02_bronze.ipynb`](notebooks/02_bronze.ipynb). Todo como texto, con `_fichero_origen`, `_fuente` e `_ingesta_ts`.

```plain text
✅ nebula_bronze.clientes           15,075 filas
✅ nebula_bronze.contenidos            400 filas
✅ nebula_bronze.pagos             147,700 filas
✅ nebula_bronze.tickets            20,896 filas
✅ nebula_bronze.tipos_cambio           80 filas
✅ nebula_bronze.visualizaciones   788,444 filas
```

Suciedad en pagos: 5.896 importes con coma, 738 vacíos y 7.470 fechas dd/MM/yyyy.

## 3. Silver

Ejecutamos [`03_silver.ipynb`](notebooks/03_silver.ipynb). Normalizamos países y dispositivos, edades fuera de 18-100 a nulo, fechas en dos formatos, coma decimal, conversión a EUR y quitamos duplicados y huérfanos.

```plain text
+------+-----------+---------+
|moneda|media_local|media_eur|
+------+-----------+---------+
|   EUR|      10.14|    10.14|
|   MXN|     211.87|    10.17|
|   COP|   44306.61|     9.99|
|   ARS|   13865.31|     9.99|
+------+-----------+---------+

+---------------+------------+------------+-----------+--------------+
|          tabla|filas_bronze|filas_silver|descartadas|pct_descartado|
+---------------+------------+------------+-----------+--------------+
|       clientes|       15075|       15000|         75|           0.5|
|     contenidos|         400|         400|          0|           0.0|
|          pagos|      147700|      146962|        738|           0.5|
|visualizaciones|      788444|      773648|      14796|          1.88|
|        tickets|       20896|       20777|        119|          0.57|
+---------------+------------+------------+-----------+--------------+
```

125 clientes con edad no válida (se quedan con edad nula). `visualizaciones` se guarda particionada por `anio_mes`.

## 4. Gold

Ejecutamos [`04_gold.ipynb`](notebooks/04_gold.ipynb). 7 tablas: `kpi_mensual` (20), `kpi_pais_plan` (300), `engagement` (8.659), `ranking_contenidos` (400), `bajas_detalle` (2.745), `cohortes_retencion` (210) y `soporte` (80). Las exportamos a CSV en `powerbi/`.

```plain text
|2025-09 |6297       |494  |263  |4.34          |61299.75|9.85    |NULL                     |
|2025-10 |7283       |1262 |276  |4.38          |70857.36|9.85    |Estreno «El último Faro» |
|2026-02 |8335       |568  |345  |4.25          |80454.33|9.85    |NULL                     |
|2026-03 |8351       |519  |503  |6.03          |88952.61|10.67   |Subida de precio Estándar|
|2026-04 |8361       |533  |523  |6.26          |88582.5 |10.61   |NULL                     |
```

## 5. Dashboard en Power BI

El dashboard lo hacemos como proyecto de Power BI ([`powerbi/`](powerbi/)): modelo en TMDL y páginas en PBIR, generado con [`generar_pbip.py`](powerbi/generar_pbip.py). Las 7 tablas se importan con tipos en cultura `en-US`, así que no hace falta cambiar la configuración regional. Sin jerarquía de fechas automática. Lo abrimos, actualizamos y guardamos como [`Dashboard_NebulaPlay.pbix`](powerbi/Dashboard_NebulaPlay.pbix).

Medidas: `MRR último mes`, `Clientes activos`, `MRR vs año anterior %`, `Churn medio %` y `ARPU`.

Página «Negocio»: 4 tarjetas, altas/bajas/churn, MRR por país, ARPU por plan, motivos de baja, segmentación por plan y nota con los dos eventos.

![Página Negocio](capturas/01_pbi_negocio.png)

Página «Contenido y soporte»: top 10 contenidos, horas por tipo y dispositivo, matriz de cohortes con escala de color, satisfacción de soporte y horas del contenido nº 1.

![Página Contenido y soporte](capturas/02_pbi_contenido_soporte.png)

La cohorte de octubre de 2025 (estreno) está al 70,7 % a los 6 meses; las vecinas, septiembre y noviembre, al 84,6 % y al 77,4 %.

## 6. Características para el modelo de bajas

Ejecutamos [`05_features_churn.ipynb`](notebooks/05_features_churn.ipynb). Fotos mensuales de marzo a junio para train, julio para test y agosto para scoring (8.368 clientes).

```plain text
+--------+-----------+--------+-------------+
|conjunto|fecha_corte|clientes|pct_bajas_30d|
+--------+-----------+--------+-------------+
|   train| 2026-03-31|    7848|         6.54|
|   train| 2026-04-30|    7828|         5.84|
|   train| 2026-05-31|    7901|         4.89|
|   train| 2026-06-30|    8025|         4.87|
|    test| 2026-07-31|    8197|         4.88|
+--------+-----------+--------+-------------+
```

![Tasa de baja por segmento](figuras/01_tasa_baja_segmentos.png)

![Consumo frente a baja](figuras/02_consumo_vs_baja.png)

![Pagos, soporte y precio](figuras/03_pagos_soporte_precio.png)

![Correlaciones](figuras/04_correlaciones.png)

Las variables más correlacionadas con la baja son `horas_30d` (-0,16), `sesiones_30d` (-0,16), `satisfaccion_media_90d` (-0,15) y `pagos_fallidos_90d` (0,11).

## 7. Modelo

Ejecutamos [`06_modelo_churn.ipynb`](notebooks/06_modelo_churn.ipynb). Train 31.602 (5,5 % bajas), test 8.197 (4,9 %). Pesos: 9,04 para una baja y 0,53 para el resto.

```plain text
Regresión logística · AUC-ROC=0.821 · AUC-PR=0.212
{'maxDepth': 3, 'maxIter': 40} AUC-PR validación=0.316
{'maxDepth': 3, 'maxIter': 80} AUC-PR validación=0.320
{'maxDepth': 5, 'maxIter': 40} AUC-PR validación=0.312
{'maxDepth': 5, 'maxIter': 80} AUC-PR validación=0.301
Mejor GBT: maxDepth=3 · maxIter=80
GBT · AUC-ROC=0.846 · AUC-PR=0.282
```

El mejor GBT sale con `maxIter=80` (en el enunciado 40), con métricas muy parecidas.

| modelo | auc_roc | auc_pr | precision | recall | f1 | precision_top10 | recall_top10 | lift_top10 |
|---|---|---|---|---|---|---|---|---|
| Regresión logística | 0.821 | 0.215 | 0.122 | 0.780 | 0.211 | 0.200 | 0.410 | 4.1 |
| GBT | 0.846 | 0.285 | 0.145 | 0.740 | 0.243 | 0.234 | 0.480 | 4.8 |

![ROC y Precision-Recall](figuras/05_roc_pr.png)

![Matriz de confusión](figuras/06_confusion_probabilidades.png)

![Importancia de variables](figuras/07_importancia_variables.png)

![Ganancia y deciles](figuras/08_ganancia_deciles.png)

Contactando al 10 % con más riesgo se capturan el 48 % de las bajas (lift ×4,8).

## 8. Scoring y página «Riesgo de baja»

Guardamos el modelo en `modelos/churn_gbt` y las métricas en [`metricas.json`](metricas.json). Lo volvemos a cargar y puntuamos a los clientes activos a 31/08/2026.

```plain text
                 clientes  prob_media
segmento_riesgo
Alto                  842       0.812
Bajo                 5853       0.178
Medio                1673       0.567
```

Medidas `Clientes en riesgo alto` y `MRR en riesgo alto`. 842 clientes y 8.300 € al mes.

![Página Riesgo de baja](capturas/03_pbi_riesgo_baja.png)

## 9. Comprobación del catálogo

Ejecutamos [`07_comprobacion_catalogo.ipynb`](notebooks/07_comprobacion_catalogo.ipynb).

```plain text
nebula_bronze 6 tablas: clientes, contenidos, pagos, tickets, tipos_cambio, visualizaciones
nebula_silver 7 tablas: clientes, contenidos, informe_calidad, pagos, tickets, tipos_cambio, visualizaciones
nebula_gold   7 tablas: bajas_detalle, cohortes_retencion, engagement, kpi_mensual, kpi_pais_plan, ranking_contenidos, soporte
nebula_ml     4 tablas: dataset_churn, dataset_scoring, metricas_modelos, scoring_churn
```

## 10. Conclusiones para dirección

¿Compensó la subida de precio? Por poco. El MRR del plan Estándar pasa de 33.576 € en febrero a 40.546 € en marzo y se queda en unos 39.300 € en mayo, unos 6.000 € más al mes. De marzo a mayo hubo 1.505 bajas frente a las 1.035 que habría con el ritmo de febrero (345 al mes): 470 bajas de más, que con un ARPU de 10,6 € son unos 5.000 € al mes que ya no vuelven. Las bajas por precio pasan de 46 (dic-feb) a 422 (mar-may). El saldo es positivo, unos 1.000 € al mes, pero el churn no vuelve al 4,7 % hasta junio y los clientes que pagan Estándar bajan de 3.370 a 3.254.

¿Qué haría con la lista de riesgo alto? Son 842 clientes y unos 8.300 € al mes. El 44 % tiene algún pago fallido en 90 días y el 42 % lleva más de 30 días sin ver nada (mediana de 0,33 horas en el último mes). Llamaría primero a los de pago fallido para cambiar el método de pago, y a los que no ven nada les mandaría recomendaciones de su género favorito o un mes de descuento. Con el 10 % de más riesgo se cogen casi la mitad de las bajas del mes, así que el esfuerzo del equipo de retención está bien enfocado.
