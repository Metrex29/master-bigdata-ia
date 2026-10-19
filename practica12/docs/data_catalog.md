# Catálogo de Datos - Capa Gold

## `gold.dim_customers`
Dimensión que unifica los datos de los clientes desde el CRM y el ERP.

| Columna | Tipo | Descripción | Ejemplo | Origen |
| --- | --- | --- | --- | --- |
| customer_key | INT | Clave subrogada única del DWH | 1 | - |
| customer_id | INT | ID numérico original | 29466 | crm_cust_info |
| customer_number | NVARCHAR | Código alfanumérico | AW00029466 | crm_cust_info |
| first_name | NVARCHAR | Nombre del cliente | Lance | crm_cust_info |
| last_name | NVARCHAR | Apellido del cliente | Jimenez | crm_cust_info |
| country | NVARCHAR | País de residencia estandarizado | United States | erp_loc_a101 |
| marital_status | NVARCHAR | Estado civil (Married, Single, n/a) | Married | crm_cust_info |
| gender | NVARCHAR | Género (prioridad CRM, backup ERP) | Male | crm_cust_info / erp_cust_az12 |
| birthdate | DATE | Fecha de nacimiento | 1980-05-20 | erp_cust_az12 |
| create_date | DATE | Fecha de alta en el sistema original | 2026-01-27 | crm_cust_info |

## `gold.dim_products`
Dimensión con la versión vigente de todos los productos del catálogo.

| Columna | Tipo | Descripción | Ejemplo | Origen |
| --- | --- | --- | --- | --- |
| product_key | INT | Clave subrogada única del DWH | 1 | - |
| product_id | INT | ID numérico original | 98 | crm_prd_info |
| product_number | NVARCHAR | Código de producto (sin prefijo categoría) | FR-R92B-58 | crm_prd_info |
| product_name | NVARCHAR | Nombre del producto | HL Road Frame - Black, 58 | crm_prd_info |
| category_id | NVARCHAR | Código de categoría extraído de la clave | CO_RF | crm_prd_info |
| category | NVARCHAR | Familia principal del producto | Components | erp_px_cat_g1v2 |
| subcategory | NVARCHAR | Subfamilia del producto | Road Frames | erp_px_cat_g1v2 |
| maintenance | NVARCHAR | Indicador de si requiere mantenimiento | No | erp_px_cat_g1v2 |
| cost | INT | Coste unitario del producto | 1059 | crm_prd_info |
| product_line | NVARCHAR | Línea de producto descriptiva | Road | crm_prd_info |
| start_date | DATE | Fecha de inicio de vigencia de la versión | 2011-07-01 | crm_prd_info |

## `gold.fact_sales`
Tabla de hechos central con el detalle de las líneas de pedido.

| Columna | Tipo | Descripción | Ejemplo | Origen |
| --- | --- | --- | --- | --- |
| order_number | NVARCHAR | Número de pedido | SO45080 | crm_sales_details |
| product_key | INT | Clave subrogada (FK a dim_products) | 25 | crm_sales_details |
| customer_key | INT | Clave subrogada (FK a dim_customers) | 1200 | crm_sales_details |
| order_date | DATE | Fecha de realización del pedido | 2011-12-30 | crm_sales_details |
| shipping_date | DATE | Fecha de envío del pedido | 2012-01-06 | crm_sales_details |
| due_date | DATE | Fecha de vencimiento esperada | 2012-01-11 | crm_sales_details |
| sales_amount | INT | Importe total validado (cantidad × precio) | 1059 | crm_sales_details |
| quantity | INT | Unidades vendidas | 1 | crm_sales_details |
| price | INT | Precio unitario derivado | 1059 | crm_sales_details |