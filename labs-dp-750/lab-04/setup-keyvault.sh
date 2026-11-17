#!/bin/bash
# Lab 04 — Key Vault + secreto + secret scope de Databricks (ejecutar en Azure Cloud Shell, Bash)
set -e

RG=rg-dp750
LOC=francecentral
KV=kv-northmart-carlos
DBX_HOST=https://adb-7405607865064958.18.azuredatabricks.net
DBX_APP=2ff814a6-3304-4ab8-85cb-cd0e6f879c1d   # app id de AzureDatabricks en Entra ID

echo "1) Creando Key Vault $KV (modelo Vault access policy)..."
az keyvault create -n $KV -g $RG -l $LOC --sku standard --enable-rbac-authorization false -o none

echo "2) Access policies: nuestro usuario (get/list/set) y AzureDatabricks (get/list)..."
az keyvault set-policy -n $KV --upn "$(az ad signed-in-user show --query userPrincipalName -o tsv)" \
  --secret-permissions get list set -o none
az keyvault set-policy -n $KV --spn $DBX_APP --secret-permissions get list -o none

echo "3) Secreto loyalty-api-key..."
az keyvault secret set --vault-name $KV -n loyalty-api-key --value NORTHMART-LOYALTY-2026-SECURE -o none

echo "4) Secret scope retail-kv-scope en Databricks..."
KV_ID=$(az keyvault show -n $KV --query id -o tsv)
KV_URI=$(az keyvault show -n $KV --query properties.vaultUri -o tsv)
TOKEN=$(az account get-access-token --resource $DBX_APP --query accessToken -o tsv)
curl -s -X POST "$DBX_HOST/api/2.0/secrets/scopes/create" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"scope\":\"retail-kv-scope\",\"scope_backend_type\":\"AZURE_KEYVAULT\",\"initial_manage_principal\":\"users\",\"backend_azure_keyvault\":{\"resource_id\":\"$KV_ID\",\"dns_name\":\"$KV_URI\"}}"
echo
echo "Vault URI:   $KV_URI"
echo "Resource ID: $KV_ID"
echo "LAB04 SETUP OK"
