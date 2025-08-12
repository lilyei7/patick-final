import sqlite3

conn = sqlite3.connect('hoteles_completos.db')
cursor = conn.cursor()

print("=== TABLAS EN BASE DE DATOS ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tablas = cursor.fetchall()

if tablas:
    for tabla in tablas:
        print(f"Tabla: {tabla[0]}")
        cursor.execute(f"PRAGMA table_info({tabla[0]})")
        columnas = cursor.fetchall()
        for col in columnas:
            print(f"  - {col[1]} ({col[2]})")
        print()
else:
    print("No hay tablas en la base de datos")

conn.close()
