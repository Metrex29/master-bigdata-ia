# Documento de Registro de Proceso de Desarrollo
**Proyecto:** Base de Conocimiento y Sistema de Soporte Técnico Inteligente  
**Certificación:** Microsoft DP-800: SQL AI Developer Associate  
**Entorno:** SQL Server 2025 (Local) | Windows 11 | SSMS 22  
**Nivel Seleccionado:** Nivel 2 (SQL Server 2025 + T-SQL + Seguridad/Optimización + Embeddings + Búsqueda Semántica)  

---

## 1. Plantillas de Registro por Fase con Espacio para Evidencias

### Fase 1: Base de Datos y Objetos T-SQL
* **Qué se hizo y por qué:** Creación de la base de datos `BD_SoporteTecnico` y del esquema relacional normalizado (tablas `ArticulosSoporte`, `Categorias`, `Usuarios`, `HistorialConsultas`, `Valoraciones`) con PK, FK, constraints de validación, vistas para reporting, Stored Procedures de ingesta/consulta, triggers de auditoría y consultas T-SQL avanzadas (CTE, Window Functions y JSON). Se realizó para disponer del núcleo transaccional del helpdesk.
* **Script o comando utilizado:**
  * `database/01_create_database.sql`
  * `database/02_create_tables.sql`
  * `database/03_insert_data.sql`
  * `database/04_views.sql`
  * `database/05_procedures.sql`

![Diagrama entidad-relación](imagen/image.png)
---

### Fase 2: Seguridad
* **Qué se hizo y por qué:** Configuración del modelo de seguridad aplicando el principio de mínimo privilegio. Se crearon logins, usuarios y roles (`Rol_Soporte_N1`, `Rol_Soporte_Admin`), asignando permisos explícitos con `GRANT` y `DENY`. Se implementó *Dynamic Data Masking* en la columna `Email` de la tabla `Usuarios` para proteger datos sensibles de contacto.
* **Script o comando utilizado:**
  * `database/06_security.sql`
  ![Evidencia de configuración de seguridad](imagen/image-1.png)


---

### Fase 3: Optimización de Consultas
* **Qué se hizo y por qué:** Análisis de rendimiento de una consulta de búsqueda de incidencias por categoría y estado. Se analizó el Plan de Ejecución (*Execution Plan*) inicial, identificando un *Table Scan* de alto coste, y se creó un índice no agrupado compuesto e incluido para transformar la operación en un *Index Seek*.
* **Script o comando utilizado:**
  * `database/07_indexes.sql`
![Evidencia de optimización de consultas](imagen/image-2.png)
---

### Fase 4: Modelo de Embeddings y Tipo VECTOR
* **Qué se hizo y por qué:** Configuración de Ollama en local con el modelo `nomic-embed-text` (dimensión 768). Se creó la columna `EmbeddingContenido VECTOR(768)` en `ArticulosSoporte` y se poblaron los vectores desde Python mediante la API HTTP de Ollama. Inicialmente se intentó utilizar `CREATE EXTERNAL MODEL` y `AI_GENERATE_EMBEDDINGS`, pero SQL Server exige HTTPS para acceder a endpoints externos y Ollama estaba configurado mediante HTTP local.
* **Script o comando utilizado:**
  * `ai/01_create_external_model.sql`
  ![Evidencia del modelo de embeddings](imagen/image-3.png)
  * `ai/02_generate_embeddings.sql`

---

### Fase 5: Búsqueda Semántica
* **Qué se hizo y por qué:** Implementación de la búsqueda semántica mediante embeddings y `VECTOR_DISTANCE('cosine', ...)`. La aplicación genera el embedding de la pregunta con Ollama y envía el vector a SQL Server, que calcula la distancia coseno y ordena los artículos por relevancia conceptual. El procedimiento almacenado se conserva como parte de la demostración T-SQL, pero la interfaz utiliza directamente esta estrategia para evitar la limitación HTTPS de SQL Server.
* **Script o comando utilizado:**
  * `ai/03_vector_search.sql`
