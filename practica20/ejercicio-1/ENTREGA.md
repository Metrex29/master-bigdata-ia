# Práctica 20 - Ejercicio 1: Azure SQL a ADLS Gen2 con Data Factory

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-practica1` | Denmark East |
| Servidor SQL | `server-practica1-18fr` (usuario `admin18`) | France Central |
| Base de datos | `sqldb-ventas` (oferta gratuita) | France Central |
| Storage ADLS Gen2 | `stpractica118fr`, contenedor `datalake` | France Central |
| Data Factory | `adf-practica1-18fr` (V2) | France Central |

## 1. Azure SQL Database

Creamos el grupo de recursos `rg-practica1`.

![Grupo de recursos](capturas/01_grupo_recursos.jpg)

Creamos la base de datos con la oferta gratuita y la facturación por encima del límite deshabilitada. Creamos también el servidor `server-practica1-18` con autenticación SQL.

![Formulario SQL Database con oferta gratuita](capturas/02_sqldb_formulario_free.jpg)

![Revisar y crear (primer intento)](capturas/03_sqldb_revisar_crear.jpg)

### Base de datos en France Central

Creamos el servidor `server-practica1-18fr` y la base de datos `sqldb-ventas` con la oferta gratuita.

En Redes: punto de conexión público, permitir servicios de Azure en Sí y agregar la IP del cliente en Sí.

![Redes y firewall](capturas/08_sqldb_redes_firewall.jpg)

![Revisar y crear en France Central (coste 0)](capturas/09_sqldb_revisar_crear_france.jpg)

Esperamos a que termine el despliegue.

![Implementación completada](capturas/10_sqldb_implementacion_completada.png)

## 2. Modelo relacional

Entramos al editor de consultas con `admin18`.

```sql
SELECT DB_NAME() AS BaseDeDatos, ORIGINAL_LOGIN() AS UsuarioConectado;
```

![Conexión al editor de consultas](capturas/11_query_editor_conexion.png)

Ejecutamos [`01_modelo_ventas.sql`](01_modelo_ventas.sql) (tablas, vista `etl.vw_ventas_extraccion` y datos).

![Script del modelo ejecutado](capturas/12_script_modelo_ejecutado.png)

Validamos con [`02_validaciones.sql`](02_validaciones.sql): 10 clientes, 12 productos, 4 tiendas, 30 ventas, 30 filas en la vista.

![Recuentos](capturas/13_validacion_recuentos.png)

![Ventas por categoría](capturas/14_validacion_ventas_por_categoria.png)

## 3. ADLS Gen2

Creamos `stpractica118fr`: Estándar, carga "Análisis de macrodatos" (espacio de nombres jerárquico) y redundancia LRS.

![Espacio de nombres jerárquico habilitado](capturas/15_adls_espacio_nombres_jerarquico.png)

![Revisar y crear ADLS Gen2](capturas/16_adls_revisar_crear.png)

![Implementación completada](capturas/17_adls_implementacion_completada.png)

Creamos el contenedor `datalake` y las carpetas `raw/ventas/`.

![Contenedor datalake](capturas/18_adls_contenedor_datalake.png)

![Estructura raw/ventas](capturas/19_adls_estructura_raw_ventas.png)

## 4. Data Factory

Creamos `adf-practica1-18fr` (V2, sin Git).

![Datos básicos de ADF](capturas/20_adf_datos_basicos.png)

![Implementación completada](capturas/21_adf_implementacion_completada.png)

## 5. Permisos

En el IAM del storage asignamos el rol "Colaborador de datos de Storage Blob" a la identidad administrada de `adf-practica1-18fr`.

![Rol seleccionado](capturas/22_iam_rol_storage_blob_data_contributor.png)

![Revisión y asignación](capturas/23_iam_revision_asignacion.png)

## 6. Linked services

`ls_azure_sql_ventas`: servidor `server-practica1-18fr`, base de datos `sqldb-ventas`, autenticación SQL, Encrypt Mandatory. Test connection OK.

![Linked service SQL](capturas/25_ls_azure_sql_conexion_ok.png)

`ls_adls_gen2`: identidad administrada sobre `stpractica118fr`. Test connection OK.

![Linked service ADLS Gen2](capturas/24_ls_adls_gen2_conexion_ok.png)

Publicamos.

![Linked services publicados](capturas/26_linked_services_publicados.png)

## 7. Datasets

Origen `ds_sql_vw_ventas_extraccion`, apuntando a la vista `etl.vw_ventas_extraccion`.

![Propiedades del dataset de origen](capturas/27_ds_origen_propiedades.png)

![Preview data](capturas/28_ds_origen_preview.png)

![Esquema importado](capturas/29_ds_origen_schema.png)

Destino `ds_adls_raw_ventas_csv`: DelimitedText, file system `datalake`, cabecera en la primera fila, sin esquema. Parámetros `pDirectorio` y `pArchivo`, ruta `@dataset().pDirectorio` / `@dataset().pArchivo`.

![Parámetros del dataset](capturas/30_ds_destino_parametros.png)

![Ruta dinámica](capturas/31_ds_destino_connection_dinamica.png)

## 8. Pipeline `pl_sql_ventas_to_adls_raw`

Añadimos una Copy data `cp_vw_ventas_to_raw`.

Source, con query:

```sql
SELECT *, SYSUTCDATETIME() AS FechaExtraccionUtc FROM etl.vw_ventas_extraccion;
```

![Source](capturas/32_pipeline_source_query.png)

Sink:

```text
pDirectorio = @concat('raw/ventas/fecha_carga=', formatDateTime(utcNow(),'yyyy-MM-dd'))
pArchivo    = @concat('ventas_', formatDateTime(utcNow(),'yyyyMMdd_HHmmss'), '.csv')
```

![Sink](capturas/33_pipeline_sink_parametros.png)

Mapping: Import schemas.

![Mapping](capturas/34_pipeline_mapping.png)

Validate y Debug. Succeeded.

![Debug Succeeded](capturas/35_pipeline_debug_succeeded.png)

30 filas leídas, 30 escritas, 1 fichero.

![Detalle Copy](capturas/36_copy_detalle_30_filas.png)

Publish all.

## 9. Comprobación

Se ha creado el fichero `datalake/raw/ventas/fecha_carga=2026-11-23/ventas_20261123_105209.csv` (hora en UTC).

![CSV generado](capturas/37_adls_csv_generado.png)

Cabecera + 30 filas.

![Contenido del CSV](capturas/38_adls_csv_contenido.png)

## 10. Trigger

Creamos `trg_diario_ventas`: Schedule, cada día a las 02:00. Publicamos.

![Configuración del trigger](capturas/39_trigger_diario_config.png)

![Trigger iniciado](capturas/40_trigger_started.png)

Lanzamos Trigger now y lo comprobamos en Monitor. Succeeded.

![Monitor](capturas/41_monitor_pipeline_runs.png)
