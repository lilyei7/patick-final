import sqlite3

# Verificar datos en la base de datos
conn = sqlite3.connect('hoteles_hiper_rapido.db')
cursor = conn.cursor()

# Contar hoteles con datos completos
cursor.execute('SELECT COUNT(*) FROM hoteles WHERE total_imagenes > 0 AND total_amenidades > 0')
count = cursor.fetchone()[0]
print(f'Hoteles con datos completos: {count}')

# Obtener último hotel procesado
cursor.execute('SELECT nombre, total_imagenes, total_amenidades, direccion FROM hoteles WHERE total_imagenes > 0 ORDER BY fecha_procesado DESC LIMIT 1')
result = cursor.fetchone()

if result:
    print(f'Último hotel: {result[0]}')
    print(f'Imágenes: {result[1]}')
    print(f'Amenidades: {result[2]}')
    print(f'Dirección: {result[3][:50]}...')
else:
    print('No hay hoteles con datos completos')

conn.close()
