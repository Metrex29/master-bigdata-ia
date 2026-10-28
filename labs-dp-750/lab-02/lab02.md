# Lab 02: Select and Configure Compute in Azure Databricks
En este laboratorio vamos a aprender a crear un clúster de cómputo configurando su escalado y auto-apagado para ahorrar costes, y veremos cómo instalar librerías de Python tanto a nivel de clúster como a nivel de notebook.

# Import the notebook
Importamos el notebook del laboratorio copiando la URL proporcionada en **Workspace > Import > URL**:
`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/02-select-and-configure-compute.ipynb`



# Exercise 1: Create and Configure an All-Purpose Cluster
Vamos a **Compute > Create compute**. Desactivamos la vista simple (*Simple form dropdown to OFF*) y configuramos el clúster con estos parámetros:
- **Cluster name**: `healthbridge-dev`
- **Policy**: Unrestricted
- **Cluster mode**: Multi node
- **Access mode**: Standard
- **Databricks Runtime**: La última versión LTS (Long Term Support).
- **Worker**: Habilitamos *Autoscaling* (Min 1 - Max 3 workers).
- **Auto termination**: Activado y configurado a 15 minutos de inactividad.
- **Photon Acceleration**: Activado.

Lanzamos la creación y esperamos a que el estado pase a *Running*:



# Exercise 2: Install a Cluster-Scoped Library
Con el clúster ejecutándose, vamos a la pestaña **Libraries** dentro de la configuración del clúster `healthbridge-dev` y pulsamos en **Install new**.

Seleccionamos **PyPI** y especificamos la versión exacta del paquete que queremos instalar para todo el clúster: `faker==40.8.0`. Esperamos a que su estado marque *Installed*:



# Stop or delete the cluster
Para evitar costes innecesarios de la máquina virtual (ya que usaremos Serverless para el resto de la práctica), volvemos a la pestaña **Compute**, seleccionamos nuestro clúster `healthbridge-dev` y procedemos a eliminarlo o detenerlo (*Terminate*).



# Exercise 3: Work with Libraries in a Notebook
Abrimos el notebook `02-select-and-configure-compute` que importamos al principio. 
Nos aseguramos de conectarlo arriba a la izquierda al entorno de **Serverless compute** (ya que el clúster anterior lo hemos borrado) y ejecutamos los ejercicios de Python y SQL para instalar y usar la librería `faker` a nivel de celda de notebook (`%pip install`): 