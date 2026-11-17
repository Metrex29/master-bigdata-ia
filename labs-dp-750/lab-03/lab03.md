# Lab 03: Create and Organize Objects in Unity Catalog

En este laboratorio montamos desde cero el espacio de nombres de Unity Catalog para la **Lakeside University**: un catálogo de desarrollo, los esquemas de la arquitectura medallion (bronze, silver, gold), tablas con claves primarias y foráneas, vistas, un volumen con un CSV y una función SQL reutilizable. Al final usamos `ALTER` para añadir una columna y etiquetar el catálogo.

Estructura final que vamos a crear:

```txt
edu_dev  [catalog]  tags: environment, university, data_classification
├── bronze
│   └── raw_files/  [managed volume] → students.csv
├── silver
│   ├── students, courses, enrollments  [tables con PK/FK]
│   ├── vw_student_enrollments          [view]
│   └── get_grade_classification()      [function]
└── gold
    └── vw_department_enrollment_stats  [materialized view]
```

# Import the lab notebook

Vamos a **Workspace**, en nuestra carpeta de labs hacemos clic en **⋮ > Import**, elegimos **URL** y pegamos:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/03-create-and-organize-objects-in-unity-catalog.ipynb`

Abrimos el notebook y seleccionamos **Serverless** en el selector de compute.

> 📸 *Captura: notebook importado con Serverless seleccionado*

# Exercise 1: Set Up the Catalog Structure

## Task 1.1: Create the development catalog

Creamos el catálogo `edu_dev`. Como el workspace no tiene almacenamiento por defecto, sacamos la ruta raíz (*Storage Root*) del catálogo actual y la usamos como `MANAGED LOCATION`:

```python
default_catalog = spark.catalog.currentCatalog()

storage_root = (
    spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}")
    .filter("info_name = 'Storage Root'")
    .select("info_value")
    .first()[0]
)
print(f"Storage root: {storage_root}")

spark.sql(f"""
    CREATE CATALOG IF NOT EXISTS edu_dev
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Development environment for Lakeside University data platform'
""")
```

> 📸 *Captura: salida con el Storage root y el catálogo creado*

## Task 1.2: Create medallion schemas

Creamos los tres esquemas de la arquitectura medallion: **bronze** (datos en bruto), **silver** (datos limpios) y **gold** (datos agregados para análisis):

```sql
%sql
CREATE SCHEMA IF NOT EXISTS edu_dev.bronze
COMMENT 'Raw ingested data — unmodified source files';

CREATE SCHEMA IF NOT EXISTS edu_dev.silver
COMMENT 'Cleaned, validated, and enriched data';

CREATE SCHEMA IF NOT EXISTS edu_dev.gold
COMMENT 'Aggregated, analytics-ready data';
```

> 📸 *Captura: Catalog Explorer mostrando edu_dev con bronze, silver y gold*

# Exercise 2: Create Tables with Constraints

En Unity Catalog las PK y FK son **informativas**: documentan el modelo y ayudan al optimizador, pero no impiden insertar datos que las incumplan.

## Task 2.1: Create the `students` table

```sql
%sql
CREATE TABLE IF NOT EXISTS edu_dev.silver.students (
  student_id      BIGINT NOT NULL,
  first_name      STRING,
  last_name       STRING,
  email           STRING,
  enrollment_year INT,
  program         STRING,
  CONSTRAINT students_pk PRIMARY KEY (student_id)
);
```

## Task 2.2: Create the `courses` table

```sql
%sql
CREATE TABLE IF NOT EXISTS edu_dev.silver.courses (
  course_id   BIGINT NOT NULL,
  course_name STRING,
  department  STRING,
  credits     INT,
  CONSTRAINT courses_pk PRIMARY KEY (course_id)
);
```

## Task 2.3: Create the `enrollments` table with foreign keys

La tabla de matrículas enlaza alumnos con asignaturas mediante dos claves foráneas:

```sql
%sql
CREATE TABLE IF NOT EXISTS edu_dev.silver.enrollments (
  enrollment_id BIGINT NOT NULL,
  student_id    BIGINT,
  course_id     BIGINT,
  semester      STRING,
  grade         DECIMAL(4,2),
  CONSTRAINT enrollments_pk          PRIMARY KEY (enrollment_id),
  CONSTRAINT enrollments_students_fk FOREIGN KEY (student_id) REFERENCES edu_dev.silver.students(student_id),
  CONSTRAINT enrollments_courses_fk  FOREIGN KEY (course_id)  REFERENCES edu_dev.silver.courses(course_id)
);
```

## Sample data

Ejecutamos sin modificar la celda que inserta los datos de ejemplo (10 alumnos, 6 asignaturas y 15 matrículas).

> 📸 *Captura: celda de inserción ejecutada (num_inserted_rows)*

# Exercise 3: Create Views

## Task 3.1: Create a standard view

Una vista normal no guarda datos, solo la consulta. Esta une las tres tablas para ver las matrículas de forma legible:

```sql
%sql
CREATE OR REPLACE VIEW edu_dev.silver.vw_student_enrollments AS
SELECT
  CONCAT(s.first_name, ' ', s.last_name) AS full_name,
  s.email,
  c.course_name,
  c.department,
  e.semester,
  e.grade
