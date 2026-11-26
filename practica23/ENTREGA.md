# Práctica 23: Medallion + star schema en Microsoft Fabric

| Ítem | Nombre | Tipo |
|---|---|---|
| Área de trabajo | `WS-DP600-Lab-Carlos` | Prueba de Fabric, Spain Central |
| Bronze | `LH_Bronze` | Lakehouse |
| Silver | `LH_Silver` | Lakehouse |
| Gold | `WH_Gold` | Warehouse |
| Orquestación | `PL_Medallion` | Pipeline |
| Capa semántica | `SM_Ventas` | Semantic model (Direct Lake) |
| Consumo | `RPT_Ventas` | Informe |

## 0. Preparación

Entramos en Fabric con la cuenta de Tajamar.

![Inicio de Fabric](capturas/00_fabric_inicio.png)

Creamos el área de trabajo `WS-DP600-Lab`: tipo Prueba de Fabric, capacidad Trial en Spain Central.

![Nombre del área de trabajo](capturas/01a_workspace_nombre.png)

![Prueba de Fabric](capturas/01b_workspace_prueba_fabric.png)

### Error: nombre no disponible

El área de trabajo no aparece en la lista y al volver a crearla el nombre sale como no disponible. El nombre del área de trabajo tiene que ser único en todo el tenant de Tajamar y `WS-DP600-Lab` ya lo tenía registrado otra persona. Buscando `dp600` no aparece nada, así que no es nuestra.

![Nombre no disponible](capturas/ERROR_01_nombre_no_disponible.png)

Solución: creamos el área de trabajo como `WS-DP600-Lab-Carlos` y cambiamos el nombre en las rutas ABFS de los notebooks ([`01_nb_bronze_ingesta.py`](01_nb_bronze_ingesta.py) y [`02_nb_silver_limpieza.py`](02_nb_silver_limpieza.py)).

![Área de trabajo creada](capturas/02_workspace_creado.png)

Creamos el lakehouse `LH_Bronze` con los esquemas de almacén de lago de datos desmarcados.

![Formulario LH_Bronze](capturas/03_lh_bronze_formulario.png)

Creamos `LH_Silver` igual.

![Formulario LH_Silver](capturas/04_lh_silver_formulario.png)

Creamos el warehouse `WH_Gold`.

![Formulario WH_Gold](capturas/05_wh_gold_formulario.png)

Punto de control 0: los dos lakehouses con su punto de conexión de análisis SQL y el warehouse.

![Punto de control 0](capturas/06_pc0_workspace_items.png)

## 1. Bronze

Creamos el cuaderno `NB_01_Bronze_Ingesta`.

![Nuevo cuaderno](capturas/07_nb01_formulario.png)

Agregamos `LH_Bronze` desde el catálogo de OneLake. Queda como lakehouse predeterminado.

![Agregar LH_Bronze](capturas/08_nb01_agregar_lh_bronze.png)

![LH_Bronze predeterminado](capturas/09_nb01_lh_bronze_predeterminado.png)

Ejecutamos [`01_nb_bronze_ingesta.py`](01_nb_bronze_ingesta.py). productos 10, clientes 6, tiendas 3, ventas 1225 filas.

![Salida NB_01](capturas/10_pc1_nb01_salida_1225.png)

Punto de control 1: cuatro carpetas en `LH_Bronze/Files/raw`.

![Files/raw](capturas/11_pc1_files_raw.png)

## 2. Silver

Creamos el cuaderno `NB_02_Silver_Limpieza` y agregamos `LH_Silver` como lakehouse predeterminado.

![Nuevo cuaderno](capturas/12_nb02_formulario.png)

![Agregar LH_Silver](capturas/13_nb02_agregar_lh_silver.png)

Pegamos [`02_nb_silver_limpieza.py`](02_nb_silver_limpieza.py) en cuatro celdas y las ejecutamos en orden.

Celda 1: leemos Bronze por la ruta ABFS. 1225 líneas.

![Celda 1](capturas/14_nb02_celda1_1225.png)

