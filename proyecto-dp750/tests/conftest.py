import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))


@pytest.fixture(scope="session")
def spark():
    from pyspark.sql import SparkSession

    # En Databricks devuelve la sesión del notebook; en local crea una.
    return SparkSession.getActiveSession() or SparkSession.builder.master("local[1]").getOrCreate()
