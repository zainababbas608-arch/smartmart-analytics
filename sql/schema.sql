-- SmartMart Retail Analytics — SQLite schema.
-- Grain: one row per order line in `sales`.

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS customer_summary;
DROP VIEW IF EXISTS regional_performance;
DROP VIEW IF EXISTS product_performance;
DROP VIEW IF EXISTS monthly_sales;
DROP VIEW IF EXISTS sales_enriched;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    Customer_ID   TEXT PRIMARY KEY,
    Customer_Name TEXT NOT NULL,
    Segment       TEXT NOT NULL,
    City          TEXT NOT NULL,
    State         TEXT NOT NULL,
    Region        TEXT NOT NULL
);

CREATE TABLE products (
    Product_ID   TEXT PRIMARY KEY,
    Product_Name TEXT NOT NULL,
    Category     TEXT NOT NULL,
    Sub_Category TEXT NOT NULL
);

CREATE TABLE sales (
    Sale_Line_ID TEXT PRIMARY KEY,
    Order_ID     TEXT NOT NULL,
    Sale_Date    DATE NOT NULL,
    Ship_Date    DATE NOT NULL,
    Ship_Mode    TEXT NOT NULL,
    Customer_ID  TEXT NOT NULL REFERENCES customers (Customer_ID),
    Product_ID   TEXT NOT NULL REFERENCES products (Product_ID),
    Quantity     INTEGER NOT NULL CHECK (Quantity > 0),
    Discount     REAL NOT NULL CHECK (Discount BETWEEN 0 AND 1),
    Line_Revenue REAL NOT NULL,
    Line_Cost    REAL NOT NULL,
    Line_Profit  REAL NOT NULL
);

CREATE INDEX idx_sales_date     ON sales (Sale_Date);
CREATE INDEX idx_sales_order    ON sales (Order_ID);
CREATE INDEX idx_sales_customer ON sales (Customer_ID);
CREATE INDEX idx_sales_product  ON sales (Product_ID);
CREATE INDEX idx_customers_region ON customers (Region);
CREATE INDEX idx_products_category ON products (Category);

-- Order-line detail with every dimension attached.
CREATE VIEW sales_enriched AS
SELECT
    s.Sale_Line_ID,
    s.Order_ID,
    s.Sale_Date,
    CAST(strftime('%Y', s.Sale_Date) AS INTEGER) AS Sale_Year,
    CAST(strftime('%m', s.Sale_Date) AS INTEGER) AS Sale_Month,
    strftime('%Y-%m', s.Sale_Date)              AS Year_Month,
    s.Ship_Date,
    s.Ship_Mode,
    s.Customer_ID,
    c.Customer_Name,
    c.Segment,
    c.City,
    c.State,
    c.Region,
    s.Product_ID,
    p.Product_Name,
    p.Category,
    p.Sub_Category,
    s.Quantity,
    s.Discount,
    s.Line_Revenue,
    s.Line_Cost,
    s.Line_Profit,
    CASE WHEN s.Line_Revenue > 0
         THEN s.Line_Profit / s.Line_Revenue
         ELSE 0 END AS Margin_Rate
FROM sales AS s
JOIN customers AS c ON c.Customer_ID = s.Customer_ID
JOIN products  AS p ON p.Product_ID  = s.Product_ID;

-- Monthly trend.
CREATE VIEW monthly_sales AS
SELECT
    Year_Month,
    COUNT(DISTINCT Order_ID)                    AS Orders,
    COUNT(*)                                    AS Lines,
    SUM(Quantity)                               AS Units,
    ROUND(SUM(Line_Revenue), 2)                 AS Revenue,
    ROUND(SUM(Line_Profit), 2)                  AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4) AS Margin_Rate
FROM sales_enriched
GROUP BY Year_Month
ORDER BY Year_Month;

-- Product performance.
CREATE VIEW product_performance AS
SELECT
    p.Product_ID,
    p.Product_Name,
    p.Category,
    p.Sub_Category,
    SUM(s.Quantity)                                 AS Units,
    COUNT(DISTINCT s.Order_ID)                      AS Orders,
    ROUND(SUM(s.Line_Revenue), 2)                   AS Revenue,
    ROUND(SUM(s.Line_Profit), 2)                    AS Profit,
    ROUND(SUM(s.Line_Profit) / NULLIF(SUM(s.Line_Revenue), 0), 4) AS Margin_Rate
FROM sales AS s
JOIN products AS p ON p.Product_ID = s.Product_ID
GROUP BY p.Product_ID, p.Product_Name, p.Category, p.Sub_Category;

-- Regional / state performance (no store table: location lives on the customer).
CREATE VIEW regional_performance AS
SELECT
    c.Region,
    c.State,
    COUNT(DISTINCT s.Order_ID)                      AS Orders,
    COUNT(*)                                        AS Lines,
    ROUND(SUM(s.Line_Revenue), 2)                   AS Revenue,
    ROUND(SUM(s.Line_Profit), 2)                    AS Profit,
    ROUND(SUM(s.Line_Profit) / NULLIF(SUM(s.Line_Revenue), 0), 4) AS Margin_Rate
FROM sales AS s
JOIN customers AS c ON c.Customer_ID = s.Customer_ID
GROUP BY c.Region, c.State;

-- Customer lifetime view (drives new vs repeat).
CREATE VIEW customer_summary AS
SELECT
    c.Customer_ID,
    c.Customer_Name,
    c.Segment,
    c.Region,
    MIN(s.Sale_Date)                 AS First_Order_Date,
    MAX(s.Sale_Date)                 AS Last_Order_Date,
    COUNT(DISTINCT s.Order_ID)       AS Orders,
    ROUND(SUM(s.Line_Revenue), 2)    AS Revenue,
    ROUND(SUM(s.Line_Profit), 2)     AS Profit
FROM sales AS s
JOIN customers AS c ON c.Customer_ID = s.Customer_ID
GROUP BY c.Customer_ID, c.Customer_Name, c.Segment, c.Region;