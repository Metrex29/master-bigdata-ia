# Set up your Azure Databricks environment
Preparamos el entorno aprovisionando un workspace de Azure Databricks Premium desde Azure Cloud Shell para los laboratorios del curso.

# Provision an Azure Databricks Premium workspace

## Task 1: Open Azure Cloud Shell
Sign in to the Azure portal at `https://portal.azure.com` and open **Cloud Shell** selecting **Bash** as the shell type (if prompted, select **No storage account required**, choose the subscription, and click **Apply**):

![alt text](image.png)

## Task 2: Run the provisioning script
Ejecutamos el comando en Cloud Shell para descargar y lanzar el script de aprovisionamiento (crea el grupo de recursos `rg-dp750` y el workspace `adb-dp750`):



```bash
curl -sL [https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Instructions/Labs/00-setup.sh](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Instructions/Labs/00-setup.sh) | bash
```

![alt text](image-1.png)    