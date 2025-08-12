import sqlite3

conn = sqlite3.connect('hoteles_completos.db')
cursor = conn.cursor()

print("=== VERIFICACIÓN DE BASE DE DATOS ===")

# Total de amenidades
cursor.execute('SELECT COUNT(*) FROM amenidades')
total_amenidades = cursor.fetchone()[0]
print(f"Total amenidades en BD: {total_amenidades}")

# Total de hoteles
cursor.execute('SELECT COUNT(*) FROM hoteles')
total_hoteles = cursor.fetchone()[0]
print(f"Total hoteles en BD: {total_hoteles}")

# Últimos hoteles
cursor.execute('SELECT id, nombre, amenidades_count, total_imagenes, direccion FROM hoteles ORDER BY id DESC LIMIT 5')
print("\nÚltimos hoteles:")
for row in cursor.fetchall():
    print(f"  ID: {row[0]}, Nombre: {row[1][:50]}..., Amenidades: {row[2]}, Imágenes: {row[3]}")
    print(f"    Dirección: {row[4]}")

# Ver algunas amenidades de ejemplo
if total_amenidades > 0:
    print("\nAmenidades de ejemplo:")
    cursor.execute('SELECT hotel_id, amenidad FROM amenidades LIMIT 10')
    for row in cursor.fetchall():
        print(f"  Hotel {row[0]}: {row[1]}")

# Ver imágenes
cursor.execute('SELECT COUNT(*) FROM imagenes')
total_imagenes = cursor.fetchone()[0]
print(f"\nTotal imágenes en BD: {total_imagenes}")

conn.close()
print("\n=== FIN VERIFICACIÓN ===")
