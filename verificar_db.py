import sqlite3

try:
    conn = sqlite3.connect('hoteles_hiper_rapido.db')
    cursor = conn.cursor()
    
    # Verificar estructura de la tabla
    cursor.execute("PRAGMA table_info(hoteles)")
    print("Estructura de la tabla hoteles:")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    # Contar registros
    cursor.execute("SELECT COUNT(*) FROM hoteles")
    total = cursor.fetchone()[0]
    print(f"\nTotal de registros: {total}")
    
    # Mostrar un registro de ejemplo
    cursor.execute("SELECT * FROM hoteles LIMIT 1")
    primer_registro = cursor.fetchone()
    print(f"\nPrimer registro: {primer_registro}")
    print(f"Número de columnas en el registro: {len(primer_registro) if primer_registro else 0}")
    
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
