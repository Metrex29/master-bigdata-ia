# Lab 03: Create and Organize Objects in Unity Catalog

En este laboratorio montamos desde cero la estructura de Unity Catalog para la Lakeside University. Creamos un catálogo de desarrollo con sus esquemas bronze, silver y gold, las tablas con claves primarias y foráneas, un par de vistas, un volumen con un CSV y una función SQL. Al final usamos `ALTER` para añadir una columna y ponerle etiquetas al catálogo.

Nota: el enunciado llama al catálogo `edu_dev`, pero al ejecutarlo me salía `PERMISSION_DENIED: User does not have USE CATALOG on Catalog 'edu_dev'`. En Tajamar todos los workspaces usan el mismo metastore y ese nombre ya lo había cogido otro compañero, así que lo he llamado `edu_dev_carlos`.

Esta es la estructura que vamos a crear:

```txt
edu_dev_carlos  [catalog]  tags: environment, university, data_classification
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

Vamos a **Workspace**, en la carpeta de los labs le damos a **⋮ > Import**, elegimos **URL** y pegamos esta dirección:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/03-create-and-organize-objects-in-unity-catalog.ipynb`

Abrimos el notebook y en el selector de compute de arriba elegimos **Serverless**:

![alt text](01-notebook.png)

![alt text](01-serverless.png)

# Exercise 1: Set Up the Catalog Structure

## Task 1.1: Create the development catalog

