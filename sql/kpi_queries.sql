-- SmartMart KPI queries.
-- Every block starts with `-- name: <key>`; src/kpis.py splits on that marker.

-- name: kpi_overview
SELECT
    ROUND(SUM(Line_Revenue), 2)                              AS Revenue,
    ROUND(SUM(Line_Profit), 2)                               AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)           AS Margin_Rate,
    COUNT(DISTINCT Order_ID)                                 AS Orders,
    COUNT(*)                                                 AS Lines,
    SUM(Quantity)                                            AS Units,
    ROUND(SUM(Line_Revenue) / COUNT(DISTINCT Order_ID), 2)   AS Avg_Order_Value,
    ROUND(AVG(Discount), 4)                                  AS Avg_Discount
FROM sales;

-- name: monthly_trend
SELECT Year_Month, Orders, Lines, Units, Revenue, Profit, Margin_Rate
FROM monthly_sales
ORDER BY Year_Month;

-- name: yearly_summary
SELECT
    Sale_Year                                                 AS Year,
    COUNT(DISTINCT Order_ID)                                  AS Orders,
    SUM(Quantity)                                             AS Units,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales_enriched
GROUP BY Sale_Year
ORDER BY Sale_Year;

-- name: category_performance
SELECT
    Category,
    COUNT(DISTINCT Order_ID)                                  AS Orders,
    SUM(Quantity)                                             AS Units,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales_enriched
GROUP BY Category
ORDER BY Revenue DESC;

-- name: subcategory_performance
SELECT
    Category,
    Sub_Category,
    COUNT(DISTINCT Order_ID)                                  AS Orders,
    SUM(Quantity)                                             AS Units,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales_enriched
GROUP BY Category, Sub_Category
ORDER BY Revenue DESC;

-- name: top_products
SELECT Product_Name, Category, Sub_Category, Units, Orders, Revenue, Profit, Margin_Rate
FROM product_performance
ORDER BY Revenue DESC
LIMIT 10;

-- name: loss_making_products
SELECT Product_Name, Category, Units, Revenue, Profit, Margin_Rate
FROM product_performance
WHERE Profit < 0
ORDER BY Profit ASC
LIMIT 10;

-- name: region_performance
SELECT
    Region,
    COUNT(DISTINCT Order_ID)                                  AS Orders,
    SUM(Quantity)                                             AS Units,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales_enriched
GROUP BY Region
ORDER BY Revenue DESC;

-- name: state_performance
SELECT Region, State, Orders, Lines, Revenue, Profit, Margin_Rate
FROM regional_performance
ORDER BY Revenue DESC;

-- name: segment_performance
SELECT
    Segment,
    COUNT(DISTINCT Order_ID)                                  AS Orders,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales_enriched
GROUP BY Segment
ORDER BY Revenue DESC;

-- name: ship_mode_performance
SELECT
    Ship_Mode,
    COUNT(DISTINCT Order_ID)                                             AS Orders,
    ROUND(AVG(julianday(Ship_Date) - julianday(Sale_Date)), 1)           AS Avg_Ship_Days,
    ROUND(SUM(Line_Revenue), 2)                                          AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                           AS Profit
FROM sales_enriched
GROUP BY Ship_Mode
ORDER BY Revenue DESC;

-- name: discount_impact
SELECT
    CASE
        WHEN Discount = 0      THEN '0%'
        WHEN Discount <= 0.10  THEN '1-10%'
        WHEN Discount <= 0.20  THEN '11-20%'
        WHEN Discount <= 0.30  THEN '21-30%'
        WHEN Discount <= 0.50  THEN '31-50%'
        ELSE '51%+'
    END                                                       AS Discount_Band,
    COUNT(*)                                                  AS Lines,
    ROUND(SUM(Line_Revenue), 2)                               AS Revenue,
    ROUND(SUM(Line_Profit), 2)                                AS Profit,
    ROUND(SUM(Line_Profit) / SUM(Line_Revenue), 4)            AS Margin_Rate
FROM sales
GROUP BY Discount_Band
ORDER BY MIN(Discount);

-- name: new_vs_repeat_by_year
WITH first_order AS (
    SELECT Customer_ID, MIN(Sale_Date) AS First_Order
    FROM sales
    GROUP BY Customer_ID
)
SELECT
    strftime('%Y', s.Sale_Date)                               AS Year,
    CASE
        WHEN strftime('%Y-%m', s.Sale_Date) = strftime('%Y-%m', f.First_Order)
        THEN 'New' ELSE 'Repeat'
    END                                                       AS Customer_Type,
    COUNT(DISTINCT s.Order_ID)                                AS Orders,
    ROUND(SUM(s.Line_Revenue), 2)                             AS Revenue
FROM sales AS s
JOIN first_order AS f ON f.Customer_ID = s.Customer_ID
GROUP BY Year, Customer_Type
ORDER BY Year, Customer_Type;

-- name: repeat_rate
SELECT
    COUNT(*)                                                  AS Customers,
    SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END)               AS Repeat_Customers,
    ROUND(1.0 * SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 4) AS Repeat_Rate
FROM customer_summary;

-- name: top_customers
SELECT Customer_Name, Segment, Region, Orders, Revenue, Profit
FROM customer_summary
ORDER BY Revenue DESC
LIMIT 10;