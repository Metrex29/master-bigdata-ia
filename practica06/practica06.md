# Ejercicio 1: Exploración de servicios de base de datos relacionales de Azure

## 1. Inicio de sesión en Azure

Primero iniciamos sesión en Azure.

![Inicio de sesión en Azure](img/01.png)


## 2. Selección de Azure SQL

En el Marketplace, seleccionamos **Azure SQL**.

![Selección de Azure SQL en el Marketplace](img/02.png)

## 3. Creación de la base de datos

Seleccionamos **Create** y, posteriormente, elegimos la opción para crear una base de datos.

![Creación de una base de datos](img/03.png)

## 4. Configuración del servidor SQL

Durante el proceso, Azure solicita crear un servidor SQL. La siguiente imagen muestra un ejemplo de configuración.

![Configuración del servidor SQL](img/04.png)

![Ejemplo de configuración del servidor SQL](img/05.png)

![Configuración adicional del servidor SQL](img/06.png)

## 5. Comprobación de la creación

Por último, comprobamos que todos los recursos se han creado correctamente.

![Recursos creados correctamente](img/07.png)

## 6. Configuración final

### Conexión de la base de datos

![Conexión de la base de datos](img/08.png)

### Seguridad de la base de datos

![Seguridad de la base de datos](img/09.png)

### Configuración adicional

![Configuración adicional](img/10.png)

### Revisión y creación

Revisamos la configuración y seleccionamos **Create**.

![Revisión de la configuración](img/11.png)

Finalmente, esperamos unos minutos mientras se despliega el recurso.

## 7. Acceso a Query Tool

Accedemos al recurso, abrimos **Query Tool** y nos autenticamos.

![Acceso a Query Tool](img/12.png)

## 8. Creación de tablas

Creamos las tablas `manufacturer` y `vehicle`.

![Creación de las tablas](img/13.png)

Introducimos todos los datos solicitados.

![Inserción de datos](img/14.png)

## 9. Consultas SQL

Realizamos una consulta de ejemplo sobre los vehículos.

![Consulta de ejemplo sobre vehículos](img/15.png)

También realizamos más consultas.

![Otras consultas](img/16.png)

Aplicamos un filtro en una consulta.

![Consulta con filtro](img/17.png)

Hacemos una consulta con `JOIN` para unir dos tablas.

![Consulta con JOIN](img/18.png)

## 10. Eliminación del recurso

Una vez terminado este apartado, eliminamos el recurso para evitar costes adicionales.

![Eliminación del recurso](img/19.png)

Seleccionamos la opción para borrar todos los recursos.

![Confirmación del borrado](img/20.png)

Con esto, damos por finalizada la práctica.

![Finalización de la eliminación](img/21.png)

# Ejercicio 2: Exploración de Azure Storage

## 1. Creación de la cuenta de almacenamiento

Creamos un recurso nuevo de tipo **Storage account** y completamos los datos solicitados.

![Configuración de la cuenta de almacenamiento](img2/02.png)

En la sección de seguridad, desactivamos las opciones indicadas.

![Configuración de seguridad](img2/03.png)

Revisamos la configuración y seleccionamos **Create**.

![Revisión y creación de la cuenta](img2/04.png)

Una vez creado el recurso, accedemos a él.

![Acceso al recurso](img2/05.png)

Descargamos el archivo JSON.

![Descarga del archivo JSON](img2/06.png)

## 2. Contenedores y archivos

Accedemos a la sección de contenedores.

![Acceso a los contenedores](img2/07.png)

Añadimos un contenedor llamado `data` y seleccionamos **Create**.

![Creación del contenedor data](img2/08.png)

En **Storage browser**, comprobamos que el contenedor `data` está vacío.

![Contenedor data vacío](img2/09.png)

Agregamos una carpeta llamada `products`.

![Creación de la carpeta products](img2/10.png)

En `data`, cargamos el archivo JSON y la carpeta correspondiente.

![Carga del archivo JSON](img2/12.png)

Comprobamos que el archivo se ha creado correctamente.

![Comprobación del archivo JSON](img2/14.png)

También verificamos el contenido desde la sección de contenedores.

![Comprobación desde contenedores](img2/15.png)

## 3. Azure Data Lake Storage Gen2

Azure Data Lake Storage Gen2 permite organizar los blobs mediante carpetas jerárquicas y gestionar sus permisos.

Descargamos el segundo archivo JSON como hicimos anteriormente. Después, accedemos a la configuración, seleccionamos la actualización a **Data Lake Storage Gen2** y aceptamos todos los apartados.

![Configuración de Data Lake Storage Gen2](img2/16.png)

![Confirmación de la actualización](img2/17.png)

Accedemos al explorador de archivos y cargamos el segundo archivo JSON.

![Carga del segundo archivo JSON](img2/18.png)

En el contenedor, comprobamos que están disponibles los dos archivos.

![Comprobación de los dos archivos](img2/19.png)

## 4. Classic file shares

En el portal de Azure, dentro de la sección **Data storage**, seleccionamos **Classic file shares**. A continuación, elegimos **Classic file share**, introducimos el nombre `files` y dejamos el nivel de acceso como **Transaction optimized**.

![Creación de Classic file share](img2/20.png)

Desactivamos la copia de seguridad.

![Configuración de la copia de seguridad](img2/21.png)

Revisamos la configuración y seleccionamos **Create**.

![Revisión y creación del recurso](img2/22.png)

Accedemos a la vista general de los archivos.

![Vista general de files](img2/23.png)

En **Connect**, comprobamos que podemos configurar el recurso en Windows, Linux y macOS.

![Opciones de conexión](img2/24.png)

## 5. Eliminación del recurso

Finalmente, eliminamos el recurso para evitar que siga generando costes.

![Eliminación del recurso](img2/25.png)

# Ejercicio 3: Exploración de Azure Cosmos DB

## 1. Creación de la cuenta de Cosmos DB

Creamos un recurso nuevo y seleccionamos **Azure Cosmos DB**.

![Creación de Azure Cosmos DB](img3/01.png)

Seleccionamos la opción **NoSQL** y completamos las especificaciones solicitadas.

![Configuración de Cosmos DB para NoSQL](img3/02.png)

Revisamos la configuración y seleccionamos **Create**.

![Revisión y creación de Cosmos DB](img3/03.png)

## 2. Explorador de datos

Una vez creado el recurso, accedemos a él, abrimos el explorador de datos y seleccionamos **Quick start**.

![Acceso al explorador de datos](img3/04.png)

Se crea automáticamente una base de datos de ejemplo. Seleccionamos **Accept**.

![Base de datos de ejemplo](img3/05.png)

Seleccionamos **New item**, introducimos el contenido indicado y pulsamos **Save**.

![Creación de un nuevo elemento](img3/06.png)

Seleccionamos **New SQL Query** y ejecutamos la consulta.

![Ejecución de una consulta SQL](img3/07.png)

Modificamos la consulta con el contenido solicitado.

![Modificación de la consulta](img3/08.png)

Después, cerramos el explorador sin guardar cambios adicionales.

## 3. Eliminación del recurso

Finalmente, seleccionamos el recurso y eliminamos todos sus componentes para evitar costes adicionales.
