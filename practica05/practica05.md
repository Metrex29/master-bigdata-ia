## Bloque 1: Ejercicios conceptuales

## Ejercicio 1 — Clasificación de fuentes de datos

### 1. Exportación diaria del ERP de compras en CSV
* **Clasificación:** Estructurado
* **Justificación:** Está organizado en columnas y cada campo tiene un significado concreto.
---

### 2. Lecturas de temperatura de las cámaras frigoríficas enviadas cada 30 segundos en JSON
* **Clasificación:** Semiestructurado
* **Justificación:** JSON tiene una estructura definida, pero flexible.
---

### 3. Grabaciones MP3 del servicio de atención al cliente
* **Clasificación:** No estructurado
* **Justificación:** El audio no está organizado en campos o tablas.
---

### 4. Tabla Empleados de la base de datos de RR. HH.
* **Clasificación:** Estructurado
* **Justificación:** Es una tabla con columnas y registros definidos.
---

### 5. Logs de acceso de la tienda online
* **Clasificación:** Semiestructurado
* **Justificación:** Aunque se almacena como texto, los logs suelen seguir un formato repetido.
---

### 6. Fotografías de los lineales tomadas por los reponedores
* **Clasificación:** No estructurado
* **Justificación:** Una imagen no tiene campos estructurados por sí misma.
---


## Ejercicio 2 — Elige el formato

### 1. Un proveedor pequeño nos envía cada semana su tarifa de precios y solo sabe trabajar con Excel.
* **Formato elegido:** CSV
* **Justificación:** Lo puede abrir el proveedor y también se integra fácilmente con otras herramientas.
---

### 2. Almacenar 5 años de líneas de ticket para que los analistas estudien la estacionalidad de ventas por familia de producto.
* **Formato elegido:** Parquet
* **Justificación:** Es columnar, comprime bien y permite leer solo las columnas necesarias.


---

### 3. Tabla de socios de fidelización que se actualiza a diario y sobre la que el delegado de protección de datos exige poder ver cómo estaba hace un mes.
* **Formato elegido:** Delta Lake
* **Justificación:** Permite consultar versiones anteriores mediante *time travel*.
---

### 4. Flujo continuo de lecturas de temperatura de las cámaras frigoríficas.
* **Formato elegido:** Avro
* **Justificación:** Es adecuado para mensajes de streaming y admite esquemas evolutivos.
---

### 5. Recepción de pedidos de compra con un gran proveedor que usa EDI.
* **Formato elegido:** XML
* **Justificación:** Es un formato habitual en integraciones EDI y sistemas heredados.


-------------------------------------------

## Ejercicio 3 — OLTP u OLAP

### 1. Aplicar un cupón de descuento en la caja.
* **Tipo:** OLTP
* **Justificación:** Es una operación pequeña y diaria del negocio.
---

### 2. Calcular la evolución de las ventas de productos ecológicos en los últimos 3 años.
* **Tipo:** OLAP
* **Justificación:** Analiza datos históricos para estudiar una evolución.
---

### 3. Consultar si queda aceite de oliva en la tienda de Valencia ahora mismo.
* **Tipo:** OLTP
* **Justificación:** Es una consulta puntual sobre el inventario actual.
---

### 4. Detectar qué tiendas tienen más roturas de stock los lunes.
* **Tipo:** OLAP
* **Justificación:** Busca un patrón histórico por tienda y día de la semana.
---

### 5. Actualizar la dirección de entrega de un pedido online en curso.
* **Tipo:** OLTP
* **Justificación:** Es una actualización puntual de un pedido en curso.

--------------------
## Ejercicio 4 — ¿Qué rol es responsable?

1. El informe de ventas lleva dos días sin actualizarse porque ha fallado la carga nocturna.
* **Rol responsable:** Ingeniero de datos (Data Engineer)

---

2. Hay que restaurar la base de datos de la tienda online tras un borrado accidental.
* **Rol responsable:** Administrador de bases de datos (DBA)

---

3. Dirección quiere un nuevo gráfico de margen por familia de producto en el cuadro de mando.
* **Rol responsable:** Analista de datos (Data Analyst)

---

4. Atención al cliente quiere un asistente que responda "¿cuándo llega mi pedido?".
* **Rol responsable:** Ingeniero de IA (AI Engineer)

---

5. Hay que enmascarar los teléfonos de los socios antes de que lleguen a la capa analítica.
* **Rol responsable:** Ingeniero de datos (Data Engineer)

---

6. Marketing quiere saber qué socios tienen mayor probabilidad de dejar de comprar en los próximos 3 meses.
* **Rol responsable:** Científico de datos (Data Scientist)

---