Celda 2: productos sin el duplicado de P003 y P009 con "Sin subcategoría" y "Sin marca". 9 filas.

![Celda 2](capturas/15_nb02_celda2_productos.png)

Celda 3: ventas sin duplicados ni pedidos TEST, con las dos fechas en formato date. 1200 filas.

![Celda 3](capturas/16_pc2_nb02_celda3_1200.png)

Celda 4: escribimos las cuatro tablas Delta.

![Celda 4](capturas/17_nb02_celda4_tablas_delta.png)

Punto de control 2: cuatro tablas Delta en `LH_Silver/Tables`.

![Tablas de LH_Silver](capturas/18_pc2_lh_silver_tables.png)

## 3. Gold

En `WH_Gold`, nueva consulta SQL. Ejecutamos [`03_gold_ddl.sql`](03_gold_ddl.sql): esquema `gold`, cuatro dimensiones y `Fact_Sales`. 5 tablas.

![DDL Gold](capturas/19_gold_ddl_5_tablas.png)

Ejecutamos [`04_gold_dim_date.sql`](04_gold_dim_date.sql): calendario de 2024 a 2027 más el miembro -1. 1462 filas.

![Dim_Date](capturas/20_gold_dim_date_1462.png)

En el Explorador de `WH_Gold`, + Almacenes y agregamos el punto de conexión de análisis SQL de `LH_Silver`.

![Seleccionar LH_Silver](capturas/21a_gold_seleccionar_lh_silver.png)

![LH_Silver en el Explorador](capturas/21b_gold_explorador_lh_silver.png)

Ejecutamos [`05_gold_dimensiones.sql`](05_gold_dimensiones.sql) en una consulta nueva. Product 10, Store 4, Customer 7.

![Punto de control 3](capturas/22_pc3_gold_dimensiones_10_4_7.png)

Ejecutamos [`06_gold_fact_sales.sql`](06_gold_fact_sales.sql). 1200 filas y 0 lookups fallidos.

![Punto de control 4](capturas/23_pc4_gold_fact_1200_0_fallos.png)

Ejecutamos [`07_gold_constraints_vista.sql`](07_gold_constraints_vista.sql): PK y FK NOT ENFORCED.

![Constraints](capturas/24_gold_constraints.png)

Vista `gold.Dim_Order` creada, 1200 filas.

![Vista Dim_Order](capturas/25_gold_vista_dim_order.png)

## 4. Procedimientos de carga y SCD tipo 2

Creamos [`08_sp_dim_product.sql`](08_sp_dim_product.sql) (SCD tipo 1 con MERGE).

![SP Dim_Product](capturas/26_sp_dim_product.png)

Lo ejecutamos sin cambios en el origen. Sigue con 10 filas.

![EXEC sp_Load_Dim_Product](capturas/26b_sp_dim_product_exec_ok.png)

Creamos [`09_sp_dim_customer.sql`](09_sp_dim_customer.sql) (SCD tipo 2 en City, tipo 1 en Email y Segment).

![SP Dim_Customer](capturas/27_sp_dim_customer.png)

Creamos [`10_sp_fact_sales.sql`](10_sp_fact_sales.sql) (carga incremental de la fact).

![SP Fact_Sales](capturas/28_sp_fact_sales.png)

En `NB_02_Silver_Limpieza` añadimos una celda con [`11_nb_scd2_cambio_c001.py`](11_nb_scd2_cambio_c001.py) y la ejecutamos sola. C001 pasa a Zaragoza en Silver.

![C001 a Zaragoza](capturas/29_nb02_c001_zaragoza.png)

En `WH_Gold` ejecutamos `gold.sp_Load_Dim_Customer` ([`12_scd2_comprobacion.sql`](12_scd2_comprobacion.sql)). Punto de control 5: dos filas para C001, Madrid cerrada y Zaragoza vigente.

![Punto de control 5](capturas/30_pc5_c001_dos_versiones.png)

Las ventas de C001 siguen en la versión de Madrid: 190 líneas, 245455.02.

![Efecto en los hechos](capturas/31_scd2_ventas_madrid.png)

