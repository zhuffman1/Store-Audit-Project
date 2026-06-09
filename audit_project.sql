SELECT 
    ROUND(SUM(sales), 2) AS gross_sales,
    ROUND(SUM(profit), 2) AS net_profit,
    ROUND((SUM(profit) / SUM(sales)) * 100, 2) AS profit_margin_percentage
FROM 
    orders;

SELECT 
    o.sub_category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT r.order_id) AS returned_orders,
    ROUND((COUNT(DISTINCT r.order_id) * 100.0 / COUNT(DISTINCT o.order_id)), 2) AS return_rate_percentage,
    ROUND(SUM(CASE WHEN r.returned = 'Yes' THEN o.sales ELSE 0 END), 2) AS lost_revenue
FROM 
    orders o
LEFT JOIN 
    returns r ON o.order_id = r.order_id
GROUP BY 
    o.sub_category
ORDER BY 
    lost_revenue DESC;

SELECT 
    p.person AS regional_manager,
    p.region,
    ROUND(SUM(o.sales), 2) AS total_sales,
    ROUND(SUM(o.profit), 2) AS total_profit,
    ROUND((SUM(o.profit) / SUM(o.sales)) * 100, 2) AS net_margin_percentage
FROM 
    orders o
JOIN 
    people p ON o.region = p.region
GROUP BY 
    p.person, p.region
ORDER BY 
    net_margin_percentage DESC;

WITH discount_audit AS (
    SELECT 
        sub_category,
        discount,
        sales,
        profit,
        CASE 
            WHEN profit < 0 THEN 1 
            ELSE 0 
        END AS is_unprofitable
    FROM 
        orders
)
SELECT 
    sub_category,
    ROUND(AVG(discount) * 100, 1) AS avg_discount_percentage,
    SUM(is_unprofitable) AS unprofitable_line_items,
    ROUND(SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END), 2) AS total_financial_loss
FROM 
    discount_audit
GROUP BY 
    sub_category
HAVING 
    SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END) < 0
ORDER BY 
    total_financial_loss ASC;