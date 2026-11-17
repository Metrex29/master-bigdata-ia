# ==============================================================
# ClearCover Insurance — Claims Data Quality Pipeline
# Lakeflow Spark Declarative Pipelines (Lab 09 resuelto)
# ==============================================================

from pyspark import pipelines as dp
from pyspark.sql.functions import expr, count, sum as spark_sum


# --------------------------------------------------------------
# Exercise 3 + 4: nulos, estado y tipos de datos
# --------------------------------------------------------------

@dp.table(name='silver.claims_validated')
# Exercise 3
@dp.expect_or_drop('valid_claim_id',      'claim_id IS NOT NULL')
@dp.expect_or_drop('valid_customer_id',   'customer_id IS NOT NULL')
@dp.expect(        'valid_status',        "status IN ('OPEN', 'PENDING', 'CLOSED')")
@dp.expect_or_fail('valid_coverage',      'coverage_amount > 0')
# Exercise 4
@dp.expect_or_drop('valid_claim_date',    'claim_date IS NOT NULL')
@dp.expect_or_drop('valid_claim_amount',  'claim_amount IS NOT NULL')
@dp.expect_or_drop('non_negative_amount', 'claim_amount >= 0')
def claims_validated():
    '''Silver: validated insurance claims with full quality constraints applied.'''
    # try_cast devuelve NULL si el valor no se puede convertir.
    # (Con col().cast() en Serverless, el modo ANSI lanza un error en vez de NULL.)
    return (
        spark.readStream
        .table('insurance_lab_carlos.bronze.claims_raw')
        .withColumn('claim_date',   expr('try_cast(claim_date AS date)'))
        .withColumn('claim_amount', expr('try_cast(claim_amount AS decimal(12,2))'))
    )


# --------------------------------------------------------------
# Exercise 5: Schema drift con rescued data
# --------------------------------------------------------------

@dp.table(name='silver.claims_rescued')
def claims_rescued():
    '''Silver: raw claims loaded via Auto Loader with rescue schema evolution.'''
    return (
        spark.readStream
        .format('cloudFiles')
        .option('cloudFiles.format',              'csv')
        .option('header',                         'true')
        .option('cloudFiles.schemaLocation',      '/Volumes/insurance_lab_carlos/bronze/raw_files/_schema')
        .option('cloudFiles.schemaEvolutionMode', 'rescue')
        .option('rescuedDataColumn',              '_rescued_data')
        .option('cloudFiles.inferColumnTypes',    'true')
        .load('/Volumes/insurance_lab_carlos/bronze/raw_files/')
    )


# --------------------------------------------------------------
# Gold: Claims Summary (ya venía hecha)
# --------------------------------------------------------------

@dp.table(name='gold.claims_summary')
def claims_summary():
    '''Gold: aggregate claim counts and total amounts per type and status.'''
    return (
        spark.read.table('insurance_lab_carlos.silver.claims_validated')
        .groupBy('claim_type', 'status')
        .agg(
            count('claim_id').alias('claim_count'),
            spark_sum('claim_amount').alias('total_claim_amount')
        )
    )
