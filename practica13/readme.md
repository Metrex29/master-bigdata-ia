# Práctica 13 - Python básico

Ejercicios de Python del máster de Big Data e IA, divididos en 4 sprints. Cada sprint es un notebook con los enunciados y mis soluciones debajo de `# Tu solución aquí`.

## Contenido

| Notebook | Tema | Ejercicios |
|---|---|---|
| `sprint_01_estructuras_datos.ipynb` | Listas, tuplas, set y diccionarios | 1.1 - 4.7 |
| `sprint_02_comprehensions.ipynb` | Comprehensions de lista, set y diccionario | 5.1 - 5.7 |
| `sprint_03_funciones.ipynb` | Funciones, `*args`, `**kwargs` y valores por defecto | 6.1 - 6.10 |
| `sprint_04_recursion.ipynb` | Funciones recursivas sobre estructuras anidadas | 7.1 - 7.10 |

### Sprint 1 - Estructuras de datos
- **Listas:** filtrado de lecturas de sensores, quitar duplicados, lotes con slicing, reparto round-robin y media móvil.
- **Tuplas:** desempaquetado, validación de esquemas, comparar versiones, solapes de jobs, MapReduce simulado y partition pruning.
- **Set:** usuarios activos, columnas con PII, duplicados, rutas sin vuelta, particiones de HDFS y réplicas de bloques.
- **Diccionarios:** agrupar, totales por clave, conteo de nulos, top de productos, fusión de configuraciones, lag de Kafka y broadcast join.

### Sprint 2 - Comprehensions
Filtrar registros, transponer una matriz, inferir tipos, generar rutas de particiones, parsear rutas estilo Hive y simular el `explode()` de Spark.

### Sprint 3 - Funciones
Validar registros, calcular KPIs, construir rutas y comandos `spark-submit`, contar por campo, un pequeño pipeline con varias funciones, reparto de carga entre ejecutores, costes de un LLM y validación de sus respuestas.

### Sprint 4 - Recursión
Profundidad de un JSON, buscar ficheros en un data lake, linaje de tablas, contar nulos, detectar ciclos en un DAG, tamaños legibles, tree reduce, ficheros pequeños por partición, trazas de un agente y resumen jerárquico.