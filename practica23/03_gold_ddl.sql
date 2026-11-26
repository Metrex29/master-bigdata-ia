-- Resultado esperado: 5 tablas en el esquema gold
-- ============================================================
-- 3.1  DDL del star schema
-- ============================================================
CREATE SCHEMA gold;
GO

-- Dimensión de fecha (surrogate key con significado: YYYYMMDD)
CREATE TABLE gold.Dim_Date (
    DateKey        int         NOT NULL,
    FullDate       date        NOT NULL,
    Year           smallint    NOT NULL,
    Quarter        smallint    NOT NULL,
    QuarterName    varchar(2)  NOT NULL,
    Month          smallint    NOT NULL,
    MonthName      varchar(20) NOT NULL,
    YearMonth      varchar(7)  NOT NULL,
    Day            smallint    NOT NULL,
    DayOfWeek      smallint    NOT NULL,
    DayName        varchar(20) NOT NULL,
    IsWeekend      bit         NOT NULL
);

-- Dimensión de producto  →  SCD tipo 1 (sobrescribe)
CREATE TABLE gold.Dim_Product (
    Product_SK     bigint       NOT NULL,   -- surrogate key
    ProductCode    varchar(10)  NOT NULL,   -- natural key
    ProductName    varchar(100) NOT NULL,
    Subcategory    varchar(50)  NOT NULL,
    Category       varchar(50)  NOT NULL,
    Brand          varchar(50)  NOT NULL,
    ListPrice      decimal(10,2) NULL,
    RecUpdatedDate datetime2(6) NOT NULL    -- audit attribute
);

-- Dimensión de cliente  →  SCD tipo 2 (versiona el histórico)
CREATE TABLE gold.Dim_Customer (
    Customer_SK    bigint       NOT NULL,
    CustomerCode   varchar(10)  NOT NULL,
    FullName       varchar(100) NOT NULL,
    City           varchar(50)  NOT NULL,   -- atributo con seguimiento histórico
    Country        varchar(50)  NOT NULL,
    Segment        varchar(30)  NOT NULL,
    Email          varchar(100) NOT NULL,   -- atributo SCD tipo 1
    RecStartDate   date         NOT NULL,   -- historical tracking attributes
    RecEndDate     date         NOT NULL,
    RecIsCurrent   bit          NOT NULL,
    RecUpdatedDate datetime2(6) NOT NULL
);

-- Dimensión de tienda  →  SCD tipo 1
CREATE TABLE gold.Dim_Store (
    Store_SK       bigint       NOT NULL,
    StoreCode      varchar(10)  NOT NULL,
    StoreName      varchar(100) NOT NULL,
    City           varchar(50)  NOT NULL,
    Region         varchar(50)  NOT NULL,
    Channel        varchar(20)  NOT NULL,
    RecUpdatedDate datetime2(6) NOT NULL
);

-- Tabla de hechos  →  grain: UNA FILA POR LÍNEA DE PEDIDO
CREATE TABLE gold.Fact_Sales (
-- dimension keys
    OrderDateKey   int     NOT NULL,        -- role-playing dimension
    ShipDateKey    int     NOT NULL,        -- role-playing dimension
    Product_SK     bigint  NOT NULL,
    Customer_SK    bigint  NOT NULL,
    Store_SK       bigint  NOT NULL,
-- attributes (degenerate dimension)
    OrderNumber    varchar(20) NOT NULL,
    OrderLine      varchar(10) NOT NULL,
-- measures
    Quantity       int           NOT NULL,
    UnitPrice      decimal(10,2) NOT NULL,
    GrossAmount    decimal(12,2) NOT NULL,
    DiscountAmount decimal(10,2) NOT NULL,
    NetAmount      decimal(12,2) NOT NULL,
-- audit
    RecLoadedDate  datetime2(6)  NOT NULL
);
GO

SELECT s.name AS Esquema, t.name AS Tabla
FROM sys.tables t
JOIN sys.schemas s ON s.schema_id = t.schema_id
WHERE s.name = 'gold'
ORDER BY t.name;
