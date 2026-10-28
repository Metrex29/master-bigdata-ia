# Integrate SQL solutions with Azure services
Este tutorial de Microsoft Learn, "Integrar soluciones SQL con servicios de Azure", te enseña a utilizar Data API Builder (DAB). El objetivo principal es tomar una base de datos SQL tradicional y exponerla automáticamente a través de puntos de conexión REST y GraphQL modernos, sin tener que programar el backend desde cero.

## Set up the sample database
Usaremos SQL Server, todo en LOCAL

![alt text](img/image.png)

nos metemos al server

![alt text](img/image-1.png)

creamos las tablas

![alt text](img/image-2.png)

insertamos los datos

![alt text](img/image-3.png)

instalamos las dependencias donde queremos alojar el proyecto

![alt text](img/image-4.png)

## Create the initial configuration
creamos la carpeta para el proyecto

![alt text](img/image-5.png)

inicializamos
![alt text](img/image-6.png)

y con el siguiente comando veremos algo así
![alt text](img/image-7.png)

## Add entities for tables
introducimos las siguientes entidades como API
![alt text](img/image-8.png)
![alt text](img/image-9.png)
añadimos autenticación CRUD
![alt text](img/image-10.png)
y con esto se nos habrá actualizado el archivo dab-config.json
## Configure field mappings and relationships
actualizamos la entidad productos con lo siguiente
```json
 "Product": {
   "source": { "object": "dbo.Products", "type": "table" },
   "mappings": {
     "ProductID": "id",
     "ProductName": "name",
     "UnitPrice": "price",
     "UnitsInStock": "stockQuantity",
     "Discontinued": "isDiscontinued"
   },
   "relationships": {
     "category": {
       "cardinality": "one",
       "target.entity": "Category",
       "source.fields": ["CategoryID"],
       "target.fields": ["CategoryID"]
     }
   },
   "permissions": [
     { "role": "anonymous", "actions": ["read"] },
     { "role": "authenticated", "actions": ["*"] }
   ]
 }
```
lo mismo en categoría
```json
 "Category": {
   "source": { "object": "dbo.Categories", "type": "table" },
   "relationships": {
     "products": {
       "cardinality": "many",
       "target.entity": "Product",
       "source.fields": ["CategoryID"],
       "target.fields": ["CategoryID"]
     }
   },
   "permissions": [
     { "role": "anonymous", "actions": ["read"] }
   ]
 }
```
## Add the view as a read-only entity
añadimos una vista con CLI
![alt text](img/image-11.png)
![alt text](img/image-12.png)
## Test locally
nos metemos desde ps
![alt text](img/image-13.png)
y empezamos el dab
y vemos que se nos ha conectado
![alt text](img/image-14.png)
nos metemos a esta URL y nos saldrá lo siguiente
http://localhost:5000/api/Product
![alt text](img/image-15.png)
nos metemos a esta url
![alt text](img/image-16.png)
y corremos el siguiente query
![alt text](img/image-17.png)
y habremos terminado
