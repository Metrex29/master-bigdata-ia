## Bloque 1: Ejercicios conceptuales

## Ejercicio 1 — Clasificación de fuentes de datos

### 1. Exportación diaria del ERP de compras en CSV
* **Clasificación:**
Estrcuturado
* **Justificación:** 
es estructurado ya que se organizan mediante columnas, y por un delimitador uniforme, cada campo tiene un significado determiado
---

### 2. Lecturas de temperatura de las cámaras frigoríficas enviadas cada 30 segundos en JSON
* **Clasificación:**
semiestructurado
* **Justificación:** 
debido a ser un json y ser tan flexible, no es en si estructurado, es semi
---

### 3. Grabaciones MP3 del servicio de atención al cliente
* **Clasificación:** 
no estructurado
* **Justificación:** 
es un audio, lo cual se gestiona de manera bruta, y no se almacena valor en si
---

### 4. Tabla Empleados de la base de datos de RR. HH.
* **Clasificación:** 
estrucutrado
* **Justificación:** 
es una tabla q almacena los datos de cada empleado de manera rigurosa
---

### 5. Logs de acceso de la tienda online
* **Clasificación:**
semiestrucutrada, 
* **Justificación:** 
ya se se almacena en formato string unicamente, no contiene tablas ni nada, por lo q se considera semiestructurado
---

### 6. Fotografías de los lineales tomadas por los reponedores
* **Clasificación:** 
no estrucutrada
* **Justificación:** 
es una imagen, y no se menciona q loes escanee un modelo de vision por ordenador.
---


## Ejercicio 2 — Elige el formato

### 1. Un proveedor pequeño nos envía cada semana su tarifa de precios y solo sabe trabajar con Excel.
* **Formato elegido:** 
CSV
* **Justificación:** 
Es universal, lo abre cualquier erramienta, desde spark, hasta excel.
---

### 2. Almacenar 5 años de líneas de ticket para que los analistas estudien la estacionalidad de ventas por familia de producto.
* **Formato elegido:** 
parquet
* **Justificación:** 
formato columnar, para las cargas analiticas, permite alta compresion, y ayuda ya q sirve para leer unicametne las columnas necesarias para el analisis.


---

### 3. Tabla de socios de fidelización que se actualiza a diario y sobre la que el delegado de protección de datos exige poder ver cómo estaba hace un mes.
* **Formato elegido:** 
delta lake
* **Justificación:** 
permite time travel, para ver visionados del pasado, y esta en formato tabla por defecto.
---

### 4. Flujo continuo de lecturas de temperatura de las cámaras frigoríficas.
* **Formato elegido:** 
AVRO
* **Justificación:** 
captura los movimientos en streaming, e ingesta rapida de datos.
---

### 5. Recepción de pedidos de compra con un gran proveedor que usa EDI.
* **Formato elegido:** 
XML
* **Justificación:**
ya que soporta sistemas heredados, ya q es una estructura clara y concisa.


-------------------------------------------

## Ejercicio 3 — OLTP u OLAP

### 1. Aplicar un cupón de descuento en la caja.
* **Tipo:** 
oltp
* **Justificación:** 
es un descuentoq  opera el negocio, una escritura pequeña, y es una opreacion diaria.
---

### 2. Calcular la evolución de las ventas de productos ecológicos en los últimos 3 años.
* **Tipo:** 
olap
* **Justificación:** 
se solicitan datos historicos, y sirve para analizar y comprender la evolucion
---

### 3. Consultar si queda aceite de oliva en la tienda de Valencia ahora mismo.
* **Tipo:** 
oltp
* **Justificación:** 
consulta puntual, en tiempo real sobre el estado del inventario.
---

### 4. Detectar qué tiendas tienen más roturas de stock los lunes.
* **Tipo:** 
OLAP
* **Justificación:** 
analizando un patron historico sobre los lunes.
---

### 5. Actualizar la dirección de entrega de un pedido online en curso.
* **Tipo:** 
oltp
* **Justificación:**
movimiento diario del cual es momentaneo, y no es necesario analizar nada.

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



databricks, la priemra capa es la de las fuentes, la segunda es la de ingesta uy coneccion q tech usa data birkcs, para hacer eso en cada capa, luego datalake, q tech usa para hcaer eso, y lo mismo con procesamiento analitica y consumo, con todo con