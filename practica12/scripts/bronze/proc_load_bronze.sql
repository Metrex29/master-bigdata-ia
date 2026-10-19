USE DataWarehouse;
GO

/*
===============================================================================
DDL Script: Create DWH Load Log Table (Ejercicio 2)
===============================================================================
Script Purpose:
    This script creates the logging table for ETL operations.
===============================================================================
*/
IF OBJECT_ID('dbo.dwh_load_log', 'U') IS NOT NULL
    DROP TABLE dbo.dwh_load_log;
GO

CREATE TABLE dbo.dwh_load_log (
    log_id        INT IDENTITY(1,1) PRIMARY KEY,
    layer         NVARCHAR(20),
    table_name    NVARCHAR(100),
    rows_loaded   INT,
    start_time    DATETIME,
    end_time      DATETIME,
    status        NVARCHAR(20),
    error_message NVARCHAR(4000)
);
GO

/*
===============================================================================
Stored Procedure: Load Bronze Layer (Source -> Bronze)
===============================================================================
Script Purpose:
    This stored procedure loads data into the 'bronze' schema from external CSV files.
    It performs the following actions:
    - Truncates the bronze tables before loading data.
    - Uses the `BULK INSERT` command to load data from csv Files to bronze tables.
    - Logs execution details into dbo.dwh_load_log.

Parameters:
    None.
	  This stored procedure does not accept any parameters or return any values.

Usage Example:
    EXEC bronze.load_bronze;
===============================================================================
*/
CREATE OR ALTER PROCEDURE bronze.load_bronze AS
BEGIN
	DECLARE @start_time DATETIME, @end_time DATETIME, @batch_start_time DATETIME, @batch_end_time DATETIME;
	DECLARE @rows_loaded INT, @current_table NVARCHAR(100); -- Variables for logging
	
	BEGIN TRY
		SET @batch_start_time = GETDATE();
		PRINT '================================================';
		PRINT 'Loading Bronze Layer';
		PRINT '================================================';

		PRINT '------------------------------------------------';
		PRINT 'Loading CRM Tables';
		PRINT '------------------------------------------------';

		SET @current_table = 'bronze.crm_cust_info';
		SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.crm_cust_info';
		TRUNCATE TABLE bronze.crm_cust_info;
		PRINT '>> Inserting Data Into: bronze.crm_cust_info';
		BULK INSERT bronze.crm_cust_info
		FROM 'C:\sql\dwh_project\datasets\source_crm\cust_info.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

        SET @current_table = 'bronze.crm_prd_info';
        SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.crm_prd_info';
		TRUNCATE TABLE bronze.crm_prd_info;
		PRINT '>> Inserting Data Into: bronze.crm_prd_info';
		BULK INSERT bronze.crm_prd_info
		FROM 'C:\sql\dwh_project\datasets\source_crm\prd_info.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

        SET @current_table = 'bronze.crm_sales_details';
        SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.crm_sales_details';
		TRUNCATE TABLE bronze.crm_sales_details;
		PRINT '>> Inserting Data Into: bronze.crm_sales_details';
		BULK INSERT bronze.crm_sales_details
		FROM 'C:\sql\dwh_project\datasets\source_crm\sales_details.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

		PRINT '------------------------------------------------';
		PRINT 'Loading ERP Tables';
		PRINT '------------------------------------------------';

		SET @current_table = 'bronze.erp_loc_a101';
		SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.erp_loc_a101';
		TRUNCATE TABLE bronze.erp_loc_a101;
		PRINT '>> Inserting Data Into: bronze.erp_loc_a101';
		BULK INSERT bronze.erp_loc_a101
		FROM 'C:\sql\dwh_project\datasets\source_erp\loc_a101.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

		SET @current_table = 'bronze.erp_cust_az12';
		SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.erp_cust_az12';
		TRUNCATE TABLE bronze.erp_cust_az12;
		PRINT '>> Inserting Data Into: bronze.erp_cust_az12';
		BULK INSERT bronze.erp_cust_az12
		FROM 'C:\sql\dwh_project\datasets\source_erp\cust_az12.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

		SET @current_table = 'bronze.erp_px_cat_g1v2';
		SET @start_time = GETDATE();
		PRINT '>> Truncating Table: bronze.erp_px_cat_g1v2';
		TRUNCATE TABLE bronze.erp_px_cat_g1v2;
		PRINT '>> Inserting Data Into: bronze.erp_px_cat_g1v2';
		BULK INSERT bronze.erp_px_cat_g1v2
		FROM 'C:\sql\dwh_project\datasets\source_erp\px_cat_g1v2.csv'
		WITH (
			FIRSTROW = 2,
			FIELDTERMINATOR = ',',
			TABLOCK
		);
		SET @rows_loaded = @@ROWCOUNT;
		SET @end_time = GETDATE();
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status) 
		VALUES ('bronze', @current_table, @rows_loaded, @start_time, @end_time, 'SUCCESS');
		PRINT '>> Load Duration: ' + CAST(DATEDIFF(second, @start_time, @end_time) AS NVARCHAR) + ' seconds';
		PRINT '>> -------------';

		SET @batch_end_time = GETDATE();
		PRINT '=========================================='
		PRINT 'Loading Bronze Layer is Completed';
        PRINT '   - Total Load Duration: ' + CAST(DATEDIFF(SECOND, @batch_start_time, @batch_end_time) AS NVARCHAR) + ' seconds';
		PRINT '=========================================='
	END TRY
	BEGIN CATCH
	    SET @end_time = GETDATE();
		-- Log error
		INSERT INTO dbo.dwh_load_log (layer, table_name, rows_loaded, start_time, end_time, status, error_message)
        VALUES ('bronze', @current_table, 0, @start_time, @end_time, 'ERROR', ERROR_MESSAGE());

		PRINT '=========================================='
		PRINT 'ERROR OCCURED DURING LOADING BRONZE LAYER'
		PRINT 'Error Message: ' + ERROR_MESSAGE();
		PRINT 'Error Number: ' + CAST (ERROR_NUMBER() AS NVARCHAR);
		PRINT 'Error State: ' + CAST (ERROR_STATE() AS NVARCHAR);
		PRINT '==========================================';
		THROW;
	END CATCH
END
GO