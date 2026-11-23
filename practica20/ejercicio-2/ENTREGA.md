# Práctica 20 - Ejercicio 2: Cosmos DB a ADLS Gen2 con Data Factory

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-practica2` | France Central |
| Cosmos DB for NoSQL | `cosmos-practica2-18fr` (Free Tier) | France Central |
| Base de datos / contenedor | `db-eventos` / `eventos` (partición `/usuario_id`, 400 RU/s) | - |
| Storage ADLS Gen2 | `stpractica218fr`, contenedor `datalake` | France Central |
| Data Factory | `adf-practica2-18fr` (V2) | France Central |

## 1. Cosmos DB

Creamos el grupo de recursos `rg-practica2`.

![Grupo de recursos](capturas/01_grupo_recursos.png)

Creamos la cuenta de Cosmos DB con API NoSQL, rendimiento aprovisionado, descuento del nivel Gratis y límite de rendimiento total activado.

![Configuración Free Tier](capturas/02_cosmos_config_free_tier.png)

![Revisar y crear](capturas/03_cosmos_revisar_crear.png)

Esperamos a que termine el despliegue.

![Implementación completada](capturas/04_cosmos_implementacion_completada.png)

## 2. Base de datos y contenedor

Creamos la base de datos `db-eventos` y el contenedor `eventos`, con clave de partición `/usuario_id` y 400 RU/s manuales.

![Nuevo contenedor](capturas/05_cosmos_nuevo_contenedor.png)

Subimos los 30 documentos de [`eventos_web.json`](eventos_web.json) con Upload Item.

![Upload Items](capturas/06_cosmos_upload_30_items.png)

![Items cargados](capturas/07_cosmos_items_cargados.png)

Comprobamos:

```sql
SELECT VALUE COUNT(1) FROM c            -- 30
SELECT c.evento, COUNT(1) AS numero_eventos FROM c GROUP BY c.evento
```

![Recuento 30](capturas/08_cosmos_count_30.png)

![Eventos por tipo](capturas/09_cosmos_eventos_por_tipo.png)

## 3. ADLS Gen2

Creamos `stpractica218fr`: "Análisis de macrodatos" (espacio de nombres jerárquico), Estándar, LRS.

![Revisar y crear ADLS](capturas/10_adls_revisar_crear.png)

Creamos el contenedor `datalake` y las carpetas `raw/eventos/`.

![Estructura raw/eventos](capturas/12_adls_estructura_raw_eventos.png)

## 4. Data Factory

Creamos `adf-practica2-18fr`.

![ADF](capturas/11_adf_datos_basicos.png)

## 5. Permisos

Asignamos el rol "Colaborador de datos de Storage Blob" a la identidad administrada de la ADF sobre `stpractica218fr`.

![IAM](capturas/13_iam_rol_adf.png)

## 6. Linked services

`ls_cosmos_eventos`: clave de cuenta, cuenta seleccionada desde la suscripción, base de datos `db-eventos`. Test connection OK.

![LS Cosmos](capturas/14_ls_cosmos_conexion_ok.png)

`ls_adls_practica2`: identidad administrada. Test connection OK.

![LS ADLS](capturas/15_ls_adls_conexion_ok.png)

## 7. Datasets

Origen `ds_cosmos_eventos`, contenedor `eventos`, sin esquema.

![Dataset Cosmos](capturas/16_ds_cosmos_propiedades.png)

![Preview](capturas/17_ds_cosmos_preview.png)

Destino `ds_adls_raw_eventos_json`: JSON, file system `datalake`, sin esquema. Parámetros `pDirectorio` y `pArchivo`, ruta `@dataset().pDirectorio` / `@dataset().pArchivo`.

![Dataset JSON](capturas/18_ds_json_propiedades.png)

![Parámetros](capturas/19_ds_json_parametros.png)

![Ruta dinámica](capturas/20_ds_json_ruta_dinamica.png)

## 8. Pipeline `pl_cosmos_eventos_to_adls_raw`

Añadimos una Copy data `cp_eventos_to_raw`.

Source: Use query = Container, Detect datetime desactivado (para que las fechas se queden como texto).

![Source](capturas/21_pipeline_source.png)

Sink, con File pattern "Set of objects":

```text
pDirectorio = @concat('raw/eventos/fecha_carga=', formatDateTime(utcNow(),'yyyy-MM-dd'))
pArchivo    = @concat('eventos_', formatDateTime(utcNow(),'yyyyMMdd_HHmmss'), '.json')
```

![Sink](capturas/22_pipeline_sink.png)

Mapping sin tocar.

Validate y Debug. Succeeded.

![Debug](capturas/23_pipeline_debug_succeeded.png)

30 filas leídas, 30 escritas, 1 fichero.

![Detalle Copy](capturas/24_copy_detalle_30_filas.png)

Publish all.

## 9. Comprobación

Se ha creado `datalake/raw/eventos/fecha_carga=2026-11-23/eventos_20261123_113019.json`.

![JSON generado](capturas/25_adls_json_generado.png)

30 líneas, un documento por línea.

![Contenido](capturas/26_adls_json_contenido.png)

## 10. Trigger

Creamos `trg_diario_eventos`: Schedule, cada día a las 02:00. Publicamos.

![Trigger config](capturas/27_trigger_config.png)

![Trigger Started](capturas/28_trigger_started.png)

Lo paramos y volvemos a publicar para no gastar crédito.
