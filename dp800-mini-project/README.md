# Sistema de Soporte Técnico Inteligente

Aplicación web de búsqueda semántica para una base de conocimiento de soporte técnico. El usuario escribe una incidencia en lenguaje natural y el sistema devuelve los artículos más relevantes utilizando embeddings, Ollama y el tipo vectorial de SQL Server 2025.

## Funcionalidades

- Búsqueda semántica en lenguaje natural.
- Generación de embeddings con `nomic-embed-text`.
- Almacenamiento de vectores de 768 dimensiones en SQL Server.
- Cálculo de similitud mediante `VECTOR_DISTANCE('cosine', ...)`.
- Interfaz web desarrollada con Streamlit.
- Conexión a SQL Server mediante `pyodbc`.
- Autenticación integrada de Windows o usuario y contraseña de SQL Server.
- Visualización de porcentaje de similitud y contenido de cada solución.

## Arquitectura

```text
Usuario
   |
   v
Streamlit (src/app.py)
   |
   +--> Ollama (embeddings por HTTP)
   |
   +--> SQL Server 2025
          |
          +--> ArticulosSoporte
          +--> EmbeddingContenido VECTOR(768)
          +--> VECTOR_DISTANCE
```

La aplicación genera el embedding de la consulta desde Python mediante Ollama. Después envía el vector a SQL Server, que calcula la distancia coseno contra los embeddings almacenados.

> SQL Server exige HTTPS para acceder directamente a endpoints externos. Como Ollama se ejecuta localmente mediante HTTP, la interfaz genera los embeddings desde Python y evita esa restricción.

## Requisitos

- Windows 10/11.
- Python 3.10 o superior.
- SQL Server 2025.
- SQL Server Management Studio (SSMS).
- ODBC Driver 18 for SQL Server.
- Ollama.
- Modelo `nomic-embed-text`.

## Instalación

### 1. Clonar o abrir el proyecto

```powershell
cd "C:\Users\carlo\OneDrive\Escritorio\master-bigdata-ia\dp800-mini-project"
```

### 2. Crear un entorno virtual (recomendado)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación del entorno:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
python -m pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

```powershell
Copy-Item .env.example .env
```

Con autenticación integrada de Windows, deja `.env` así:

```env
DB_SERVER=localhost
DB_NAME=BD_SoporteTecnico
DB_USER=
DB_PASSWORD=
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=nomic-embed-text
```

Para autenticación de SQL Server:

```env
DB_SERVER=localhost
DB_NAME=BD_SoporteTecnico
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=nomic-embed-text
```

No compartas ni subas el archivo `.env`, porque puede contener credenciales.

## Configuración de Ollama

Comprueba que Ollama está instalado y que el modelo existe:

```powershell
ollama list
```

Si el modelo no aparece, instálalo:

```powershell
ollama pull nomic-embed-text
```

Comprueba que Ollama responde:

```powershell
Invoke-WebRequest `
    -UseBasicParsing `
    -Uri "http://127.0.0.1:11434/api/tags"
```

No ejecutes `ollama serve` si Ollama ya está iniciado. Si el puerto `11434` está ocupado, significa normalmente que el servicio ya está funcionando.

## Configuración de SQL Server

Ejecuta los scripts desde SQL Server Management Studio en este orden:

```text
database/01_create_database.sql
database/02_create_tables.sql
database/03_insert_data.sql
database/04_views.sql
database/05_procedures.sql
database/06_security.sql
database/07_indexes.sql
```

La aplicación utiliza directamente la tabla `ArticulosSoporte` y la columna `EmbeddingContenido`. El procedimiento `sp_BuscarSoporteSemantico` se conserva para la demostración T-SQL, pero la interfaz genera el embedding desde Python para evitar la limitación HTTPS de SQL Server.

## Generar embeddings de los artículos

Con SQL Server y Ollama activos, ejecuta:

```powershell
python poblar_vectores.py
```

El script:

1. Obtiene los artículos activos de SQL Server.
2. Envía su contenido a Ollama.
3. Recibe un vector de 768 dimensiones.
4. Guarda el vector en `EmbeddingContenido`.

Puedes comprobar el resultado desde SSMS:

```sql
USE BD_SoporteTecnico;
GO

SELECT
    ArticuloID,
    Titulo,
    CASE
        WHEN EmbeddingContenido IS NULL THEN 'SIN EMBEDDING'
        ELSE 'OK'
    END AS EstadoEmbedding
FROM ArticulosSoporte;
```

## Ejecutar la aplicación

```powershell
python -m streamlit run src\app.py
```

Abre en el navegador:

```text
http://localhost:8501
```

Ejemplo de consulta:

```text
No puedo consultar bien las tablas
```

Para detener Streamlit, pulsa `Ctrl + C` en la terminal.

## Estructura del proyecto

```text
dp800-mini-project/
├── ai/
│   ├── 01_create_external_model.sql
│   ├── 02_generate_embeddings.sql
│   └── 03_vector_search.sql
├── database/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_insert_data.sql
│   ├── 04_views.sql
│   ├── 05_procedures.sql
│   ├── 06_security.sql
│   └── 07_indexes.sql
├── docs/
│   ├── imagen/
│   └── proceso-v2.md
├── src/
│   └── app.py
├── .env.example
├── poblar_vectores.py
├── requirements.txt
└── README.md
```

## Solución de problemas

### `Could not find stored procedure`

La interfaz actual no depende del procedimiento almacenado para realizar la búsqueda. Comprueba que la tabla y la columna vectorial existan y que hayas ejecutado `python poblar_vectores.py`.

### `Explicit conversion from data type text to vector is not allowed`

La conversión del parámetro debe hacerse pasando primero por `NVARCHAR(MAX)`:

```sql
CAST(CAST(? AS NVARCHAR(MAX)) AS VECTOR(768))
```

Esta conversión ya está implementada en `src/app.py`.

### `Accessing the external endpoint is only allowed via HTTPS`

Este error aparece al intentar utilizar `AI_GENERATE_EMBEDDINGS` desde SQL Server contra un endpoint HTTP de Ollama. La solución utilizada por este proyecto es generar los embeddings desde Python mediante la API HTTP de Ollama.

### `ODBC Driver 18 for SQL Server no está instalado`

Instala el controlador ODBC 18 y vuelve a ejecutar:

```powershell
python -m pip install -r requirements.txt
```

### No se puede conectar a SQL Server

Comprueba:

- Que el servicio de SQL Server esté iniciado.
- Que `DB_SERVER` y `DB_NAME` sean correctos.
- Que el usuario tenga permisos sobre `BD_SoporteTecnico`.
- Que `TrustServerCertificate=yes` esté incluido en la conexión local.

## Documentación y evidencias

La documentación detallada del proceso, las decisiones técnicas y las capturas se encuentra en:

- [docs/proceso-v2.md](docs/proceso-v2.md)
- [docs/imagen/](docs/imagen/)

## Tecnologías utilizadas

- Python
- Streamlit
- Ollama
- `nomic-embed-text`
- SQL Server 2025
- T-SQL
- `pyodbc`
- `python-dotenv`
