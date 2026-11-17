# Lab 02: Select and Configure Compute in Azure Databricks

Importamos el notebook del laboratorio en nuestro workspace:

In your Azure Databricks workspace, select Workspace, right-click the folder, and select Import:
- URL: `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/02-select-and-configure-compute.ipynb`


# Exercise 1: Create and Configure an All-Purpose Cluster

Creamos un clúster de desarrollo con las opciones de configuración solicitadas.

## Task 1.1: Create a new all-purpose cluster

In the left sidebar, select Compute, then Create compute. Turn OFF the Simple form. Set the following:
- Cluster name: `healthbridge-dev`
- Policy: Unrestricted
- Cluster mode: Multi node
- Access mode: Standard


## Task 1.2: Configure performance and runtime settings

Configuramos la versión, el tamaño de los workers y el auto-escalado para optimizar costes:

- Databricks Runtime version: latest LTS
- Worker type: memory-optimized instance (e.g., E-series VM)
- Enable Autoscaling (Min workers: 1, Max workers: 3)
- Auto termination: 15 minutes
- Enable Photon Acceleration

Select Create compute and wait for it to reach a Running state:


# Exercise 2: Install a Cluster-Scoped Library

Instalamos la librería `faker` a nivel de clúster para generar datos sintéticos en nuestras pruebas.

## Task 2.1: Install faker as a cluster-scoped library

In the Compute page, select your `healthbridge-dev` cluster, go to the Libraries tab, and select Install new:
- Library source: PyPI
- Package: `faker==40.8.0`

Select Install and wait for the library status to show Installed:
![alt text](image.png)


# Exercise 3: Work with Libraries in a Notebook

Abrimos el notebook importado y lo asociamos a un compute serverless para completar los ejercicios prácticos de código. *(Nota: terminamos borrando el clúster anterior para no gastar)*.

## Attach the notebook to Serverless compute

Open the `02-select-and-configure-compute` notebook. In the compute selector at the top, choose Serverless compute:
![alt text](image-1.png)


## Task 3.1 — Install the faker library notebook-scoped

Instalamos la librería a nivel de notebook usando el comando mágico:

```python
%pip install faker==40.8.0
```

![alt text](image-2.png)

## Task 4.1 — Generate a synthetic patient admissions DataFrame

![alt text](image-3.png)

## Task 4.2 — Analyze admissions by diagnosis code

![alt text](image-4.png)