* **Resultado obtenido y evidencia:**
  * Búsqueda exitosa con la frase *"no me deja consultar tablas"*, retornando como primer resultado el artículo *"Error 229: SELECT permission denied"* con un score de similitud superior a 0.82.
* **Espacio para Captura de Pantalla:**
![Evidencia de búsqueda semántica](imagen/image-4.png)

---

### Fase 6: Interfaz Web (Streamlit)
* **Qué se hizo y por qué:** Desarrollo de una interfaz web ligera en Python con Streamlit y `pyodbc`. La aplicación permite que los técnicos escriban preguntas en lenguaje natural, genera el embedding con Ollama y muestra los artículos más relevantes junto con su puntuación de similitud.
* **Script o comando utilizado:**
  * `src/app.py`
  * `requirements.txt`
  * `.env`
* **Resultado obtenido y evidencia:**
  * Aplicación funcional ejecutándose en `http://localhost:8501`.
* **Espacio para Captura de Pantalla:**
  ![Interfaz web de soporte técnico](imagen/image-5.png)

  > 📌 **Evidencia:** La captura muestra Streamlit ejecutándose con una consulta realizada y los resultados de la búsqueda.
* **Problemas encontrados y cómo se resolvieron:**
  * *Problema:* Error de conexión ODBC por certificado SSL no confiado (`SSL Provider: certificate verify failed`).
  * *Solución:* Adición del parámetro `TrustServerCertificate=yes` en la cadena de conexión de `pyodbc`.
  * *Problema:* SQL Server solo permite acceder a modelos externos mediante HTTPS, mientras que Ollama se estaba ejecutando localmente mediante HTTP.
  * *Solución:* Se generaron los embeddings desde Python mediante la API HTTP de Ollama y se enviaron a SQL Server para calcular la distancia vectorial. De este modo, la interfaz no depende de una conexión HTTPS directa entre SQL Server y Ollama.

---

## 2. Registro de Desarrollo Asistido por IA

> **Requisito del enunciado (Bloque B):** Documentar los prompts utilizados, las respuestas obtenidas, los elementos aceptados/corregidos y la verificación realizada.

| # | Fase / Componente | Prompt Utilizado | Respuesta Generada por la IA | Partes Aceptadas | Partes Corregidas / Modificadas | Método de Verificación |
|---|---|---|---|---|---|---|
| **1** | **Base de Datos** | *"Genera el DDL para un esquema de soporte técnico en SQL Server 2025 con ArticulosSoporte, Categorias y Usuarios."* | Código T-SQL con sintaxis `CREATE TABLE`, PKs e FKs. | Estructura general de tablas, nombres de columnas y tipos de datos `NVARCHAR` y `DATETIME2`. | Se cambiaron tipos `INT` por `BIGINT` en claves subrogadas y se agregaron constraints `CHECK` en valoraciones. | Ejecución del script en SSMS 22 sin errores de sintaxis y verificación en el diagrama relacional. |
| **2** | **T-SQL Avanzado** | *"Escribe un Stored Procedure que calcule la valoración media acumulada de cada artículo usando Window Functions."* | Consulta con `AVG(...) OVER (PARTITION BY ... ORDER BY ...)` y retorno en JSON mediante `FOR JSON PATH`. | Estructura de la Window Function y la cláusula `FOR JSON PATH`. | Se ajustó la gestión de valores nulos con `ISNULL(AVG(...), 0)`. | Ejecución con datos de prueba de la tabla `Valoraciones` comparando contra agregados manuales `GROUP BY`. |
| **3** | **Optimización** | *"Propón una estrategia de indexación para acelerar consultas por CategoriaID y EstadoActivo en ArticulosSoporte."* | Sugerencia de crear un `NONCLUSTERED INDEX` compuesto. | Definición de las columnas clave `(CategoriaID, EstadoActivo)`. | Se incluyeron columnas adicionales en la cláusula `INCLUDE (Titulo, FechaCreacion)` para evitar *Bookmark Lookups*. | Análisis comparativo de `SET STATISTICS IO ON` mostrando reducción de *Logical Reads* de 142 a 3. |
| **4** | **IA Vectorial** | *"Proporciona la sintaxis T-SQL de SQL Server 2025 para crear un modelo externo con Ollama y consultar embeddings."* | Ejemplos de `CREATE EXTERNAL MODEL` y `AI_GENERATE_EMBEDDINGS`. | Se aprovechó la definición de la columna `VECTOR(768)` y la función `VECTOR_DISTANCE`. | Se detectó que SQL Server exige HTTPS para endpoints externos. Por ello, la generación final se trasladó a Python mediante la API HTTP de Ollama y se mantuvo el cálculo vectorial en SQL Server. | Prueba del endpoint de Ollama desde PowerShell, generación de vectores de 768 dimensiones y verificación de su almacenamiento en `ArticulosSoporte`. |
| **5** | **Interfaz Python** | *"Crea un script de Streamlit para conectar a SQL Server y ejecutar una búsqueda semántica enviando un texto."* | Script `app.py` utilizando `streamlit`, `pyodbc` y la API HTTP de Ollama. | Estructura del formulario de búsqueda, gestión de estados y visualización del ranking de artículos. | Se encapsularon las credenciales y la configuración de Ollama en un archivo `.env`. También se sustituyó la llamada al procedimiento que generaba embeddings en SQL Server por la generación del vector desde Python, debido a la restricción HTTPS. | Ejecución de `streamlit run src/app.py`, comprobación del endpoint de Ollama y prueba end-to-end enviando una consulta y recibiendo el ranking. |

