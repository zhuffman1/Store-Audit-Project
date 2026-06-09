import pandas as pd
import sqlite3
import os

# 1. Connect to local SQLite database
conn = sqlite3.connect('superstore.db')

# 2. Define the single Excel file name
excel_file = 'Sample-Superstore.xlsx'

print("Populating database from Excel sheets...")
print("-" * 50)

# Make sure the file exists in the folder
if os.path.exists(excel_file):
    # Map the exact Excel Sheet tab names to the SQL table names
    sheet_mapping = {
        'Orders': 'orders',
        'Returns': 'returns',
        'People': 'people'
    }
    
    for sheet_name, table_name in sheet_mapping.items():
        try:
            # Read the specific sheet tab
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            # Clean column headers to lowercase and replace spaces/hyphens/slashes with underscores
            df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('-', '_').str.replace('/', '_')
            
            # Save into SQLite database
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            print(f"-> Successfully loaded {len(df)} rows from sheet '{sheet_name}' into table '{table_name}'")
        except Exception as sheet_error:
            print(f"ERROR: Could not read sheet '{sheet_name}'. Check tab name spelling. Details: {sheet_error}")
else:
    print(f"ERROR: Could not find the file '{excel_file}' in this folder.")
    print("Please make sure your Excel file is named exactly 'Sample-Superstore.xlsx' and sits in this directory.")

print("=" * 50)

# 3. Read and execute your standalone audit_project.sql file
if os.path.exists('audit_project.sql'):
    with open('audit_project.sql', 'r') as f:
        sql_script = f.read()

    # Split the script into individual commands by semicolon
    queries = sql_script.split(';')

    print("\nExecuting SQL audit queries...")
    print("=" * 50)

    select_counter = 1
    for query in queries:
        clean_query = query.strip()
        
        if not clean_query:
            continue
            
        try:
            # If it's a structural command (DROP or CREATE), process it silently
            if clean_query.upper().startswith("DROP") or clean_query.upper().startswith("CREATE"):
                conn.execute(clean_query)
            else:
                # If it's an analysis query (SELECT or WITH), run it and print results
                print(f"\n[OUTPUT FROM SELECT QUERY #{select_counter}]")
                print("-" * 45)
                df = pd.read_sql_query(clean_query, conn)
                print(df.to_string(index=False))
                print("-" * 45)
                select_counter += 1
                
        except Exception as e:
            print(f"Error executing statement query block: {e}")
else:
    print("ERROR: Could not find 'audit_project.sql' file to run queries.")

# Save changes and close connection
conn.commit()
conn.close()
print("\nExecution complete.")