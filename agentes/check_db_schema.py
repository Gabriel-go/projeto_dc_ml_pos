import sqlite3

DB_PATH = "e:/pos/agentes/agentes/src/data/imoveis.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=== TABELAS EXISTENTES ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    print(f"- {table[0]}")

print("\n=== SCHEMA COMPLETO ===\n")
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
schemas = cursor.fetchall()
for schema in schemas:
    if schema[0]:
        print(schema[0])
        print()

conn.close()