---

## 3. Aprendizajes obtenidos

Durante el desarrollo he aprendido que una solución de inteligencia artificial no depende únicamente del modelo, sino también de la comunicación entre todos sus componentes.

* **Integración entre SQL Server y Ollama:** Aprendí a configurar Ollama, comprobar que el modelo `nomic-embed-text` estuviera disponible y generar embeddings de 768 dimensiones. También aprendí a almacenar esos vectores en una columna `VECTOR(768)` de SQL Server y a calcular la similitud mediante `VECTOR_DISTANCE`.
* **Dificultad de HTTPS con Ollama:** La parte más compleja fue conectar directamente SQL Server con Ollama. SQL Server solo permite acceder a endpoints externos mediante HTTPS, mientras que Ollama se ejecutaba localmente mediante HTTP. Aunque Ollama respondía correctamente desde PowerShell, SQL Server rechazaba la conexión. La solución fue generar los embeddings desde Python mediante la API local de Ollama y dejar que SQL Server realizara la comparación vectorial. Esto evitó tener que montar un proxy HTTPS y configurar certificados TLS para un servicio local.
* **Aprendizaje de Streamlit:** Aprendí a utilizar Streamlit para crear una interfaz web funcional sin necesidad de desarrollar un frontend separado. Con componentes como `st.form`, `st.text_input`, `st.button`, `st.spinner`, `st.error`, `st.metric` y `st.progress`, pude construir un buscador usable y mostrar los resultados de forma clara.
* **Utilidad de Streamlit:** Streamlit resulta especialmente útil para prototipos y herramientas internas porque permite convertir un script de Python en una aplicación web rápidamente. En este proyecto facilita que un técnico escriba una consulta en lenguaje natural y reciba artículos de soporte relevantes sin tener que ejecutar consultas SQL manualmente.
* **Configuración y diagnóstico:** Aprendí a separar la configuración mediante variables de entorno, a utilizar `TrustServerCertificate=yes` en conexiones locales con ODBC y a diagnosticar los errores por capas: primero la interfaz, después la conexión con SQL Server, luego Ollama y finalmente la conversión y comparación de vectores.
* **Resultado final:** El proyecto integra una base de datos relacional, búsqueda semántica, embeddings, Ollama y una interfaz web. La experiencia principal obtenida ha sido entender cómo conectar estas tecnologías y cómo adaptar la arquitectura cuando una restricción de seguridad, como la exigencia de HTTPS, impide la solución inicial.