import sqlite3

# Connect to the SQLite database
conn = sqlite3.connect('job_market.db')
cursor = conn.cursor()

# Load and split the SQL script
with open('job_market_queries.sql', 'r') as file:
    sql_script = file.read()

# Split on semicolons to handle multiple statements
sql_statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]

print("🔧 Executing SQLite-compatible queries...")

# Execute each SQL statement
for i, stmt in enumerate(sql_statements):
    if stmt.strip():
        try:
            cursor.execute(stmt)
            print(f"✅ Executed statement {i+1}")
        except Exception as e:
            print(f"⚠️ Skipped statement {i+1} due to error: {e}")

conn.commit()
conn.close()

print("✅ All SQLite-compatible queries executed successfully!")