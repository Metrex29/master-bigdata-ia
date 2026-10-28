# Lab 01: Explore Azure Databricks
En este laboratorio nos vamos a familiarizar con la interfaz de Azure Databricks, probaremos su asistente de código (Genie) y dejaremos preparados los datos y el notebook del curso.

# Exercise 1: Navigate the Azure Databricks Workspace UI

## Task 1: Explore the workspace sidebar
Echamos un vistazo por la barra lateral para situarnos con las secciones principales (Workspace, Catalog, Compute, etc.) y las opciones de creación de recursos:

![alt text](image-2.png)

## Task 2: Explore Genie Code
Abrimos el panel del asistente de IA (icono de Genie Code arriba a la derecha) y le pasamos el siguiente prompt de prueba:

`What can I do with Azure Databricks as a data engineer?`

Vemos la respuesta que nos genera:
![alt text](image-3.png)


## Task 3: Upload a sample transportation dataset
Primero creamos un volumen en Unity Catalog para almacenar el archivo. Vamos a **Catalog > adb-dp750 > default**, hacemos clic en el menú ⋮, seleccionamos **Create > Volume**, lo llamamos `lab_data` (tipo Managed) y lo creamos:
![alt text](image-4.png)

Ahora vamos a **+ New > Add or upload data > Upload files** y subimos el archivo `routes.csv` seleccionando el volumen que acabamos de crear (`adb-dp750 > default > lab_data`) como destino. Comprobamos en el catálogo que el archivo se ha subido bien:

![alt text](image-5.png)
# Import the lab notebook
Vamos a **Workspace**, creamos una carpeta para los laboratorios y seleccionamos **Import**. Elegimos la opción **URL** y pegamos la dirección del notebook del laboratorio:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/01-explore-azure-databricks.ipynb`


![alt text](image-6.png)
# Continue in the notebook
Abrimos el notebook que acabamos de importar y, muy importante, nos aseguramos de seleccionar **Serverless compute** en el selector de clústeres de la parte superior antes de empezar. Seguimos y ejecutamos las celdas desde ahí:

![alt text](image-7.png)