## 5. Pipeline

Creamos la canalización `PL_Medallion`.

![Nueva canalización](capturas/32a_pipeline_formulario.png)

### Error: actividades perdidas

Al volver al día siguiente, en el lienzo solo estaba la última actividad añadida. La canalización no se autoguarda como los cuadernos y las consultas SQL: la pestaña tenía el punto de cambios sin guardar y al cerrar se perdieron `01 - Bronze` y `02 - Silver`.

Solución: volvemos a crear las actividades y guardamos con Inicio, Guardar después de cada cambio.

Actividades unidas con Al completarse correctamente: `01 - Bronze` (cuaderno `NB_01_Bronze_Ingesta`), `02 - Silver` (`NB_02_Silver_Limpieza`), `03 - Dim Product`, `04 - Dim Customer` y `05 - Fact Sales` (procedimientos almacenados de `WH_Gold`).

![Configuración del procedimiento](capturas/32b_pipeline_sp_config.png)

Validar: sin errores.

![Lienzo con las 5 actividades](capturas/32_pipeline_lienzo_5.png)

Guardar y Ejecutar. Las 5 actividades en Correcto: 01 - Bronze 43 s, 02 - Silver 1 min 23 s, 03 - Dim Product 6 s, 04 - Dim Customer 6 s, 05 - Fact Sales 7 s.

![Salida del pipeline](capturas/33_pipeline_5_correcto.png)

Comprobamos en `WH_Gold` que la ejecución no duplica nada: Product 10, Customer 8, C001 2, Fact_Sales 1200.

![Comprobación tras el pipeline](capturas/34_pipeline_comprobacion.png)

## 6. Modelo semántico

Desde `WH_Gold`, nuevo modelo semántico `SM_Ventas`: Direct Lake en SQL, las cinco tablas de `gold` sin la vista `Dim_Order`.

![Nuevo modelo semántico](capturas/35_sm_ventas_crear.png)

![Vista de modelo](capturas/36_sm_ventas_vista_modelo.png)

Pasamos a Edición y creamos las relaciones con Administrar relaciones: `OrderDateKey`, `Product_SK`, `Customer_SK` y `Store_SK` activas, `ShipDateKey` inactiva. Todas varios a uno y dirección única.

### Error: cardinalidad al revés

En las relaciones con `Dim_Date` Fabric propone uno a varios (1:*). En Direct Lake no hay vista previa ni valida la cardinalidad, la deduce por el número de filas. La cambiamos a varios a uno (*:1).

Marcamos `Dim_Date` como tabla de fechas con `FullDate`, ordenamos `MonthName` por `Month` y creamos la jerarquía `Calendario` (Year, QuarterName, MonthName, Day). Ocultamos claves, columnas `Rec*` y las columnas numéricas de `Fact_Sales`.

![Relaciones y columnas ocultas](capturas/37_sm_relaciones.png)

Creamos la tabla `_Medidas = {BLANK()}` y las 13 medidas de [`13_medidas_dax.txt`](13_medidas_dax.txt) desde la vista de consultas DAX con `DEFINE MEASURE` y Actualizar modelo. Importes en moneda, porcentajes en porcentaje y recuentos en número entero con separador de miles.

![Medidas](capturas/38_sm_medidas.png)

![Jerarquía Calendario](capturas/39_sm_jerarquia.png)

### Error: Días Medios de Envío da 0

La medida del enunciado devuelve 0 sin filtros. Dentro de `AVERAGEX` el `CALCULATE` filtra la fila de `Fact_Sales`, pero ese filtro no llega a `Dim_Date` (la relación filtra de la dimensión a la fact), así que `MAX(Dim_Date[FullDate])` no queda filtrado por la fecha de envío. La dejamos como en el enunciado.

Punto de control 7: ejecutamos [`14_validacion_cruzada.sql`](14_validacion_cruzada.sql). VentasNetas 1537141.92, Unidades 3609, NumPedidos 1200, PctDescuento 0.0496. Coincide con las medidas DAX (Ventas Netas 1.537.141,92, Unidades 3.609, Nº Pedidos 1.200, % Descuento 5 %).

