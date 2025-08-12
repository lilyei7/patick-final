# -*- coding: utf-8 -*-
import os
import sqlite3
import glob

def crear_tabla_fotos_si_no_existe(db_path="hoteles_hiper_rapido.db"):
    """
    Crea la tabla fotos si no existe en la base de datos
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Verificar si existe la tabla de fotos
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='fotos';")
        tabla_existe = cursor.fetchone()
        
        if not tabla_existe:
            print("🔧 Creando tabla 'fotos'...")
            cursor.execute("""
                CREATE TABLE fotos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    ruta_foto TEXT,
                    nombre_archivo TEXT,
                    fecha_agregado DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (hotel_id) REFERENCES hoteles (id)
                )
            """)
            conn.commit()
            print("✅ Tabla 'fotos' creada exitosamente")
        else:
            print("✅ Tabla 'fotos' ya existe")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creando tabla fotos: {e}")
        return False

def detectar_carpeta_hotel(hotel_id):
    """
    Detecta la carpeta correspondiente al hotel basándose en patrones conocidos
    """
    # Las carpetas están en imagenes_hiper
    directorio_imagenes = os.path.join(os.getcwd(), "imagenes_hiper")
    
    if not os.path.exists(directorio_imagenes):
        print(f"❌ No existe el directorio: {directorio_imagenes}")
        return None
    
    print(f"🔍 Buscando en: {directorio_imagenes}")
    
    # Mapeo específico basado en la estructura vista
    mapeo_carpetas = {
        1: "hotel_1_Ofertas_en_Hotel_MX_más_c",
        2: "hotel_2_Ofertas_en_Hotel_Mio_Vall", 
        3: "hotel_3_Ofertas_en_Hacienda_Uayam",
        4: "hotel_4_Ofertas_en_Hotel_Matilda_",
        5: "hotel_5_Ofertas_en_Hotel_San_Fran",
        6: "hotel_6_Ofertas_en_Barceló_Maya_P",
        7: "hotel_7_Ofertas_en_Historico_Cent",
        8: "hotel_8_Ofertas_en_Hotel_Zentik_P",
        9: "hotel_9_Ofertas_en_el_Hotel_Front",
        10: "hotel_10_Ofertas_en_Hotel_Shibari_",
    }
    
    # Primero intentar con el mapeo específico
    if hotel_id in mapeo_carpetas:
        carpeta_esperada = mapeo_carpetas[hotel_id]
        ruta_carpeta = os.path.join(directorio_imagenes, carpeta_esperada)
        if os.path.exists(ruta_carpeta):
            print(f"✅ Carpeta encontrada por mapeo: {carpeta_esperada}")
            return ruta_carpeta
    
    # Si no está en el mapeo, buscar por patrones en imagenes_hiper
    import glob
    patrones = [
        os.path.join(directorio_imagenes, f"hotel_{hotel_id}_*"),
        os.path.join(directorio_imagenes, f"*hotel_{hotel_id}*"),
        os.path.join(directorio_imagenes, f"hotel{hotel_id}_*"),
    ]
    
    for patron in patrones:
        carpetas = glob.glob(patron)
        if carpetas:
            carpeta = carpetas[0]
            if os.path.isdir(carpeta):
                print(f"✅ Carpeta encontrada por patrón: {os.path.basename(carpeta)}")
                return carpeta
    
    # Búsqueda manual como último recurso
    print("🔍 Búsqueda manual de carpetas...")
    for item in os.listdir(directorio_imagenes):
        ruta_item = os.path.join(directorio_imagenes, item)
        if os.path.isdir(ruta_item) and "hotel" in item.lower():
            # Extraer número del hotel de la carpeta
            import re
            match = re.search(r'hotel[_\s]*(\d+)', item.lower())
            if match and int(match.group(1)) == hotel_id:
                print(f"✅ Carpeta encontrada manualmente: {item}")
                return ruta_item
    
    print(f"❌ No se encontró carpeta para hotel ID {hotel_id}")
    return None

def obtener_fotos_hotel(hotel_id, db_path="hoteles_hiper_rapido.db"):
    """
    Obtiene las rutas de las fotos asociadas al hotel desde la base de datos.
    Funciona con la estructura real de carpetas y base de datos.
    """
    print(f"📸 Obteniendo fotos para hotel ID {hotel_id}...")
    
    # Crear tabla si no existe
    crear_tabla_fotos_si_no_existe(db_path)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Buscar fotos existentes en la base de datos
        cursor.execute("SELECT ruta_foto FROM fotos WHERE hotel_id = ?", (hotel_id,))
        fotos_db = cursor.fetchall()
        
        rutas_fotos = []
        
        if fotos_db:
            print(f"💾 Encontradas {len(fotos_db)} fotos en la base de datos")
            for foto in fotos_db:
                ruta_foto = foto[0]
                # Asegurar ruta absoluta
                if not os.path.isabs(ruta_foto):
                    ruta_foto = os.path.abspath(ruta_foto)
                
                if os.path.exists(ruta_foto):
                    rutas_fotos.append(ruta_foto)
                    print(f"  ✅ {os.path.basename(ruta_foto)}")
                else:
                    print(f"  ❌ No encontrada: {os.path.basename(ruta_foto)}")
        
        # Si no hay fotos en BD o las rutas no existen, buscar en carpetas
        if not rutas_fotos:
            print("🔍 Buscando fotos en estructura de carpetas...")
            
            carpeta_hotel = detectar_carpeta_hotel(hotel_id)
            
            if carpeta_hotel:
                ruta_carpeta = os.path.abspath(carpeta_hotel)
                print(f"📂 Explorando: {ruta_carpeta}")
                
                # Extensiones de imagen soportadas
                extensiones_imagen = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
                
                # Buscar archivos de imagen
                for archivo in os.listdir(ruta_carpeta):
                    if any(archivo.lower().endswith(ext) for ext in extensiones_imagen):
                        ruta_completa = os.path.join(ruta_carpeta, archivo)
                        rutas_fotos.append(ruta_completa)
                        print(f"  📷 {archivo}")
                
                # Guardar fotos encontradas en la base de datos
                if rutas_fotos:
                    print(f"💾 Guardando {len(rutas_fotos)} fotos en BD...")
                    for ruta_foto in rutas_fotos:
                        try:
                            cursor.execute("""
                                INSERT OR IGNORE INTO fotos (hotel_id, ruta_foto, nombre_archivo) 
                                VALUES (?, ?, ?)
                            """, (hotel_id, ruta_foto, os.path.basename(ruta_foto)))
                        except Exception as e:
                            print(f"⚠️ Error guardando {os.path.basename(ruta_foto)}: {e}")
                    
                    conn.commit()
                    print("✅ Fotos guardadas en base de datos")
            else:
                print(f"❌ No se encontró carpeta para hotel ID {hotel_id}")
        
        conn.close()
        
        # Limitar fotos para evitar problemas
        if len(rutas_fotos) > 10:
            print(f"✂️ Limitando de {len(rutas_fotos)} a 10 fotos")
            rutas_fotos = rutas_fotos[:10]
        
        if rutas_fotos:
            print(f"🎉 {len(rutas_fotos)} fotos listas para subir:")
            for i, foto in enumerate(rutas_fotos, 1):
                print(f"  {i}. {os.path.basename(foto)}")
        else:
            print("❌ No se encontraron fotos para este hotel")
        
        return rutas_fotos
                
    except Exception as e:
        print(f"❌ Error crítico obteniendo fotos: {e}")
        return []

# Prueba de la función
if __name__ == "__main__":
    print("🧪 Probando función obtener_fotos_hotel...")
    print("=" * 50)
    
    # Probar con hotel ID 1
    fotos = obtener_fotos_hotel(1)
    
    print("\n" + "=" * 50)
    print(f"✅ Resultado: {len(fotos)} fotos encontradas")
    
    if fotos:
        print("\n📋 Lista de fotos:")
        for i, foto in enumerate(fotos, 1):
            print(f"{i:2d}. {foto}")
    
    print("\n🔄 Probando también con hotel ID 2...")
    fotos2 = obtener_fotos_hotel(2)
    print(f"✅ Hotel 2: {len(fotos2)} fotos encontradas")
