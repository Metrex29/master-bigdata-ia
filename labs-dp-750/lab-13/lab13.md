# Lab 13: Monitor, troubleshoot, and optimize workloads in Azure Databricks

En este lab hay que provocar skew y shuffle de más en Spark, verlos en el Spark UI y arreglarlos con broadcast join y AQE. Para eso pide un cluster clásico sin Photon (`perf-lab`), porque en serverless no hay Spark UI ni se pueden tocar las opciones de AQE.

El workspace del lab 12 es de tipo serverless y no deja crear clusters clásicos (en Compute solo aparece la pestaña Serverless), así que creamos otro en modo Híbrido:

| Recurso | Nombre | Región |
|---|---|---|
| Grupo de recursos | `rg-dp750-lab12` | France Central |
| Workspace Databricks | `adb-dp750-lab13` (Premium, Híbrido) | France Central |
| Grupo administrado | `rg-dp750-lab13-managed` | France Central |

![alt text](01-workspace-hibrido.png)

# Create a compute cluster

En **Compute > All-purpose compute > Create compute**:

- Nombre: `perf-lab`
- Policy: Unrestricted
- Single node
- Runtime: 18 LTS, sin Photon
- Node type: el que propone, `Standard_D4ds_v5` (4 cores)
- Terminate after: 30 minutos

Antes de darle a Create ya avisa de que la cuenta no tiene cores suficientes: Estimated available: 0, requested: 4.

![alt text](02-perf-lab-cuota.png)

Pulsamos **Create**. El cluster se queda arrancando unos minutos y termina con error. En el **Event log** salen dos ADD_NODES_FAILED y después TERMINATING:

![alt text](03-event-log.png)

El detalle del error es `Azure Quota Exceeded Exception`: la suscripción Azure for Students tiene límite 0 de cores para la familia `standardDDSv5Family` en France Central.

![alt text](04-error-cuota.png)

Sin cluster clásico no se puede seguir con el notebook (`13-monitor-troubleshoot-optimize-workloads-azure-databricks.ipynb`) ni con las partes del Spark UI, así que el lab se queda aquí.