FROM edu_dev.silver.enrollments e
JOIN edu_dev.silver.students s ON e.student_id = s.student_id
JOIN edu_dev.silver.courses  c ON e.course_id  = c.course_id;
```

## Task 3.2: Create a materialized view for department statistics

La vista materializada **sí guarda el resultado** precalculado, así que las consultas analíticas son más rápidas. La ponemos en `gold`:

```sql
%sql
CREATE MATERIALIZED VIEW IF NOT EXISTS edu_dev.gold.vw_department_enrollment_stats AS
SELECT
  c.department,
  COUNT(*)                     AS total_enrollments,
  ROUND(AVG(e.grade), 2)       AS avg_grade,
  COUNT(DISTINCT e.student_id) AS distinct_students
FROM edu_dev.silver.enrollments e
JOIN edu_dev.silver.courses c ON e.course_id = c.course_id
GROUP BY c.department;
```

> ⚠️ Si falla, cambiamos el compute del notebook a un **Serverless SQL warehouse** (las vistas materializadas lo necesitan).

Comprobamos el resultado:

```sql
%sql
SELECT * FROM edu_dev.gold.vw_department_enrollment_stats;
```

Debe salir una fila por departamento (Computer Science, Data Science y Mathematics).

> 📸 *Captura: resultado de la vista materializada*

# Exercise 4: Create a Volume and Read Files

Los volúmenes llevan la gobernanza de Unity Catalog también a los **archivos**, no solo a las tablas.

## Task 4.1: Create a managed volume

```sql
%sql
CREATE VOLUME IF NOT EXISTS edu_dev.bronze.raw_files
COMMENT 'Landing area for raw CSV files from the student information system';
```

## Task 4.2: Write a CSV file to the volume

Ejecutamos sin modificar la celda que escribe `students.csv` en `/Volumes/edu_dev/bronze/raw_files/` con `dbutils.fs.put`.

## Task 4.3: Read the CSV from the volume into a DataFrame

```python
df = spark.read.csv(
    "/Volumes/edu_dev/bronze/raw_files/students.csv",
    header=True,
    inferSchema=True
)
display(df)
```

> 📸 *Captura: DataFrame con los 10 alumnos leídos desde el volumen*

# Exercise 5: Create a Reusable SQL Function

## Task 5.1: Create a grade classification function

Guardamos la lógica de las notas en una función de Unity Catalog para no repetir el `CASE` en cada consulta:

```sql
%sql
CREATE OR REPLACE FUNCTION edu_dev.silver.get_grade_classification(grade DECIMAL(4,2))
RETURNS STRING
COMMENT 'Returns a letter grade classification based on the Lakeside University grading scale'
RETURN CASE
  WHEN grade >= 8.5 THEN 'A'
  WHEN grade >= 7.0 THEN 'B'
  WHEN grade >= 5.5 THEN 'C'
  WHEN grade >= 4.0 THEN 'D'
  ELSE 'F'
END;
```

## Task 5.2: Test the function

```sql
%sql
SELECT
  enrollment_id,
  student_id,
  course_id,
  semester,
  grade,
  edu_dev.silver.get_grade_classification(grade) AS grade_classification
FROM edu_dev.silver.enrollments
ORDER BY enrollment_id;
```

> 📸 *Captura: matrículas con la columna grade_classification*

# Exercise 6: DDL Operations

## Task 6.1: Add a column to the students table

```sql
%sql
ALTER TABLE edu_dev.silver.students
ADD COLUMN phone_number STRING
COMMENT 'Student contact phone number';
```

## Task 6.2: Apply tags to the catalog

```sql
%sql
ALTER CATALOG edu_dev SET TAGS (
  'environment'         = 'development',
  'university'          = 'lakeside',
  'data_classification' = 'internal'
);
```

## Task 6.3: Verify your work

Comprobamos que todo está en su sitio:

```sql
%sql
SHOW TABLES IN edu_dev.silver;
DESCRIBE TABLE edu_dev.silver.students;      -- debe aparecer phone_number
DESCRIBE CATALOG EXTENDED edu_dev;

SELECT *
FROM system.information_schema.catalog_tags
WHERE catalog_name = 'edu_dev';
```

> 📸 *Captura: DESCRIBE con phone_number y la consulta de catalog_tags con las 3 etiquetas*

# Exercise (optional): Configure an AI/BI Genie Space

Desde **+ New > Genie space** creamos `Lakeside University Analytics` con las tablas `students`, `courses`, `enrollments`, `vw_student_enrollments` y `vw_department_enrollment_stats`. En la columna `enrollments.grade` añadimos la descripción de la escala de notas y en el chat preguntamos:

`Which department has the highest average grade?`

Comparamos el SQL que genera Genie con nuestra vista materializada.

> 📸 *Captura: respuesta de Genie con el SQL generado*

# Clean up (optional)

```sql
DROP CATALOG IF EXISTS edu_dev CASCADE;
```