7. Se debe decidir si la plataforma se construye en Fabric, en Databricks o combinando ambos.
* **Rol responsable:** Arquitecto de datos (Data Architect)

---

8. Dos departamentos presentan en el comité cifras distintas de "venta neta" para el mismo mes.
* **Rol responsable:** Analytics Engineer



# Análisis comparativo: arquitecturas de datos por capas

![Esquema comparativo de arquitecturas de datos](image.png)

| Opción | Almacenamiento y proceso | Consumo |
| --- | --- | --- |
| Databricks sobre AWS | S3, Delta Lake y Spark, con capas Bronze, Silver y Gold. | Databricks SQL o Tableau. |
| Microsoft Fabric | OneLake, Data Factory, Spark y Lakehouse/Warehouse. | Power BI. |
| AWS | S3, Glue o EMR y Redshift. | QuickSight. |
| GCP | Cloud Storage, Dataflow o Dataproc y BigQuery. | Looker. |
| Open Source | MinIO o HDFS, Kafka, Spark/Flink y Trino. | Superset o Metabase. |
| Snowflake, dbt y DuckDB | Snowflake y dbt para transformar; DuckDB para análisis locales. | Power BI, Looker o Streamlit. |

Todas pueden organizarse por capas Bronze, Silver y Gold. Para Grupo Alimenta escogería Fabric porque el equipo ya trabaja con Power BI y necesita conectar TPV, ERP y sensores sin mantener muchos servicios separados. La opción open source daría más control, pero exigiría dedicar más tiempo a desplegar y mantener la plataforma.

-------------------------------
# Caso práctico — Plataforma de datos de Grupo Alimenta

## 1. Clasificación de fuentes
* **TPV y ERP:** Estructurados y OLTP.
* **App de fidelización:** Semiestructurada y OLTP.
* **Sensores frigoríficos:** Semiestructurados y de streaming.
* **Tarifas:** Estructuradas y en fichero.
* **Facturas:** No estructuradas y en fichero.
* **Meteorología y festivos:** Semiestructurados, recibidos por fichero o API.

## 2. Arquitectura
Elegiría **Microsoft Fabric** con OneLake y tres capas. Los CSV de ventas y empleados entrarían diariamente en Bronze; los sensores llegarían por streaming. En Silver normalizaría fechas, regiones y códigos de producto, y dejaría en Gold las tablas que consumiría Power BI. Así se conserva el dato original y se puede repetir una transformación si aparece un error.

## 3. Formatos
En Bronze conservaría los formatos originales (`CSV`, `JSON` y `PDF`). En Silver y Gold usaría **Delta**, basado en Parquet, para controlar cambios y consultar versiones anteriores.

## 4. Modelo Gold
Usaría un esquema en estrella con `fact_ventas`, una fila por línea de ticket. Guardaría unidades, importe neto, descuento y margen. Las dimensiones serían fecha, tienda, producto y socio; esta separación permitiría comparar, por ejemplo, ventas por tienda y mes sin volver a leer los ficheros originales.

## 5. Roles
* **Arquitecto de datos:** Define la arquitectura y las normas.
* **DBA:** Gestiona rendimiento, copias y disponibilidad de Azure SQL y Cosmos DB.
* **Ingeniero de datos:** Construye la ingesta y prepara Silver.
* **Analytics Engineer:** Crea el modelo Gold, las métricas y las pruebas de calidad.
* **Científico de datos:** Entrena el modelo de demanda.
* **Ingeniero de IA:** Integra el asistente de atención al cliente.
* **Analista de datos:** Crea el cuadro de mando en Power BI.

## 6. Métricas y calidad
Una rotura de stock ocurre cuando el inventario final diario de un producto activo es cero. En Gold comprobaría que no se repitan las líneas mediante `id_ticket` + `id_linea` y que las claves de tienda y producto existan en sus dimensiones.

## 7. Ciencia de datos
El modelo usaría ventas históricas, festivos, meteorología y promociones. Sus predicciones se guardarían en una tabla Gold como `gold_prevision_demanda`.

## 8. Gobierno y Purview
Como la app contiene datos personales, limitaría Bronze al equipo de ingesta y enmascararía correo y teléfono antes de Silver. En Gold solo conservaría los identificadores necesarios para los análisis. Usaría Purview para localizar esos campos y comprobar su recorrido hasta Power BI.

## 9. Asistente online
El asistente consultaría el pedido, el estado de preparación y la fecha estimada de entrega. No le daría acceso directo a todos los datos del cliente: recibiría solo los campos necesarios y una respuesta preparada para cada estado del pedido. Antes de publicarlo comprobaría que los pedidos recientes tengan estado y fecha de entrega, porque una respuesta antigua sería peor que no responder.