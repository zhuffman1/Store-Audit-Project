import pandas as pd
import sqlite3

conn = sqlite3.connect('superstore.db')
cursor = conn.cursor()

print("Loading Sample-Superstore.xlsx into database...")
for sheet in ['Orders', 'Returns', 'People']:
    df = pd.read_excel('Sample-Superstore.xlsx', sheet_name=sheet)
    df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('-', '_')
    df.to_sql(sheet.lower(), conn, if_exists='replace', index=False)

print("Database populated successfully!\n" + "="*50 + "\n")

queries = [
    # Query 1: P&L Summary
    """
    SELECT 
        ROUND(SUM(sales), 2) AS gross_sales,
        ROUND(SUM(profit), 2) AS net_profit,
        ROUND((SUM(profit) / SUM(sales)) * 100, 2) AS profit_margin_percentage
    FROM 
        orders;
    """,
    
    # Query 2: Product Returns Audit
    """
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
    """,
    
    # Query 3: Regional Manager Performance
    """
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
    """,
    
    # Query 4: High-Risk Discounting Audit
    """
    WITH discount_audit AS (
        SELECT 
            sub_category,
            discount,
            sales,
            profit,
            CASE WHEN profit < 0 THEN 1 ELSE 0 END AS is_unprofitable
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
    """
]

titles = [
    "QUERY 1: EXECUTIVE PROFIT & LOSS SUMMARY",
    "QUERY 2: RETURN RATE & LOST REVENUE BY SUB-CATEGORY",
    "QUERY 3: REGIONAL MANAGER PERFORMANCE AUDIT",
    "QUERY 4: UNPROFITABLE DISCOUNTING AUDIT"
]

for title, sql in zip(titles, queries):
    print(title)
    print("-" * len(title))
    output_df = pd.read_sql_query(sql, conn)
    print(output_df.to_string(index=False))
    print("\n" + "="*50 + "\n")

conn.close()