Creamos el catálogo `edu_dev_carlos`. Como el workspace no tiene almacenamiento por defecto, sacamos la ruta raíz (*Storage Root*) del catálogo actual y la usamos como `MANAGED LOCATION`:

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
    CREATE CATALOG IF NOT EXISTS edu_dev_carlos
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Development environment for Lakeside University data platform'
""")
```

![alt text](02-catalogo.png)

## Task 1.2: Create medallion schemas

Creamos los tres esquemas de la arquitectura medallion: bronze (datos en bruto), silver (datos limpios) y gold (datos agregados para análisis):

```sql
%sql
CREATE SCHEMA IF NOT EXISTS edu_dev_carlos.bronze
COMMENT 'Raw ingested data — unmodified source files';

CREATE SCHEMA IF NOT EXISTS edu_dev_carlos.silver
COMMENT 'Cleaned, validated, and enriched data';

CREATE SCHEMA IF NOT EXISTS edu_dev_carlos.gold
COMMENT 'Aggregated, analytics-ready data';
```

![alt text](03-esquemas.png)

# Exercise 2: Create Tables with Constraints

Ojo, en Unity Catalog las PK y FK son solo informativas. Sirven para documentar el modelo y ayudan al optimizador, pero si insertamos datos que no las cumplen no da error.

## Task 2.1: Create the `students` table

```sql
%sql
CREATE TABLE IF NOT EXISTS edu_dev_carlos.silver.students (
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
CREATE TABLE IF NOT EXISTS edu_dev_carlos.silver.courses (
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
CREATE TABLE IF NOT EXISTS edu_dev_carlos.silver.enrollments (
  enrollment_id BIGINT NOT NULL,
  student_id    BIGINT,
  course_id     BIGINT,
  semester      STRING,
  grade         DECIMAL(4,2),
  CONSTRAINT enrollments_pk          PRIMARY KEY (enrollment_id),
  CONSTRAINT enrollments_students_fk FOREIGN KEY (student_id) REFERENCES edu_dev_carlos.silver.students(student_id),
  CONSTRAINT enrollments_courses_fk  FOREIGN KEY (course_id)  REFERENCES edu_dev_carlos.silver.courses(course_id)
);
```

## Sample data

Ejecutamos sin modificar la celda que inserta los datos de ejemplo (10 alumnos, 6 asignaturas y 15 matrículas).

![alt text](04-insert.png)

# Exercise 3: Create Views

## Task 3.1: Create a standard view

Una vista normal no guarda datos, solo la consulta. Esta une las tres tablas para ver las matrículas de forma legible:

```sql
%sql
CREATE OR REPLACE VIEW edu_dev_carlos.silver.vw_student_enrollments AS
SELECT
  CONCAT(s.first_name, ' ', s.last_name) AS full_name,
  s.email,
  c.course_name,
  c.department,
  e.semester,
  e.grade
FROM edu_dev_carlos.silver.enrollments e
JOIN edu_dev_carlos.silver.students s ON e.student_id = s.student_id
JOIN edu_dev_carlos.silver.courses  c ON e.course_id  = c.course_id;
```

## Task 3.2: Create a materialized view for department statistics

La vista materializada en cambio guarda el resultado ya calculado, y por eso las consultas van más rápido. Esta la dejamos en `gold`:

```sql
%sql
CREATE MATERIALIZED VIEW IF NOT EXISTS edu_dev_carlos.gold.vw_department_enrollment_stats AS
SELECT
  c.department,
  COUNT(*)                     AS total_enrollments,
  ROUND(AVG(e.grade), 2)       AS avg_grade,
  COUNT(DISTINCT e.student_id) AS distinct_students
FROM edu_dev_carlos.silver.enrollments e
JOIN edu_dev_carlos.silver.courses c ON e.course_id = c.course_id
GROUP BY c.department;
```

Si esta celda da error hay que cambiar el compute del notebook a un **Serverless SQL warehouse**, que es lo que necesitan las vistas materializadas.

Comprobamos el resultado:

```sql
%sql
SELECT * FROM edu_dev_carlos.gold.vw_department_enrollment_stats;
```

Debe salir una fila por departamento (Computer Science, Data Science y Mathematics).

![alt text](05-vista-materializada.png)

# Exercise 4: Create a Volume and Read Files

Con los volúmenes podemos gestionar también archivos desde Unity Catalog, con los mismos permisos que las tablas.

## Task 4.1: Create a managed volume

```sql
%sql
CREATE VOLUME IF NOT EXISTS edu_dev_carlos.bronze.raw_files
COMMENT 'Landing area for raw CSV files from the student information system';
```

## Task 4.2: Write a CSV file to the volume

Ejecutamos sin modificar la celda que escribe `students.csv` en `/Volumes/edu_dev_carlos/bronze/raw_files/` con `dbutils.fs.put`.

## Task 4.3: Read the CSV from the volume into a DataFrame

```python
df = spark.read.csv(
    "/Volumes/edu_dev_carlos/bronze/raw_files/students.csv",
    header=True,
    inferSchema=True
)
display(df)
```

![alt text](06-csv-volumen.png)

# Exercise 5: Create a Reusable SQL Function

## Task 5.1: Create a grade classification function

Guardamos la lógica de las notas en una función de Unity Catalog para no repetir el `CASE` en cada consulta:

```sql
%sql
CREATE OR REPLACE FUNCTION edu_dev_carlos.silver.get_grade_classification(grade DECIMAL(4,2))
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
  edu_dev_carlos.silver.get_grade_classification(grade) AS grade_classification
FROM edu_dev_carlos.silver.enrollments
ORDER BY enrollment_id;
```

![alt text](07-grade-classification.png)

# Exercise 6: DDL Operations

## Task 6.1: Add a column to the students table

```sql
%sql
ALTER TABLE edu_dev_carlos.silver.students
ADD COLUMN phone_number STRING
COMMENT 'Student contact phone number';
```

## Task 6.2: Apply tags to the catalog

```sql
%sql
ALTER CATALOG edu_dev_carlos SET TAGS (
  'environment'         = 'development',
  'university'          = 'lakeside',
  'data_classification' = 'internal'
);
```

## Task 6.3: Verify your work

Comprobamos que todo está en su sitio:

```sql
%sql
SHOW TABLES IN edu_dev_carlos.silver;
DESCRIBE TABLE edu_dev_carlos.silver.students;      -- debe aparecer phone_number
DESCRIBE CATALOG EXTENDED edu_dev_carlos;

SELECT *
FROM system.information_schema.catalog_tags
WHERE catalog_name = 'edu_dev_carlos';
```

![alt text](08-describe-tags.png)

# Clean up (optional)

```sql
DROP CATALOG IF EXISTS edu_dev_carlos CASCADE;
```
