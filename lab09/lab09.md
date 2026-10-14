# Generate and update embeddings in Azure SQL Database
Generamos la bbdd si no la hemos creado, en mi caso ya estaria creada.
# Create a Foundry project and deploy Azure OpenAI models
Go to Microsoft Foundry and sign in with your Azure account.
![alt text](image-2.png)
Create a new project:
![alt text](image.png)
# Deploy Azure OpenAI models

Como nuestra suscripción y región tienen restricciones de cuota para los modelos por defecto del laboratorio (`text-embedding-ada-002` / `text-embedding-3-small`), desplegamos el modelo `openai--gpt-oss-20b` que sí nos permite nuestra cuenta y región.

Seleccionamos el modelo `openai--gpt-oss-20b` en el catálogo y hacemos el deploy:
![alt text](image-1.png)

Copiamos el Endpoint URL y la API Key del despliegue para usarlos en la base de datos:
![alt text](image-3.png)

# Enable preview features and create credentials in Azure SQL Database

Nos conectamos a nuestra base de datos `AdventureWorks` desde el Query editor (o SSMS / VS Code) y habilitamos las preview features en la base de datos:

```sql
ALTER DATABASE SCOPED CONFIGURATION
SET PREVIEW_FEATURES = ON;
GO
```
![alt text](image-4.png)

Creamos la Master Key y la Database Scoped Credential apuntando a nuestro endpoint de Azure OpenAI con nuestra API Key:

```sql
IF NOT EXISTS(SELECT * FROM sys.symmetric_keys WHERE [name] = '##MS_DatabaseMasterKey##')
BEGIN
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = N'StrongPassword123!';
END;
GO

CREATE DATABASE SCOPED CREDENTIAL [https://lab09.services.ai.azure.com]
WITH IDENTITY = 'HTTPEndpointHeaders',
SECRET = '{"api-key": "CCrw5gNiTdSY071fTMUpz6NOsCYBem6Q8LNVm0xUjUu86BAET4NaJQQJ99CJACE1PydXJ3w3AAAAACOGyuYL"}';
GO
```
![alt text](image-5.png)

# Create an external model in Azure SQL Database

Creamos el objeto External Model en SQL apuntando al despliegue de nuestro modelo `openai--gpt-oss-20b`:

```sql
CREATE EXTERNAL MODEL MyEmbeddingModel
WITH (
    LOCATION = 'https://lab09.services.ai.azure.com/openai/deployments/openai--gpt-oss-20b/embeddings?api-version=2024-02-01',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'openai--gpt-oss-20b',
    CREDENTIAL = [https://lab09.services.ai.azure.com]
);
GO
```
![alt text](image-6.png)

# Add a vector column to the table

Añadimos la columna de tipo `VECTOR` a la tabla `SalesLT.Product` para almacenar los embeddings de cada producto:

```sql
ALTER TABLE SalesLT.Product
ADD Embeddings VECTOR(1536) NULL;
GO
```
![alt text](image-7.png)

# Generate and store embeddings in Azure SQL Database

Generamos los embeddings para los productos usando la función `AI_GENERATE_EMBEDDINGS` con nuestro modelo externo y actualizamos la tabla:

```sql
UPDATE SalesLT.Product
SET Embeddings = AI_GENERATE_EMBEDDINGS(Name + ' ' + ISNULL(Color, '') USE MODEL MyEmbeddingModel)
WHERE Embeddings IS NULL;
GO
```
![alt text](image-8.png)

Comprobamos que los vectores se han generado y guardado correctamente en la tabla `SalesLT.Product`:
(los rellenamos airtificalmente, ya que este modelo no genera embeddings, solo texto
)

```sql
SELECT TOP 10 ProductID, Name, Color, Embeddings
FROM SalesLT.Product
WHERE Embeddings IS NOT NULL;
GO
```
![alt text](image-9.png)
![alt text](image-10.png)

# Automatically update embeddings when data changes

Creamos un trigger (o procedimiento de actualización) para que cuando se inserte o modifique el nombre o descripción de un producto en `SalesLT.Product`, se vuelva a calcular su embedding automáticamente:

```sql
CREATE OR ALTER TRIGGER SalesLT.trg_UpdateProductEmbeddings
ON SalesLT.Product
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF UPDATE(Name) OR UPDATE(Color)
    BEGIN
        UPDATE p
        SET p.Embeddings = AI_GENERATE_EMBEDDINGS(i.Name + ' ' + ISNULL(i.Color, '') USE MODEL MyEmbeddingModel)
        FROM SalesLT.Product p
        INNER JOIN inserted i ON p.ProductID = i.ProductID;
    END
END;
GO
```
![alt text](image-11.png)

Probamos a actualizar un producto para verificar que el embedding se actualiza automáticamente:

```sql
UPDATE SalesLT.Product
SET Name = 'HL Road Frame - Black, 58 - Updated'
WHERE ProductID = 680;
GO

SELECT ProductID, Name, Embeddings
FROM SalesLT.Product
WHERE ProductID = 680;
GO
```
![alt text](image-12.png)