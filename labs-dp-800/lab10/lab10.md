# Implement intelligent search with full-text, vector, and hybrid queries

Generamos la bbdd si no la hemos creado, en mi caso ya estaría creada.

## Create a Foundry project and deploy Azure OpenAI models

Go to Microsoft Foundry and sign in with your Azure account.

Create a new project:


Deploy Azure OpenAI models:
![alt text](image.png)

## Configure managed identity access

Enable system-assigned managed identity on the SQL server:


Assign Cognitive Services OpenAI User role to the managed identity:
![alt text](image-1.png)

## Configure external models in Azure SQL Database

Run the T-SQL script to configure the external models:


## Implement full-text search

Create a full-text catalog and index on the desired table/columns:


Test the full-text search with a keyword query:


## Implement vector search

Add a vector column to store the embeddings:


Generate embeddings for the existing data using the deployed model:


Test vector search by generating an embedding for a natural language query and finding similar vectors:


## Implement hybrid search with Reciprocal Rank Fusion (RRF)

Create a stored procedure or use a query that combines full-text search and vector search results using RRF:


Execute the hybrid search query and review the combined results: