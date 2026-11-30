# Databricks notebook source
# MAGIC %md
# MAGIC # Tests de las reglas de calidad
# MAGIC Ejecuta `tests/` con pytest sobre el cómputo serverless. Es la primera tarea del job:
# MAGIC si una regla está mal, el pipeline no llega a tocar los datos.

# COMMAND ----------

# MAGIC %pip install pytest -q

# COMMAND ----------

import os, sys
import pytest

raiz = os.path.abspath("..")
sys.dont_write_bytecode = True  # la carpeta del workspace no admite .pyc
codigo = pytest.main([os.path.join(raiz, "tests"), "-v", "-p", "no:cacheprovider", "--rootdir", raiz])
if codigo != 0:
    raise Exception(f"Fallan los tests (código {codigo})")
