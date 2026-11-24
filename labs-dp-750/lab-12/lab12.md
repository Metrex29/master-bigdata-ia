# Lab 12: Implement development lifecycle processes in Azure Databricks

En este lab tenemos un pipeline de pedidos: lee los pedidos en bruto, quita los registros inválidos, normaliza los estados y calcula el total con IVA. Le añadimos tests con pytest, lo empaquetamos en un Declarative Automation Bundle (DAB) y lo desplegamos con la CLI de Databricks desde PowerShell en local.

Como el workspace de los labs anteriores lo borramos, creamos uno nuevo para este:

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-dp750-lab12` | France Central |
| Workspace Databricks | `adb-dp750-lab12` (Premium, serverless) | France Central |

![alt text](01-workspace.png)

La parte 1 la lanzamos con la CLI (`workspace import` + `jobs submit` en serverless), igual que en los otros labs, y las capturas son de la ejecución en **Runs**.

# Part 1: Implement a testing strategy

## Import the notebook

Importamos el notebook desde **Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/12-implement-development-lifecycle-processes-in-azure-databricks.ipynb`

Compute: **Serverless**. El notebook completo está en [12-implement-development-lifecycle-processes-in-azure-databricks.ipynb](12-implement-development-lifecycle-processes-in-azure-databricks.ipynb).

## Exercise 1: Set up the testing environment

Instalamos pytest y escribimos `transforms.py` en `/tmp/lab12/`:

```python
%pip install pytest
import os
os.makedirs('/tmp/lab12', exist_ok=True)
```

| Función | Qué hace |
|---|---|
| `filter_valid_orders(df)` | Quita las filas con `order_id` o `customer_id` nulo |
| `normalize_status(df)` | Pasa `status` a minúsculas y quita espacios |
| `calculate_total_with_tax(df, tax_rate=0.21)` | Añade la columna `total_with_tax` |
| `run_order_pipeline(df, tax_rate=0.21)` | Ejecuta las tres en orden |

Importamos el módulo y sale `transforms.py loaded successfully.` con las cuatro funciones.

## Exercise 2: Write unit tests

Fixture con los 5 pedidos de ejemplo (uno sin `order_id` y otro sin `customer_id`):

```python
@pytest.fixture
def sample_orders():
    return pd.DataFrame({
        'order_id':    [1001,        1002,      None,        1004,        1005        ],
        'customer_id': ['C001',      'C002',    'C003',      None,        'C005'      ],
        'status':      ['Completed', 'PENDING', 'cancelled', 'completed', '  Pending  '],
        'total':       [150.00,      200.50,    75.00,       300.00,      125.75      ],
    })
```

Tests:

| Función | Tests |
|---|---|
| `filter_valid_orders` | sin `order_id` nulos, sin `customer_id` nulos, quedan 3 filas |
| `normalize_status` | todo en minúsculas, sin espacios |
| `calculate_total_with_tax` | existe la columna, 150.00 × 1.21, 200.50 con `tax_rate=0.10` |

```python
def test_filter_retains_correct_row_count(sample_orders):
    result = filter_valid_orders(sample_orders)
    assert len(result) == 3

def test_calculate_total_with_tax_custom_rate(sample_orders):
    result = calculate_total_with_tax(sample_orders, tax_rate=0.10)
    assert result.iloc[1]['total_with_tax'] == round(200.50 * 1.10, 2)
```

Lanzamos pytest desde el notebook. 8 passed.

![alt text](02-unit-tests.png)

## Exercise 3: Write an integration test

El notebook no trae celda para este ejercicio, así que la añadimos nosotros. Creamos los mismos pedidos con la sesión de Spark, pasamos a pandas y ejecutamos el pipeline entero:

```python
def test_full_pipeline_with_spark():
    spark = SparkSession.builder.getOrCreate()
    sdf = spark.createDataFrame(rows, 'order_id INT, customer_id STRING, status STRING, total DOUBLE')
    result = run_order_pipeline(sdf.toPandas())

    assert len(result) == 3
    assert sorted(result['status'].unique()) == ['completed', 'pending']
    assert list(result['total_with_tax']) == [181.5, 242.6, 152.16]
```

1 passed (los 2 warnings son de la propia librería de pyspark).

![alt text](03-integration-test.png)

# Part 2: Configure a Declarative Automation Bundle

## Install and configure the CLI

En PowerShell local:

```powershell
winget install Databricks.DatabricksCLI
databricks --version
databricks auth login --host https://adb-7405617871060450.10.azuredatabricks.net
```

Perfil `DEFAULT`, iniciamos sesión en el navegador.

```powershell
mkdir ~/order-pipeline-bundle; cd ~/order-pipeline-bundle
mkdir notebooks, resources
```

## Create databricks.yml

Completamos los tres TODO de la plantilla: la variable `cluster_policy_id`, la tarea `transform-data` y el target `prod`. Fichero: [order-pipeline-bundle/databricks.yml](order-pipeline-bundle/databricks.yml)

```yaml
bundle:
  name: order-pipeline-bundle

variables:
  environment:
    description: The deployment environment name
    default: development
  cluster_policy_id:
    description: The cluster policy ID used for job clusters
    default: ""

resources:
  jobs:
    order-pipeline-job:
      name: ${var.environment}-order-pipeline
      tasks:
        - task_key: validate-data
          notebook_task:
            notebook_path: ./notebooks/validate.py
        - task_key: transform-data
          depends_on:
            - task_key: validate-data
          notebook_task:
            notebook_path: ./notebooks/transform.py

targets:
  dev:
    default: true
    mode: development
    variables:
      environment: development
  prod:
    mode: production
    workspace:
      host: https://adb-0000000000000000.0.azuredatabricks.net
    variables:
      environment: production
```

## Create placeholder notebooks

```powershell
[System.IO.File]::WriteAllLines("$PWD\notebooks\validate.py",  @("# Databricks notebook source", "# validate"))
[System.IO.File]::WriteAllLines("$PWD\notebooks\transform.py", @("# Databricks notebook source", "# transform"))
```

![alt text](04-cli-y-carpeta.png)

# Part 3: Deploy and verify

## Validate and plan

```powershell
databricks bundle validate
databricks bundle plan
```

Validation OK! y el plan crea `order-pipeline-job`.

![alt text](05-validate-plan.png)

## Deploy and summary

```powershell
databricks bundle deploy -t dev
databricks bundle summary
```

Se suben 3 ficheros y se crea el job `[dev carlosraul_picon] development-order-pipeline`.

![alt text](06-deploy-summary.png)

## Verify in the UI

En **Jobs & Pipelines** aparece el job con el prefijo `[dev carlosraul_picon]`, marcado como Managed by Declarative Automation Bundles, con `validate-data` → `transform-data`.

![alt text](07-job-ui.png)

# Clean up (optional)

```powershell
databricks bundle destroy -t dev
```
