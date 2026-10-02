# Propuesta de Proyecto: Base de Conocimiento y Sistema de Soporte Técnico Inteligente

**Certificación:** Microsoft DP-800: SQL AI Developer Associate  
**Entorno de Ejecución:** SQL Server 2025 (Local)  
**Nivel de Dificultad:** **Nivel 2** (SQL Server 2025 + T-SQL + Seguridad/Optimización + Embeddings + Búsqueda Semántica)  

---

## 1. Caso de Estudio y Contexto de Negocio
El proyecto aborda el diseño e implementación de una **Base de Conocimiento y Sistema de Soporte Técnico Inteligente** para una organización, desarrollado íntegramente sobre **SQL Server 2025** en un entorno local.

El sistema gestionará la información técnica de la empresa, centralizando artículos de resolución de incidencias, errores comunes de infraestructura, guías de configuración y registros de soporte.

---

## 2. Problema a Resolver
En los helpdesks y bases de conocimiento tradicionales, las consultas de búsqueda se basan en coincidencias de texto exactas (operadores `LIKE` o *Full-Text Search*). Este enfoque presenta severas limitaciones cuando:
* El usuario describe el problema en lenguaje natural sin conocer la terminología técnica exacta (por ejemplo, buscar *"no me deja consultar tablas"* en lugar de *"Error 229: SELECT permission denied"*).
* Existen múltiples formas de redactar un mismo síntoma o error.
* Se requiere ordenar los resultados por relevancia conceptual y no por frecuencia de palabras.

---

## 3. Solución Propuesta y Objetivos Técnicos
La solución aprovecha el motor relacional de **SQL Server 2025** combinado con sus nuevas capacidades de **IA vectorial en local**, permitiendo resolver consultas mediante similitud semántica.

### A. Modelo de Datos Relacional y T-SQL
* **Estructura Relacional:** Tablas normalizadas para `ArticulosSoporte`, `Categorias`, `Usuarios`, `HistorialConsultas` y `Valoraciones`, con integridad referencial mediante `PRIMARY KEY` y `FOREIGN KEY`, restricciones y tipos de datos adecuados.
* **Objetos de Programación:** Implementación de Vistas (`Views`), Procedimientos Almacenados (`Stored Procedures`) para ingesta y consulta, Funciones (`Functions`) y Disparadores (`Triggers`) para auditoría.
* **Consultas Avanzadas:** Desarrollo de consultas T-SQL utilizando `CTE`, `Window Functions` y manejo de metadatos en formato `JSON`.

### B. Módulo Técnico Especificado (Seguridad y Optimización)
* **Seguridad:** Configuración de usuarios y roles con el principio de mínimo privilegio (`GRANT`/`DENY`), aplicando **Row-Level Security (RLS)** o **Dynamic Data Masking** para limitar la visibilidad de datos sensibles según el perfil.
* **Optimización:** Estudio de rendimiento de una consulta crítica mediante el análisis del Plan de Ejecución (*Execution Plan*), comparando lecturas lógicas (*Logical Reads*) y coste (*Table/Index Scan* vs. *Index Seek*) antes y después de aplicar índices optimizados.

### C. Módulo de IA Vectorial y Búsqueda Semántica (Nivel 2)
* **Modelo de Embeddings Local:** Configuración de un modelo de embeddings ejecutado en local (vía Ollama u ONNX Runtime) usando la sintaxis `CREATE EXTERNAL MODEL` en SQL Server 2025.
* **Tipo de Datos `VECTOR`:** Almacenamiento directo de las representaciones vectoriales de las descripciones técnicas mediante `AI_GENERATE_EMBEDDINGS`.
* **Motor de Búsqueda Semántica:** Implementación de consultas de Búsqueda Vectorial por similitud conceptual (distancia coseno), devolviendo un *ranking* de los artículos más relevantes para la duda expresada por el usuario en lenguaje natural.

### D. Desarrollo Asistido por IA
* Registro y documentación de los *prompts* utilizados en herramientas de IA (Copilot / ChatGPT), validación del código SQL generado, correcciones aplicadas y verificación de su correcto funcionamiento.

---

## 4. Resultados Esperados
1. **Base de Datos Operativa:** Un entorno en SQL Server 2025 con datos de prueba realistas e integridad garantizada.
2. **Motor de Búsqueda Funcional:** Capacidad de responder a consultas en lenguaje natural mostrando los resultados más cercanos conceptualmente.
3. **Evidencias de Ejecución:** Demostración práctica de las mejoras de seguridad, optimización de índices y consultas vectoriales.
