# Práctica 20 - Ejercicio 3: carga histórica de Blob Storage a ADLS Gen2

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-practica3` | France Central |
| Storage de origen (Blob, sin HNS) | `stblobpractica318fr`, contenedor `historico` | France Central |
| Storage de destino (ADLS Gen2) | `stadlspractica318fr`, contenedor `datalake` | France Central |
| Data Factory | `adf-practica3-18fr` (V2) | France Central |

## 1. Storage de origen

Creamos el grupo de recursos `rg-practica3`.

![Grupo de recursos](capturas/01_grupo_recursos.png)

Creamos `stblobpractica318fr`: Estándar, LRS, sin espacio de nombres jerárquico.

![Sin HNS](capturas/02_blob_sin_hns.png)

![Revisar y crear Blob](capturas/03_blob_revisar_crear.png)

Creamos el contenedor `historico`, la carpeta `ventas/` y subimos los tres CSV de [`datos/`](datos/).

![Ficheros históricos](capturas/05_blob_historico_ventas.png)

## 2. Storage de destino

Creamos `stadlspractica318fr`: "Análisis de macrodatos" (espacio de nombres jerárquico), Estándar, LRS.

![Revisar y crear ADLS](capturas/04_adls_revisar_crear.png)

Creamos el contenedor `datalake` y las carpetas `raw/ventas/historico/`.

![Estructura raw](capturas/07_adls_estructura_raw_ventas.png)

## 3. Data Factory

Creamos `adf-practica3-18fr`.

![ADF](capturas/06_adf_datos_basicos.png)

## 4. Permisos

Asignamos a la identidad administrada de la ADF:

- "Lector de datos de Storage Blob" en el storage de origen.
- "Colaborador de datos de Storage Blob" en el de destino.

![Lector en origen](capturas/08_iam_lector_blob_origen.png)

![Colaborador en destino](capturas/09_iam_colaborador_adls_destino.png)

## 5. Linked services

`ls_blob_historico_practica3`: identidad administrada sobre `stblobpractica318fr`. Test connection OK.

![LS Blob](capturas/10_ls_blob_conexion_ok.png)

`ls_adls_practica3`: identidad administrada sobre `stadlspractica318fr`. Test connection OK.

![LS ADLS](capturas/11_ls_adls_conexion_ok.png)

## 6. Datasets

Origen `ds_blob_historico_ventas_bin`: Binary, contenedor `historico`, carpeta `ventas`, sin nombre de fichero.

![Dataset origen](capturas/12_ds_blob_binary_propiedades.png)

![Browse](capturas/13_ds_blob_browse_ventas.png)

Destino `ds_adls_raw_ventas_bin`: Binary, file system `datalake`, parámetro `pDirectorio` (por defecto `raw/ventas/historico`) y directorio `@dataset().pDirectorio`.

![Parámetro](capturas/14_ds_adls_parametro.png)

![Ruta dinámica](capturas/15_ds_adls_ruta_dinamica.png)

## 7. Pipeline `pl_blob_historico_to_adls_raw`

Añadimos una Copy data `cp_ventas_historicas_to_raw`.

Source: Wildcard file path `historico / ventas / ventas_*.csv`, Recursively desmarcado.

![Source](capturas/16_pipeline_source_wildcard.png)

Sink, con Copy behavior "Preserve hierarchy":

```text
pDirectorio = @concat('raw/ventas/historico/fecha_carga=', formatDateTime(utcNow(),'yyyy-MM-dd'),
                      '/ejecucion=', formatDateTime(utcNow(),'yyyyMMdd_HHmmss'))
```

![Sink](capturas/17_pipeline_sink_preserve_hierarchy.png)

Validate y Debug. Succeeded.

![Debug](capturas/18_pipeline_debug_succeeded.png)

3 ficheros leídos y 3 escritos, 43.627 bytes.

![Detalle Copy](capturas/19_copy_detalle_3_ficheros.png)

Publish all.

## 8. Ejecución

Al ser una carga única no creamos trigger programado. Lanzamos Trigger now y comprobamos en Monitor. Succeeded.

![Monitor](capturas/23_monitor_triggered_succeeded.png)

## 9. Comprobación

Queda una carpeta por ejecución (Debug y Trigger now):

```text
datalake/raw/ventas/historico/fecha_carga=2026-11-23/
├── ejecucion=20261123_123552/   (Debug)
└── ejecucion=20261123_123738/   (Trigger now)
    ├── ventas_2020.csv
    ├── ventas_2021.csv
    └── ventas_2022.csv
```

![Carpetas por ejecución](capturas/20_adls_carpetas_ejecucion.png)

![Ficheros copiados](capturas/21_adls_ficheros_trigger.png)

Abrimos `ventas_2020.csv`: igual que el original.

![Contenido CSV](capturas/22_adls_csv_contenido.png)
