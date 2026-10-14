# Ejemplo de un Data Vault en SQL Server 2025
1. Preparar SQL Server
![alt text](image.png)
2. Stage: recibir los datos originales
![alt text](image-1.png)
3. Raw Vault: crear los Hubs
![alt text](image-2.png)
### Insertamos una fila por clave de negocio. `ROW_NUMBER()` selecciona un registro estable por clave si aparece varias veces en Stage.
![alt text](image-3.png)
4. Raw Vault: crear los Satellites descriptivos
![alt text](image-4.png)
Cargamos las descripciones sin duplicar las observaciones repetidas de Stage:
![alt text](image-5.png)
5. Raw Vault: crear el Link y el Satellite de ventas
![alt text](image-6.png)
6. Simular un cambio y conservar el histórico
![alt text](image-7.png)
7. Business Vault: obtener el nombre vigente
![alt text](image-8.png)
8. Data Mart: una vista sencilla para analizar ventas
![alt text](image-9.png)
9. Comprobación final
![alt text](image-10.png)

10. Responde a las siguientes preguntas
    1. ¿Qué información almacena un **Hub** y qué información almacena un **Satellite**?
        Hub vs Satellite: El Hub guarda solo la clave de negocio única (ClienteID, ProductoID), su clave primaria técnica y datos de carga. El Satellite guarda los datos descriptivos que cambian con el tiempo (nombres, cantidades, fechas) y mantiene el historial de versiones
    2. ¿Por qué `Link_Venta` necesita referencias a los Hubs de cliente y producto?
        Referencias en Link_Venta: Porque los Hubs no se relacionan entre sí. El Link sirve de puente para unir el cliente con el producto que ha comprado mediante sus claves foráneas (HubClienteKey y HubProductoKey).
    3. ¿Qué ocurre con el valor antiguo del nombre de Ana después de insertar la nueva versión?
        Nombre antiguo de Ana: No se borra ni se actualiza; se queda guardado en Sat_Cliente con su fecha antigua y se inserta una fila nueva con el nombre nuevo y la nueva FechaCarga para no perder el histórico.
    4. ¿Por qué el Business Vault puede usar una vista sin copiar físicamente los datos?
        Vista en el Business Vault: Porque una vista solo guarda la consulta SQL y lee los datos al vuelo de las    tablas originales cuando haces un SELECT, ahorrando espacio y evitando duplicar datos.
    5. ¿Qué diferencia existe entre una vista de Data Mart y un Data Mart dimensional con tablas de hechos y dimensiones?
        Vista Data Mart vs Data Mart dimensional: La vista calcula los JOIN al momento sin guardar nada físicamente. Un Data Mart dimensional guarda los datos ya procesados en tablas físicas de hechos (Fact) y dimensiones (Dim), ocupando más espacio pero siendo mucho más rápido para consultas analíticas y BI.
    6. ¿Por qué `FechaCarga` es importante para la trazabilidad?
        Importancia de FechaCarga: Permite saber cuándo entró cada dato al sistema (distinto de FechaVenta), sirve para ordenar las versiones en los Satellites y permite auditar de qué carga vino cada registro.

## 11. Ejercicio
    