![Validación SQL](capturas/40_pc7_validacion_sql.png)

## 7. Informe

Desde `SM_Ventas`, nuevo informe guardado como `RPT_Ventas`.

Página Resumen ejecutivo: tarjeta con Ventas Netas, Unidades, Nº Pedidos y Ticket Medio; líneas de Ventas Netas y Ventas Netas AA por `YearMonth`; barras de Ventas Netas por `Category`; matriz con la jerarquía `Calendario` en filas, `Channel` en columnas y Ventas Netas y Variación YoY %; segmentaciones por `Year` y `Segment`.

![Resumen ejecutivo](capturas/41_rpt_pagina1_resumen.png)

Página Logística: columnas de Ventas Netas y Ventas por Fecha de Envío por `MonthName`, tarjeta de Días Medios de Envío y tabla por tienda. Las dos series cambian por mes y el total coincide (1.537.141,92 €). Días Medios de Envío sale 0,00 (error de la medida, parte 6).

![Logística](capturas/42_rpt_pagina2_logistica.png)

Página Efecto SCD2: tabla con `FullName`, `City`, Ventas Netas y Nº Pedidos, con Mostrar elementos sin datos en `City`, y segmentación por `CustomerCode` en C001. Ana García sale en Madrid con 245.455,02 € y 190 pedidos y en Zaragoza sin ventas.

![Efecto SCD2](capturas/43_rpt_pagina3_scd2.png)

## 8. Pipeline completo

En `PL_Medallion` añadimos tres actividades detrás de `05 - Fact Sales`, unidas con Al completarse correctamente:

- `06 - Refresh SM_Ventas`: actualización del modelo semántico. Conexión nueva Modelo semántico de Power BI con cuenta de organización, área de trabajo `WS-DP600-Lab-Carlos`, modelo `SM_Ventas`, tablas vacías (refresh completo).
- `07 - Correo Outlook`: correo electrónico de Office 365. Conexión nueva con la cuenta de Tajamar, asunto `PL_Medallion completado` y el cuerpo de [`15_correo_outlook.txt`](15_correo_outlook.txt).
- `08 - Aviso Teams`: Microsoft Teams, publicar en el chat de grupo `Alertas Fabric` con el mismo mensaje.

![Configuración Outlook](capturas/45_pipeline_outlook_config.png)

![Configuración Teams](capturas/46_pipeline_teams_config.png)

Sin la conexión y el destinatario del correo la canalización no se puede guardar (actividad no válida). Con todo configurado, Guardar y Ejecutar. Las 8 actividades en Correcto: Bronze 46 s, Silver 1 min 20 s, Dim Product 16 s, Dim Customer 4 s, Fact Sales 8 s, Refresh 20 s, Outlook 5 s, Teams 4 s.

![Pipeline completo](capturas/47_pipeline_8_correcto.png)

Correo recibido a las 20:37 en la cuenta de Tajamar.

![Correo recibido](capturas/48_correo_recibido.png)

Mensaje recibido en el chat `Alertas Fabric` a las 20:37, la hora de la actividad `08 - Aviso Teams`.

![Mensaje en Teams](capturas/49_teams_mensaje.png)

## 9. Extra: tres datamarts (no completado)

Al crear un Datamart, Fabric avisa de que Power BI retira los datamarts y solo deja crear un almacén en su lugar.

Probamos a sustituirlos por tres warehouses (`DM_Ventas`, `DM_Logistica`, `DM_Clientes`) alimentados desde `WH_Gold` con [`16_dm_ventas.sql`](16_dm_ventas.sql), [`17_dm_logistica.sql`](17_dm_logistica.sql) y [`18_dm_clientes.sql`](18_dm_clientes.sql), pero nos fue bastante mal: un script se ejecutó en el warehouse equivocado y las consultas daban error de objeto no encontrado. Como el extra es opcional, lo dejamos sin terminar.

![Warehouses DM en el área de trabajo](capturas/49b_datamarts_workspace.png)
