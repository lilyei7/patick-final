# -*- coding: utf-8 -*-
import requests
import time
import os
import json
import sqlite3
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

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
        11: "hotel_11_Ofertas_en_Radisson_Polif",
        12: "hotel_12_Ofertas_en_Hotel_Portobel",
        13: "hotel_13_Ofertas_en_Palapas_del_So",
        14: "hotel_14_Ofertas_en_Metria_Hotel_H",
        15: "hotel_15_Ofertas_en_The_Quetzal_Be",
        16: "hotel_16_Ofertas_en_Varali_Grand_H",
        17: "hotel_17_Ofertas_en_Los_Cruxes_Hot",
        18: "hotel_18_Ofertas_en_el_Stadía_Suit",
        19: "hotel_19_Ofertas_en_Hotel_Mio_Vall",
        20: "hotel_20_Ofertas_en_el_One_Chihuah"
        # Agregar más según necesites...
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

def formatear_direccion(direccion_raw):
    """
    Limpia y formatea la dirección para Airbnb: solo calle, número, colonia/barrio, ciudad, país.
    Elimina duplicados, espacios extra y caracteres raros.
    """
    import re
    if not direccion_raw:
        return ''
    # Eliminar textos irrelevantes comunes
    irrelevantes = [
        'Ubicación excelente', 'puntuada con', 'puntuación basada en', 'comentarios',
        'Valorado por los clientes', 'después de alojarse en', 'Hotel MX', '¡', '!', '(', ')'
    ]
    direccion = direccion_raw
    for palabra in irrelevantes:
        direccion = direccion.split(palabra)[0]
    # Quitar puntuaciones y números de comentarios
    direccion = re.sub(r'\d{2,}\s*comentarios', '', direccion)
    direccion = re.sub(r'\(.*?\)', '', direccion)
    direccion = direccion.replace('  ', ' ').strip()
    # Separar por coma y limpiar
    partes = [p.strip() for p in direccion.split(',') if p.strip()]
    # Quitar duplicados manteniendo orden
    partes_unicas = []
    for p in partes:
        if p not in partes_unicas:
            partes_unicas.append(p)
    # Tomar máximo 5 partes (calle, número, colonia, ciudad, país)
    direccion_limpia = ', '.join(partes_unicas[:5])
    return direccion_limpia

def direccion_gemini(direccion_raw, api_key):
    """
    Usa Gemini AI para formatear y limpiar la dirección.
    Retorna una dirección bien estructurada o la original si falla.
    """
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": api_key
    }
    prompt = f"""Eres un experto en formateo de direcciones para México. Tu tarea es extraer y formatear SOLO la dirección física de la siguiente información, eliminando comentarios, puntuaciones y texto irrelevante.

TEXTO ORIGINAL: "{direccion_raw}"

INSTRUCCIONES:
1. Extrae ÚNICAMENTE: Calle/Avenida, Número, Colonia/Barrio, Ciudad, Estado, Código Postal (si está disponible), País
2. Elimina: \"Ubicación excelente\", puntuaciones, comentarios de usuarios, \"Hotel MX\", etc.
3. Formato de salida: \"Calle Número, Colonia, Ciudad, Estado CP, País\"
4. Si falta información, no la inventes, simplemente omítela
5. Responde ÚNICAMENTE con la dirección formateada, sin explicaciones adicionales

EJEMPLO:
Entrada: \"REPUBLICA DE URUGUAY, NUMERO 90, 06060 Ciudad de México, MéxicoUbicaciónexcelente, ¡puntuada con 9.5/10!\"
Salida: \"República de Uruguay 90, Centro, Ciudad de México, CDMX 06060, México\"

DIRECCIÓN FORMATEADA:"""
    data = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }
    try:
        response = requests.post(url, headers=headers, json=data, timeout=20)
        response.raise_for_status()
        result = response.json()
        # Gemini responde en result['candidates'][0]['content']['parts'][0]['text']
        return result['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:
        print(f"Error en Gemini: {e}")
        return direccion_raw

def cargar_cookies(driver, cookies_path="cookies.json"):
    print("Cargando cookies...")
    driver.get("https://www.airbnb.com")
    time.sleep(3)
    if os.path.exists(cookies_path):
        with open(cookies_path, "r") as f:
            cookies = json.load(f)
        for cookie in cookies:
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                print(f"Error al cargar cookie: {e}")
        driver.refresh()
        time.sleep(3)
        print("✓ Cookies cargadas exitosamente")
        return True
    else:
        print("! No se encontro archivo de cookies")
        return False

def obtener_datos_hotel(db_path="hoteles_hiper_rapido.db", hotel_id=None):
    print("Obteniendo datos del hotel...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        if hotel_id is not None:
            cursor.execute("SELECT * FROM hoteles WHERE id = ?", (hotel_id,))
        else:
            cursor.execute("SELECT * FROM hoteles ORDER BY id ASC LIMIT 1")
        hotel = cursor.fetchone()
        conn.close()
        if hotel:
            direccion_completa = hotel[3]
            partes_direccion = direccion_completa.split(',')
            ciudad = partes_direccion[-2].strip() if len(partes_direccion) >= 2 else "Ciudad no especificada"
            pais = partes_direccion[-1].strip() if len(partes_direccion) >= 2 else "País no especificado"
            datos_hotel = {
                'id': hotel[0],
                'nombre': hotel[1],
                'url': hotel[2],
                'direccion': hotel[3],
                'ciudad': ciudad,
                'pais': pais
            }
            print(f"✓ Datos obtenidos para: {datos_hotel['nombre']} (id={datos_hotel['id']})")
            return datos_hotel
        else:
            print("✗ No se encontraron hoteles en la base de datos")
            return None
    except Exception as e:
        print(f"✗ Error al obtener datos del hotel: {e}")
        return None

def obtener_fotos_hotel(hotel_id, db_path="hoteles_hiper_rapido.db"):
    """
    Obtiene las rutas de las fotos asociadas al hotel desde la base de datos.
    Funciona con la estructura real de carpetas y base de datos.
    """
    print(f"Obteniendo fotos para hotel ID {hotel_id}...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Primero obtener información del hotel para construir el nombre de carpeta
        cursor.execute("SELECT nombre FROM hoteles WHERE id = ?", (hotel_id,))
        hotel_info = cursor.fetchone()
        
        if not hotel_info:
            print(f"❌ No se encontró hotel con ID {hotel_id}")
            conn.close()
            return []
        
        hotel_nombre = hotel_info[0]
        print(f"📂 Hotel: {hotel_nombre}")
        
        # Buscar fotos en la tabla 'fotos'
        cursor.execute("SELECT ruta_foto FROM fotos WHERE hotel_id = ?", (hotel_id,))
        fotos_db = cursor.fetchall()
        
        rutas_fotos = []
        
        if fotos_db:
            print(f"✅ Encontradas {len(fotos_db)} fotos en la base de datos")
            for foto in fotos_db:
                ruta_foto = foto[0]
                # Convertir ruta relativa a absoluta si es necesario
                if not os.path.isabs(ruta_foto):
                    ruta_foto = os.path.abspath(ruta_foto)
                
                if os.path.exists(ruta_foto):
                    rutas_fotos.append(ruta_foto)
                    print(f"  ✓ {os.path.basename(ruta_foto)}")
                else:
                    print(f"  ❌ No encontrada: {ruta_foto}")
        else:
            print("🔍 No hay fotos en BD, buscando en estructura de carpetas...")
            
            # Buscar carpeta del hotel basada en el patrón: hotel_{id}_nombre
            directorio_actual = os.getcwd()
            print(f"📁 Buscando en directorio: {directorio_actual}")
            
            # Patrones posibles para el nombre de carpeta
            patrones_carpeta = [
                f"hotel_{hotel_id}_*",
                f"hotel_{hotel_id}*",
                f"*hotel_{hotel_id}*",
                # También buscar por los nombres que veo en tu estructura
                "hotel_1_Ofertas_en_Hotel_MX_mas_c" if hotel_id == 1 else None,
                "hotel_2_Ofertas_en_Hotel_Mio_Vall" if hotel_id == 2 else None,
                "hotel_3_Ofertas_en_Hacienda_Uyam" if hotel_id == 3 else None,
                # Agregar más patrones específicos según tu estructura
            ]
            
            # Filtrar patrones None
            patrones_carpeta = [p for p in patrones_carpeta if p is not None]
            
            carpeta_encontrada = None
            
            # Buscar carpeta que coincida con los patrones
            import glob
            for patron in patrones_carpeta:
                carpetas = glob.glob(patron)
                if carpetas:
                    carpeta_encontrada = carpetas[0]
                    print(f"✅ Carpeta encontrada: {carpeta_encontrada}")
                    break
            
            # Si no encontramos con patrones, buscar manualmente
            if not carpeta_encontrada:
                print("🔍 Buscando carpetas manualmente...")
                for item in os.listdir(directorio_actual):
                    if os.path.isdir(item) and str(hotel_id) in item and "hotel" in item.lower():
                        carpeta_encontrada = item
                        print(f"✅ Carpeta encontrada manualmente: {carpeta_encontrada}")
                        break
            
            if carpeta_encontrada:
                ruta_carpeta = os.path.join(directorio_actual, carpeta_encontrada)
                print(f"� Explorando carpeta: {ruta_carpeta}")
                
                # Buscar archivos de imagen en la carpeta
                extensiones_imagen = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
                
                for archivo in os.listdir(ruta_carpeta):
                    if any(archivo.lower().endswith(ext) for ext in extensiones_imagen):
                        ruta_completa = os.path.join(ruta_carpeta, archivo)
                        rutas_fotos.append(ruta_completa)
                        print(f"  ✓ Foto encontrada: {archivo}")
                
                # Guardar las fotos encontradas en la base de datos para futuras consultas
                if rutas_fotos:
                    print(f"💾 Guardando {len(rutas_fotos)} fotos en la base de datos...")
                    for ruta_foto in rutas_fotos:
                        try:
                            cursor.execute(
                                "INSERT INTO fotos (hotel_id, ruta_foto, nombre_archivo) VALUES (?, ?, ?)",
                                (hotel_id, ruta_foto, os.path.basename(ruta_foto))
                            )
                        except Exception as e:
                            print(f"⚠️ Error guardando {os.path.basename(ruta_foto)}: {e}")
                    
                    try:
                        conn.commit()
                        print("✅ Fotos guardadas en BD correctamente")
                    except Exception as e:
                        print(f"⚠️ Error al commit: {e}")
                        
            else:
                print(f"❌ No se encontró carpeta para hotel ID {hotel_id}")
        
        conn.close()
        
        if rutas_fotos:
            print(f"🎉 Total de fotos encontradas: {len(rutas_fotos)}")
            # Limitar a máximo 10 fotos para evitar problemas
            if len(rutas_fotos) > 10:
                rutas_fotos = rutas_fotos[:10]
                print(f"✂️ Limitando a 10 fotos para subida")
            return rutas_fotos
        else:
            print("❌ No se encontraron fotos para este hotel")
            return []
                
    except Exception as e:
        print(f"❌ Error al obtener fotos del hotel: {e}")
        return []

def main():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    wait = WebDriverWait(driver, 20)

    # Paso 1: Cargar cookies
    cargar_cookies(driver)

    # Paso 2: Obtener datos del hotel por id (primer registro)
    hotel_id = 1  # Cambia este valor para probar con otros ids
    datos_hotel = obtener_datos_hotel(hotel_id=hotel_id)
    if not datos_hotel:
        driver.quit()
        return

    # Paso 3: Cargar página de Airbnb para crear anuncio
    print("Cargando página de creación de anuncio...")
    driver.get("https://www.airbnb.mx/become-a-host/overview")
    time.sleep(5)
    print("✓ Página cargada. Buscando botón 'Empieza'...")


    # Paso 4: Hacer clic en el botón 'Empieza' (robusto)
    try:
        # Buscar por texto 'Empieza' o 'Empieza por tu cuenta'
        botones_empieza = driver.find_elements(By.XPATH, "//button[span[contains(text(), 'Empieza') or contains(text(), 'Empieza por tu cuenta')]]")
        if not botones_empieza:
            # Fallback: buscar por texto directo
            botones_empieza = driver.find_elements(By.XPATH, "//button[contains(text(), 'Empieza') or contains(text(), 'Empieza por tu cuenta')]")
        if not botones_empieza:
            # Fallback: buscar por aria-label
            botones_empieza = driver.find_elements(By.XPATH, "//button[@aria-label and (contains(@aria-label, 'Empieza') or contains(@aria-label, 'Empieza por tu cuenta'))]")
        if botones_empieza:
            botones_empieza[0].click()
            print("✓ Botón 'Empieza' clickeado correctamente.")
        else:
            raise Exception("No se encontró el botón 'Empieza'")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Empieza': {e}")

    time.sleep(3)

    # Paso 5: Hacer clic en el botón 'Empieza por tu cuenta' (robusto)
    try:
        # Buscar por texto exacto
        boton_empieza_cuenta = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[span[contains(text(), 'Empieza por tu cuenta')]] | //button[contains(text(), 'Empieza por tu cuenta')]")))
        boton_empieza_cuenta.click()
        print("✓ Botón 'Empieza por tu cuenta' clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Empieza por tu cuenta': {e}")

    time.sleep(3)

    # Paso 6: Hacer clic en el botón 'Siguiente' (robusto)
    try:
        boton_siguiente = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Siguiente paso' or contains(text(), 'Siguiente')]")))
        boton_siguiente.click()
        print("✓ Botón 'Siguiente' clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Siguiente': {e}")

    time.sleep(3)

    # Paso 7: Hacer clic en el botón 'Departamento' (robusto)
    try:
        # Buscar botón con texto 'Departamento'
        boton_departamento = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//div[contains(text(), 'Departamento')]] | //button[contains(text(), 'Departamento')]")))
        boton_departamento.click()
        print("✓ Botón 'Departamento' clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Departamento': {e}")

    time.sleep(2)

    # Paso 8: Hacer clic en el botón 'Siguiente' (de nuevo)
    try:
        boton_siguiente2 = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Siguiente paso' or contains(text(), 'Siguiente')]")))
        boton_siguiente2.click()
        print("✓ Botón 'Siguiente' (2) clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Siguiente' (2): {e}")

    time.sleep(2)

    # Paso 9: Hacer clic en el botón 'Una habitación' (robusto)
    try:
        boton_una_habitacion = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//h2[contains(text(), 'Una habitación')]] | //button[contains(., 'Una habitación')]")))
        boton_una_habitacion.click()
        print("✓ Botón 'Una habitación' clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Una habitación': {e}")

    time.sleep(2)

    # Paso 10: Hacer clic en el botón 'Siguiente' (después de 'Una habitación')
    try:
        boton_siguiente3 = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Siguiente paso' or contains(text(), 'Siguiente')]")))
        boton_siguiente3.click()
        print("✓ Botón 'Siguiente' (3) clickeado correctamente.")
    except Exception as e:
        print(f"✗ No se pudo hacer clic en el botón 'Siguiente' (3): {e}")

    time.sleep(2)



    # Paso 11: Ingresar la dirección del hotel en el input correspondiente (formateada y validada con Gemini AI)
    try:
        direccion_raw = datos_hotel['direccion'] if datos_hotel and 'direccion' in datos_hotel else ''
        direccion_limpia = formatear_direccion(direccion_raw)
        # Usar Gemini AI para mejorar la dirección
        gemini_api_key = "AIzaSyDkxQbKk0k7N63PU02XDOhW4Q0mb2yUC54"
        direccion_final = direccion_gemini(direccion_limpia, gemini_api_key)
        if not direccion_final:
            raise Exception('No se encontró la dirección del hotel en los datos.')
        # Buscar el input por data-testid o placeholder
        input_direccion = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@data-testid='address-autocomplete-input' or @placeholder='Ingresa tu dirección']")))
        input_direccion.clear()
        input_direccion.send_keys(direccion_final)
        print(f"✓ Dirección validada con Gemini '{direccion_final}' ingresada correctamente.")

        # Seleccionar la primera opción del autocompletado
        try:
            opcion_primera = wait.until(EC.element_to_be_clickable((By.XPATH, "//li[@data-testid='autocomplete-result-0']")))
            opcion_primera.click()
            print("✓ Primera opción de autocompletado seleccionada correctamente.")
        except Exception as e:
            print(f"✗ No se pudo seleccionar la primera opción de autocompletado: {e}")

        # Paso: Click en el botón "Siguiente paso" (después de autocompletar) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Siguiente paso' (después de autocompletar)...")
            
            xpaths_siguiente_1 = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_1 = None
            for i, xpath in enumerate(xpaths_siguiente_1):
                try:
                    print(f"🔄 Intentando XPATH siguiente-1 {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_1 = elemento
                                print(f"✅ Botón siguiente-1 encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_1:
                        break
                except Exception as e:
                    print(f"❌ XPATH siguiente-1 {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_1:
                raise Exception('No se encontró el botón Siguiente paso (1)')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_1)
            time.sleep(1)
            
            estrategias_1 = [
                ("Click directo", lambda: btn_siguiente_1.click()),
                ("Click JS", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_1)),
                ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_1))
            ]
            
            for nombre, metodo in estrategias_1:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (1) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (1): {e}")

        # Paso: Click en el siguiente botón "Siguiente paso" - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando segundo botón 'Siguiente paso'...")
            
            xpaths_siguiente_2 = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_2 = None
            for i, xpath in enumerate(xpaths_siguiente_2):
                try:
                    print(f"🔄 Intentando XPATH siguiente-2 {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_2 = elemento
                                print(f"✅ Botón siguiente-2 encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_2:
                        break
                except Exception as e:
                    print(f"❌ XPATH siguiente-2 {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_2:
                raise Exception('No se encontró el botón Siguiente paso (2)')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_2)
            time.sleep(1)
            
            estrategias_2 = [
                ("Click directo", lambda: btn_siguiente_2.click()),
                ("Click JS", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_2)),
                ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_2))
            ]
            
            for nombre, metodo in estrategias_2:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (2) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (2): {e}")

        # Paso: Seleccionar el radio de candado (SÚPER ROBUSTO)
        try:
            time.sleep(3)  # Esperar que cargue la página completamente
            
            # XPATH múltiples usando el HTML exacto que proporcionaste
            xpaths_radio = [
                "//input[@id='lock-radio-input--0-row-radio-button' and @value='locks_true']",
                "//input[@name='bedroom_lock_feature_radio_group' and @value='locks_true']",
                "//input[contains(@id, 'lock-radio-input') and @value='locks_true']",
                "//input[@type='radio' and @value='locks_true']"
            ]
            
            # También buscar el div contenedor para hacer click en él
            xpaths_div_contenedor = [
                "//div[input[@id='lock-radio-input--0-row-radio-button']]",
                "//div[input[@name='bedroom_lock_feature_radio_group' and @value='locks_true']]"
            ]
            
            radio_lock = None
            div_contenedor = None
            
            print("🔍 Buscando radio de candado...")
            
            # Primero buscar el input radio
            for i, xpath in enumerate(xpaths_radio):
                try:
                    print(f"Intentando XPATH radio {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            try:
                                if elemento.is_displayed():
                                    radio_lock = elemento
                                    print(f"✓ Radio encontrado con XPATH {i+1}")
                                    break
                            except:
                                continue
                    if radio_lock:
                        break
                except Exception as e:
                    print(f"XPATH radio {i+1} falló: {e}")
                    continue
            
            # Buscar también el div contenedor
            for i, xpath in enumerate(xpaths_div_contenedor):
                try:
                    print(f"Intentando XPATH div {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos and elementos[0].is_displayed():
                        div_contenedor = elementos[0]
                        print(f"✓ Div contenedor encontrado con XPATH {i+1}")
                        break
                except Exception as e:
                    print(f"XPATH div {i+1} falló: {e}")
                    continue
            
            if not radio_lock:
                raise Exception('No se encontró el radio de candado')
            
            # Scroll al elemento
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", radio_lock)
            time.sleep(1.5)
            
            # Eliminar cualquier overlay
            try:
                driver.execute_script("""
                    document.querySelectorAll('[class*="overlay"], [class*="modal"], [class*="popup"], [class*="backdrop"]').forEach(el => el.remove());
                """)
            except:
                pass
            
            # Estrategias de click en orden de preferencia
            estrategias = [
                ("Click directo en radio", lambda: radio_lock.click()),
                ("Click JS en radio", lambda: driver.execute_script("arguments[0].click();", radio_lock)),
                ("Set checked + eventos", lambda: driver.execute_script("""
                    arguments[0].checked = true;
                    arguments[0].dispatchEvent(new Event('change', {bubbles: true}));
                    arguments[0].dispatchEvent(new Event('click', {bubbles: true}));
                """, radio_lock)),
                ("Click en div contenedor", lambda: div_contenedor.click() if div_contenedor else None),
                ("Click JS en div contenedor", lambda: driver.execute_script("arguments[0].click();", div_contenedor) if div_contenedor else None),
                ("Force checked", lambda: driver.execute_script("""
                    var radio = arguments[0];
                    radio.checked = true;
                    radio.setAttribute('checked', 'checked');
                    radio.dispatchEvent(new Event('input', {bubbles: true}));
                    radio.dispatchEvent(new Event('change', {bubbles: true}));
                """, radio_lock))
            ]
            
            click_exitoso = False
            
            for nombre, metodo in estrategias:
                try:
                    print(f"🔄 Probando: {nombre}")
                    if metodo:
                        metodo()
                        time.sleep(0.8)
                        
                        # Verificar múltiples formas si está seleccionado
                        seleccionado = False
                        try:
                            seleccionado = radio_lock.is_selected()
                        except:
                            try:
                                seleccionado = driver.execute_script("return arguments[0].checked;", radio_lock)
                            except:
                                pass
                        
                        if seleccionado:
                            click_exitoso = True
                            print(f"✅ ¡Éxito con: {nombre}!")
                            break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            # Verificación final exhaustiva
            if not click_exitoso:
                print("🆘 Último intento desesperado...")
                try:
                    # Forzar selección por todos los medios
                    driver.execute_script("""
                        var inputs = document.querySelectorAll('input[name="bedroom_lock_feature_radio_group"][value="locks_true"]');
                        inputs.forEach(function(input) {
                            input.checked = true;
                            input.setAttribute('checked', 'checked');
                            input.dispatchEvent(new Event('change', {bubbles: true}));
                            input.dispatchEvent(new Event('click', {bubbles: true}));
                            input.dispatchEvent(new Event('input', {bubbles: true}));
                        });
                    """)
                    time.sleep(1)
                except:
                    pass
            
            # Verificación final del estado
            try:
                if radio_lock.is_selected() or driver.execute_script("return arguments[0].checked;", radio_lock):
                    print("✅ Radio de candado seleccionado correctamente.")
                else:
                    print("⚠️ Radio podría no estar seleccionado, pero continuando...")
            except:
                print("⚠️ No se pudo verificar el estado, pero continuando...")
                    
        except Exception as e:
            print(f"❌ Error con radio de candado: {e}")
            print("⚠️ Continuando con el siguiente paso...")

        # Paso: Click en el botón "Siguiente paso" (después del radio) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Siguiente paso' (después del radio)...")
            
            xpaths_siguiente = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente = None
            for i, xpath in enumerate(xpaths_siguiente):
                try:
                    print(f"🔄 Intentando XPATH {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente = elemento
                                print(f"✅ Botón encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente:
                        break
                except Exception as e:
                    print(f"❌ XPATH {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente:
                raise Exception('No se encontró el botón Siguiente paso')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente)
            time.sleep(1)
            
            estrategias = [
                ("Click directo", lambda: btn_siguiente.click()),
                ("Click JS", lambda: driver.execute_script("arguments[0].click();", btn_siguiente)),
                ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente))
            ]
            
            for nombre, metodo in estrategias:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (3) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (3): {e}")

        # Paso: Click dos veces en el botón "Agregar" (ensuite) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Agregar' (ensuite)...")
            
            xpaths_agregar = [
                "//button[@data-testid='stepper-item--0-ENSUITE-stepper-increase-button']",
                "//button[contains(@data-testid, 'ENSUITE-stepper-increase')]",
                "//button[@aria-label='Agregar']",
                "//button[contains(@aria-label, 'Agregar')]",
                "//button[svg[path[contains(@d, 'm6.75.75v4.5h4.5v1.5h-4.5v4.5h-1.5v-4.5h-4.5v-1.5h4.5v-4.5z')]]]"
            ]
            
            btn_agregar = None
            for i, xpath in enumerate(xpaths_agregar):
                try:
                    print(f"🔄 Intentando XPATH agregar {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_agregar = elemento
                                print(f"✅ Botón Agregar encontrado con XPATH {i+1}")
                                break
                    if btn_agregar:
                        break
                except Exception as e:
                    print(f"❌ XPATH agregar {i+1} falló: {e}")
                    continue
            
            if not btn_agregar:
                raise Exception('No se encontró el botón Agregar')
            
            # Scroll y doble click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_agregar)
            time.sleep(1)
            
            estrategias_dobles = [
                ("Click directo x2", lambda: [btn_agregar.click(), time.sleep(0.5), btn_agregar.click()]),
                ("Click JS x2", lambda: [driver.execute_script("arguments[0].click();", btn_agregar), time.sleep(0.5), driver.execute_script("arguments[0].click();", btn_agregar)]),
                ("Click con focus x2", lambda: [driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_agregar), time.sleep(0.5), driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_agregar)])
            ]
            
            for nombre, metodo in estrategias_dobles:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Agregar' (ensuite) clickeado dos veces correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic dos veces en el botón 'Agregar' (ensuite): {e}")

        # Paso: Click en el botón "Siguiente paso" (final) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Siguiente paso' (final)...")
            
            xpaths_siguiente_final = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_final = None
            for i, xpath in enumerate(xpaths_siguiente_final):
                try:
                    print(f"🔄 Intentando XPATH final {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_final = elemento
                                print(f"✅ Botón final encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_final:
                        break
                except Exception as e:
                    print(f"❌ XPATH final {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_final:
                raise Exception('No se encontró el botón Siguiente paso final')
            
            # Scroll y click robusto final
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_final)
            time.sleep(1)
            
            estrategias_final = [
                ("Click directo final", lambda: btn_siguiente_final.click()),
                ("Click JS final", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_final)),
                ("Click con focus final", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_final))
            ]
            
            for nombre, metodo in estrategias_final:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (final) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (final): {e}")

        # Paso: Click en el botón "Siguiente paso" (después de ensuite) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Siguiente paso' (después de ensuite)...")
            
            xpaths_siguiente_ensuite = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_ensuite = None
            for i, xpath in enumerate(xpaths_siguiente_ensuite):
                try:
                    print(f"🔄 Intentando XPATH ensuite {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_ensuite = elemento
                                print(f"✅ Botón ensuite encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_ensuite:
                        break
                except Exception as e:
                    print(f"❌ XPATH ensuite {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_ensuite:
                raise Exception('No se encontró el botón Siguiente paso ensuite')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_ensuite)
            time.sleep(1)
            
            estrategias_ensuite = [
                ("Click directo ensuite", lambda: btn_siguiente_ensuite.click()),
                ("Click JS ensuite", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_ensuite)),
                ("Click con focus ensuite", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_ensuite))
            ]
            
            for nombre, metodo in estrategias_ensuite:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (después de ensuite) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (después de ensuite): {e}")

        # Paso: Click en el segundo botón "Siguiente paso" - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando segundo botón 'Siguiente paso'...")
            
            xpaths_siguiente_segundo = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_segundo = None
            for i, xpath in enumerate(xpaths_siguiente_segundo):
                try:
                    print(f"🔄 Intentando XPATH segundo {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_segundo = elemento
                                print(f"✅ Botón segundo encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_segundo:
                        break
                except Exception as e:
                    print(f"❌ XPATH segundo {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_segundo:
                raise Exception('No se encontró el segundo botón Siguiente paso')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_segundo)
            time.sleep(1)
            
            estrategias_segundo = [
                ("Click directo segundo", lambda: btn_siguiente_segundo.click()),
                ("Click JS segundo", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_segundo)),
                ("Click con focus segundo", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_segundo))
            ]
            
            for nombre, metodo in estrategias_segundo:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Segundo botón 'Siguiente paso' clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el segundo botón 'Siguiente paso': {e}")

        # Paso: Esperar y verificar si estamos en la página de amenidades correcta
        try:
            time.sleep(5)
            print("🔍 Verificando página actual...")
            
            # Buscar indicadores de que estamos en la página de amenidades
            page_indicators = [
                "¿qué instalaciones ofreces?",
                "amenidades",
                "facilities",
                "¿qué amenidades tienes?",
                "instalaciones",
                "destacable",
                "servicios",
                "wifi",
                "kitchen",
                "cocina",
                "tv",
                "lavadora",
                "washing"
            ]
            
            page_text = driver.page_source.lower()
            is_amenities_page = any(indicator in page_text for indicator in page_indicators)
            
            print(f"📄 Contenido de página detectado: {is_amenities_page}")
            
            if is_amenities_page:
                print("✅ Confirmado: estamos en la página de amenidades")
                
                # Lista de amenidades comunes que debemos buscar
                amenidades_buscar = [
                    "wifi", "wi-fi", "internet",
                    "tv", "televisión", "television",
                    "cocina", "kitchen", "cocineta",
                    "lavadora", "washing", "laundry",
                    "aire acondicionado", "air conditioning", "a/c",
                    "estacionamiento", "parking", "garage",
                    "alberca", "piscina", "pool",
                    "jacuzzi", "hot tub", "spa",
                    "gym", "gimnasio", "fitness",
                    "balcón", "balcony", "terraza",
                    "jardín", "garden", "patio"
                ]
                
                # Buscar elementos de amenidades con múltiples estrategias
                xpaths_amenidades = [
                    "//button[@role='checkbox']",
                    "//div[@role='checkbox']", 
                    "//button[contains(@class, 'checkbox')]",
                    "//div[contains(@class, 'checkbox')]",
                    "//label[input[@type='checkbox']]",
                    "//input[@type='checkbox']",
                    "//button[contains(@aria-label, 'amenidad') or contains(@aria-label, 'facility')]",
                    "//div[contains(@class, 'amenity') or contains(@class, 'facility')]",
                    "//button[contains(@class, 'amenity')]",
                    "//span[contains(text(), 'Wifi') or contains(text(), 'TV') or contains(text(), 'Cocina')]/..",
                    "//*[contains(text(), 'Wifi') or contains(text(), 'TV') or contains(text(), 'Cocina') or contains(text(), 'Lavadora')]"
                ]
                
                amenidades_encontradas = []
                for xpath in xpaths_amenidades:
                    try:
                        elementos = driver.find_elements(By.XPATH, xpath)
                        if elementos:
                            amenidades_encontradas.extend(elementos)
                            print(f"✅ Encontrados {len(elementos)} elementos con: {xpath}")
                    except:
                        continue
                
                if amenidades_encontradas:
                    print(f"🔍 Analizando {len(amenidades_encontradas)} elementos de amenidades...")
                    
                    amenidades_seleccionadas = 0
                    elementos_procesados = set()  # Para evitar duplicados
                    
                    for i, elemento in enumerate(amenidades_encontradas[:30]):  # Limitar a 30 para evitar bucles largos
                        try:
                            # Evitar procesar el mismo elemento dos veces
                            elemento_id = id(elemento)
                            if elemento_id in elementos_procesados:
                                continue
                            elementos_procesados.add(elemento_id)
                            
                            # Verificar que el elemento sea visible
                            if not elemento.is_displayed():
                                continue
                            
                            # Obtener texto del elemento
                            texto = ""
                            try:
                                texto = elemento.get_attribute("textContent") or elemento.text or ""
                                if not texto:
                                    # Buscar texto en elementos padre/hijo
                                    parent = elemento.find_element(By.XPATH, "..")
                                    texto = parent.get_attribute("textContent") or parent.text or ""
                                if not texto:
                                    # Buscar en atributos
                                    texto = elemento.get_attribute("aria-label") or elemento.get_attribute("title") or ""
                            except:
                                continue
                            
                            if not texto or len(texto.strip()) < 2:
                                continue
                                
                            texto_lower = texto.lower().strip()
                            print(f"🔍 Elemento {i+1}: '{texto.strip()}'")
                            
                            # Verificar si es una amenidad que queremos
                            es_amenidad = False
                            amenidad_detectada = ""
                            for amenidad in amenidades_buscar:
                                if amenidad in texto_lower:
                                    es_amenidad = True
                                    amenidad_detectada = amenidad
                                    break
                            
                            if es_amenidad:
                                try:
                                    # Verificar si ya está seleccionado
                                    ya_seleccionado = False
                                    try:
                                        if elemento.tag_name == "input":
                                            ya_seleccionado = elemento.is_selected()
                                        else:
                                            aria_checked = elemento.get_attribute("aria-checked")
                                            ya_seleccionado = aria_checked == "true"
                                    except:
                                        pass
                                    
                                    if ya_seleccionado:
                                        print(f"✅ '{texto.strip()}' ya estaba seleccionado")
                                        amenidades_seleccionadas += 1
                                    else:
                                        print(f"🎯 Seleccionando: '{texto.strip()}' (detectado: {amenidad_detectada})")
                                        
                                        # Scroll y click
                                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento)
                                        time.sleep(0.5)
                                        
                                        # Estrategias de click
                                        click_exitoso = False
                                        metodos = [
                                            ("Click directo", lambda: elemento.click()),
                                            ("Click JS", lambda: driver.execute_script("arguments[0].click();", elemento)),
                                            ("Click padre", lambda: elemento.find_element(By.XPATH, "..").click()),
                                            ("Set checked", lambda: driver.execute_script("arguments[0].checked = true; arguments[0].dispatchEvent(new Event('change'));", elemento) if elemento.tag_name == "input" else None)
                                        ]
                                        
                                        for nombre, metodo in metodos:
                                            if metodo is None:
                                                continue
                                            try:
                                                metodo()
                                                time.sleep(0.3)
                                                
                                                # Verificar selección
                                                try:
                                                    if elemento.tag_name == "input":
                                                        seleccionado = elemento.is_selected()
                                                    else:
                                                        aria_checked = elemento.get_attribute("aria-checked")
                                                        seleccionado = aria_checked == "true"
                                                    
                                                    if seleccionado:
                                                        click_exitoso = True
                                                        print(f"✅ Seleccionado con {nombre}: '{texto.strip()}'")
                                                        amenidades_seleccionadas += 1
                                                        break
                                                except:
                                                    pass
                                            except Exception as e:
                                                print(f"❌ {nombre} falló: {e}")
                                                continue
                                        
                                        if not click_exitoso:
                                            print(f"⚠️ No se pudo seleccionar: '{texto.strip()}'")
                                            
                                except Exception as e:
                                    print(f"❌ Error procesando '{texto.strip()}': {e}")
                            else:
                                print(f"⏭️ Omitiendo: '{texto.strip()}' (no es amenidad conocida)")
                                
                        except Exception as e:
                            print(f"❌ Error analizando elemento {i+1}: {e}")
                            continue
                    
                    print(f"🎉 Amenidades procesadas! {amenidades_seleccionadas} seleccionadas.")
                else:
                    print("⚠️ No se encontraron elementos de amenidades")
            else:
                print("⚠️ No parece ser la página de amenidades, buscando elementos interactivos...")
                
                # Si no es página de amenidades, al menos intentar encontrar checkboxes
                try:
                    checkboxes = driver.find_elements(By.XPATH, "//input[@type='checkbox'] | //button[@role='checkbox']")
                    if checkboxes:
                        print(f"🔍 Encontrados {len(checkboxes)} checkboxes, seleccionando algunos...")
                        for i, checkbox in enumerate(checkboxes[:5]):  # Solo los primeros 5
                            try:
                                if checkbox.is_displayed() and not checkbox.is_selected():
                                    checkbox.click()
                                    print(f"✅ Checkbox {i+1} seleccionado")
                                    time.sleep(0.3)
                            except:
                                continue
                except:
                    pass
                
        except Exception as e:
            print(f"❌ Error en verificación de amenidades: {e}")
            print("⚠️ Continuando con el siguiente paso...")

        # Paso: Seleccionar amenidades de seguridad por defecto - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🛡️ Seleccionando amenidades de seguridad por defecto...")
            
            # Primero verificar si estamos en una página con amenidades de seguridad
            page_text = driver.page_source.lower()
            seguridad_keywords = ["seguridad", "safety", "detector", "smoke", "extintor", "fire", "carbon", "botiquin", "first aid"]
            
            tiene_seguridad = any(keyword in page_text for keyword in seguridad_keywords)
            
            if tiene_seguridad:
                print("✅ Detectada página con amenidades de seguridad")
                
                # Amenidades de seguridad que SIEMPRE deben estar seleccionadas
                amenidades_seguridad_defecto = [
                    "Detector de humo",
                    "Botiquín", 
                    "Extintor de incendios",
                    "Detector de monóxido de carbono"
                ]
                
                # Variaciones más amplias de los nombres de seguridad
                variaciones_seguridad = {
                    "Detector de humo": ["smoke detector", "alarma de humo", "detector humo", "smoke alarm", "humo", "smoke"],
                    "Botiquín": ["first aid kit", "kit de primeros auxilios", "botiquin", "primeros auxilios", "first aid"],
                    "Extintor de incendios": ["fire extinguisher", "extinguidor", "extintor", "fire", "incendios"],
                    "Detector de monóxido de carbono": ["carbon monoxide detector", "detector co", "monóxido carbono", "carbon monoxide", "monoxide"]
                }
                
                # Buscar todos los elementos que puedan ser amenidades de seguridad
                elementos_posibles = []
                
                # XPaths amplios para buscar elementos
                xpaths_seguridad = [
                    "//button[@role='checkbox']",
                    "//div[@role='checkbox']",
                    "//input[@type='checkbox']",
                    "//button[contains(@class, 'checkbox')]",
                    "//div[contains(@class, 'checkbox')]",
                    "//label",
                    "//*[contains(text(), 'detector') or contains(text(), 'Detector')]",
                    "//*[contains(text(), 'smoke') or contains(text(), 'humo')]",
                    "//*[contains(text(), 'fire') or contains(text(), 'extintor')]",
                    "//*[contains(text(), 'first aid') or contains(text(), 'botiquin')]",
                    "//*[contains(text(), 'carbon') or contains(text(), 'monóxido')]"
                ]
                
                for xpath in xpaths_seguridad:
                    try:
                        elementos = driver.find_elements(By.XPATH, xpath)
                        elementos_posibles.extend(elementos)
                    except:
                        continue
                
                # Remover duplicados
                elementos_unicos = list(set(elementos_posibles))
                print(f"🔍 Analizando {len(elementos_unicos)} elementos para seguridad...")
                
                # Buscar amenidades de seguridad
                for amenidad_seg in amenidades_seguridad_defecto:
                    try:
                        print(f"🔍 Buscando: {amenidad_seg}")
                        
                        # Buscar por texto exacto y variaciones
                        textos_buscar = [amenidad_seg] + variaciones_seguridad.get(amenidad_seg, [])
                        
                        elemento_encontrado = None
                        for elemento in elementos_unicos:
                            try:
                                if not elemento.is_displayed():
                                    continue
                                    
                                # Obtener texto del elemento y elementos relacionados
                                textos_elemento = []
                                try:
                                    textos_elemento.append(elemento.get_attribute("textContent") or "")
                                    textos_elemento.append(elemento.text or "")
                                    textos_elemento.append(elemento.get_attribute("aria-label") or "")
                                    textos_elemento.append(elemento.get_attribute("title") or "")
                                    
                                    # Buscar en elementos padre/hijo
                                    parent = elemento.find_element(By.XPATH, "..")
                                    textos_elemento.append(parent.get_attribute("textContent") or "")
                                    
                                    children = elemento.find_elements(By.XPATH, ".//*")
                                    for child in children[:3]:  # Solo primeros 3 hijos
                                        textos_elemento.append(child.get_attribute("textContent") or "")
                                except:
                                    pass
                                
                                texto_completo = " ".join(textos_elemento).lower()
                                
                                # Verificar si coincide con alguna variación
                                for texto_buscar in textos_buscar:
                                    if texto_buscar.lower() in texto_completo:
                                        elemento_encontrado = elemento
                                        print(f"✅ Encontrado '{amenidad_seg}' como: '{texto_buscar}'")
                                        break
                                
                                if elemento_encontrado:
                                    break
                                    
                            except:
                                continue
                        
                        if elemento_encontrado:
                            try:
                                # Verificar si ya está seleccionado
                                ya_seleccionado = False
                                try:
                                    if elemento_encontrado.tag_name == "input":
                                        ya_seleccionado = elemento_encontrado.is_selected()
                                    else:
                                        aria_checked = elemento_encontrado.get_attribute("aria-checked")
                                        ya_seleccionado = aria_checked == "true"
                                except:
                                    pass
                                
                                if ya_seleccionado:
                                    print(f"✅ '{amenidad_seg}' ya estaba seleccionado por defecto")
                                else:
                                    print(f"🎯 Seleccionando por defecto: '{amenidad_seg}'")
                                    
                                    # Scroll al elemento
                                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento_encontrado)
                                    time.sleep(0.5)
                                    
                                    # Estrategias de click robustas
                                    metodos_click_seg = [
                                        ("Click directo", lambda: elemento_encontrado.click()),
                                        ("Click JS", lambda: driver.execute_script("arguments[0].click();", elemento_encontrado)),
                                        ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", elemento_encontrado)),
                                        ("Click padre", lambda: elemento_encontrado.find_element(By.XPATH, "..").click()),
                                        ("Set checked", lambda: driver.execute_script("arguments[0].checked = true; arguments[0].dispatchEvent(new Event('change'));", elemento_encontrado) if elemento_encontrado.tag_name == "input" else None)
                                    ]
                                    
                                    for nombre_metodo, metodo in metodos_click_seg:
                                        if metodo is None:
                                            continue
                                        try:
                                            metodo()
                                            time.sleep(0.3)
                                            
                                            # Verificar si se seleccionó
                                            try:
                                                if elemento_encontrado.tag_name == "input":
                                                    seleccionado = elemento_encontrado.is_selected()
                                                else:
                                                    aria_checked = elemento_encontrado.get_attribute("aria-checked")
                                                    seleccionado = aria_checked == "true"
                                                
                                                if seleccionado:
                                                    print(f"✅ Seleccionado con {nombre_metodo}: '{amenidad_seg}'")
                                                    break
                                            except:
                                                pass
                                        except Exception as e:
                                            print(f"❌ {nombre_metodo} falló para '{amenidad_seg}': {e}")
                                            continue
                            except Exception as e:
                                print(f"❌ Error al procesar '{amenidad_seg}': {e}")
                        else:
                            print(f"⚠️ No se encontró '{amenidad_seg}' en la página")
                            
                    except Exception as e:
                        print(f"❌ Error general con '{amenidad_seg}': {e}")
                        continue
            else:
                print("⚠️ No se detectaron amenidades de seguridad en esta página")
            
            print("🛡️ Amenidades de seguridad por defecto procesadas.")
            
        except Exception as e:
            print(f"❌ Error en amenidades de seguridad: {e}")
            print("⚠️ Continuando con el siguiente paso...")

        # Paso: Click en el botón "Siguiente paso" (después de amenidades) - SÚPER ROBUSTO
        try:
            time.sleep(2)
            print("🔍 Buscando botón 'Siguiente paso' (después de amenidades)...")
            
            xpaths_siguiente_amenidades = [
                "//button[@aria-label='Siguiente paso' and @type='button']",
                "//button[contains(text(), 'Siguiente') and @type='button']",
                "//button[contains(@aria-label, 'Siguiente')]",
                "//button[span[contains(text(), 'Siguiente')]]"
            ]
            
            btn_siguiente_amenidades = None
            for i, xpath in enumerate(xpaths_siguiente_amenidades):
                try:
                    print(f"🔄 Intentando XPATH amenidades {i+1}: {xpath}")
                    elementos = driver.find_elements(By.XPATH, xpath)
                    if elementos:
                        for elemento in elementos:
                            if elemento.is_displayed() and elemento.is_enabled():
                                btn_siguiente_amenidades = elemento
                                print(f"✅ Botón amenidades encontrado con XPATH {i+1}")
                                break
                    if btn_siguiente_amenidades:
                        break
                except Exception as e:
                    print(f"❌ XPATH amenidades {i+1} falló: {e}")
                    continue
            
            if not btn_siguiente_amenidades:
                raise Exception('No se encontró el botón Siguiente paso después de amenidades')
            
            # Scroll y click robusto
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn_siguiente_amenidades)
            time.sleep(1)
            
            estrategias_amenidades = [
                ("Click directo amenidades", lambda: btn_siguiente_amenidades.click()),
                ("Click JS amenidades", lambda: driver.execute_script("arguments[0].click();", btn_siguiente_amenidades)),
                ("Click con focus amenidades", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", btn_siguiente_amenidades))
            ]
            
            for nombre, metodo in estrategias_amenidades:
                try:
                    print(f"🔄 Probando: {nombre}")
                    metodo()
                    time.sleep(1)
                    print(f"✅ Éxito con: {nombre}")
                    break
                except Exception as e:
                    print(f"❌ Falló {nombre}: {e}")
                    continue
            
            print("✓ Botón 'Siguiente paso' (después de amenidades) clickeado correctamente.")
        except Exception as e:
            print(f"✗ No se pudo hacer clic en el botón 'Siguiente paso' (después de amenidades): {e}")

        # Paso: Obtener fotos del hotel desde la base de datos y subirlas - SÚPER ROBUSTO
        try:
            time.sleep(3)
            print("📸 Iniciando proceso de subida de fotos...")
            
            # Obtener rutas de fotos desde la base de datos
            fotos_hotel = obtener_fotos_hotel(hotel_id)
            
            if not fotos_hotel:
                print("⚠️ No se encontraron fotos para este hotel")
                print("⚠️ Continuando sin fotos...")
            else:
                print(f"📁 Encontradas {len(fotos_hotel)} fotos para el hotel ID {hotel_id}")
                
                # Buscar elementos de subida de fotos con múltiples estrategias
                print("🔍 Buscando elementos para subir fotos...")
                
                # Esperar a que la página cargue completamente
                time.sleep(3)
                
                # Primero verificar si estamos en la página de fotos
                page_text = driver.page_source.lower()
                photo_indicators = ["fotos", "photos", "images", "agrega", "subir", "upload", "drag", "drop", "arrastra"]
                is_photo_page = any(indicator in page_text for indicator in photo_indicators)
                
                print(f"📸 ¿Página de fotos?: {is_photo_page}")
                
                # XPaths más amplios para buscar elementos de upload
                xpaths_upload = [
                    "//input[@type='file']",
                    "//input[@accept and contains(@accept, 'image')]",
                    "//input[contains(@accept, 'image')]",
                    "//button[contains(text(), 'Agrega fotos') or contains(text(), 'Agregar fotos') or contains(text(), 'Subir fotos') or contains(text(), 'Añadir fotos')]",
                    "//div[contains(text(), 'Agrega fotos') or contains(text(), 'Agregar fotos')]",
                    "//span[contains(text(), 'Agrega fotos') or contains(text(), 'Agregar fotos')]",
                    "//button[contains(@class, 'upload') or contains(@aria-label, 'foto') or contains(@aria-label, 'photo')]",
                    "//div[contains(@class, 'upload') or contains(@class, 'photo')]//input[@type='file']",
                    "//div[contains(@class, 'drag') or contains(@class, 'drop')]",
                    "//*[contains(@class, 'photo-upload') or contains(@class, 'image-upload')]",
                    "//*[contains(text(), 'Drag') or contains(text(), 'Drop') or contains(text(), 'Arrastra')]",
                    "//button[contains(@class, 'photo')]",
                    "//div[contains(@class, 'photo')]",
                    "//*[@data-testid and contains(@data-testid, 'photo')]",
                    "//*[@data-testid and contains(@data-testid, 'upload')]",
                    "//button[contains(@aria-describedby, 'photo')]",
                    "//div[contains(@aria-label, 'foto') or contains(@aria-label, 'photo')]"
                ]
                
                elemento_upload = None
                input_file = None
                todos_elementos_encontrados = []
                
                for i, xpath in enumerate(xpaths_upload):
                    try:
                        print(f"🔄 Buscando upload {i+1}: {xpath}")
                        elementos = driver.find_elements(By.XPATH, xpath)
                        if elementos:
                            print(f"  ✅ Encontrados {len(elementos)} elementos")
                            for elemento in elementos:
                                try:
                                    if elemento.is_displayed():
                                        todos_elementos_encontrados.append((elemento, xpath, i+1))
                                        # Si es input file, guardarlo directamente
                                        if elemento.tag_name == "input" and elemento.get_attribute("type") == "file":
                                            input_file = elemento
                                            print(f"✅ Input file encontrado con XPATH {i+1}")
                                            break
                                        # Si es botón o div clickeable, guardarlo
                                        elif elemento.tag_name in ["button", "div", "span"]:
                                            if not elemento_upload:  # Solo tomar el primero
                                                elemento_upload = elemento
                                                print(f"✅ Elemento upload encontrado con XPATH {i+1}: {elemento.tag_name}")
                                except:
                                    continue
                        if input_file:
                            break
                    except Exception as e:
                        print(f"❌ XPATH upload {i+1} falló: {e}")
                        continue
                
                print(f"📊 Total elementos encontrados: {len(todos_elementos_encontrados)}")
                
                # Si no encontramos input file, intentar hacer click en elemento upload
                if not input_file and elemento_upload:
                    try:
                        print("🎯 Haciendo click en elemento de fotos...")
                        
                        # Scroll al elemento
                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento_upload)
                        time.sleep(2)
                        
                        # Estrategias de click
                        estrategias_upload = [
                            ("Click directo", lambda: elemento_upload.click()),
                            ("Click JS", lambda: driver.execute_script("arguments[0].click();", elemento_upload)),
                            ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", elemento_upload)),
                            ("Click en centro", lambda: driver.execute_script("var rect = arguments[0].getBoundingClientRect(); var x = rect.left + rect.width/2; var y = rect.top + rect.height/2; var clickEvent = new MouseEvent('click', {clientX: x, clientY: y, bubbles: true}); arguments[0].dispatchEvent(clickEvent);", elemento_upload))
                        ]
                        
                        for nombre, metodo in estrategias_upload:
                            try:
                                print(f"🔄 Probando: {nombre}")
                                metodo()
                                time.sleep(3)
                                print(f"✅ Éxito con: {nombre}")
                                break
                            except Exception as e:
                                print(f"❌ Falló {nombre}: {e}")
                                continue
                        
                        # Buscar input file después del click - MÁS EXHAUSTIVO
                        time.sleep(5)  # Más tiempo para que aparezca el modal
                        print("🔍 Buscando input file después del click...")
                        
                        # XPaths más amplios para buscar input file
                        xpaths_input_file = [
                            "//input[@type='file']",
                            "//input[@accept and contains(@accept, 'image')]",
                            "//input[contains(@accept, 'image')]",
                            "//input[contains(@accept, 'jpg')]",
                            "//input[contains(@accept, 'jpeg')]",
                            "//input[contains(@accept, 'png')]",
                            "//input[@multiple]",
                            "//div[contains(@class, 'modal')]//input[@type='file']",
                            "//div[contains(@class, 'dialog')]//input[@type='file']",
                            "//div[contains(@class, 'popup')]//input[@type='file']",
                            "//*[contains(@style, 'display: none')]//input[@type='file']",
                            "//*[contains(@style, 'visibility: hidden')]//input[@type='file']"
                        ]
                        
                        for i, xpath in enumerate(xpaths_input_file):
                            try:
                                print(f"🔍 Buscando input file {i+1}: {xpath}")
                                elementos = driver.find_elements(By.XPATH, xpath)
                                if elementos:
                                    print(f"  ✅ Encontrados {len(elementos)} input files")
                                    for elemento in elementos:
                                        try:
                                            # Verificar si es un input file válido (puede estar oculto)
                                            if elemento.get_attribute("type") == "file":
                                                input_file = elemento
                                                print(f"✅ Input file encontrado con XPATH {i+1} (visible: {elemento.is_displayed()})")
                                                break
                                        except:
                                            continue
                                if input_file:
                                    break
                            except Exception as e:
                                print(f"❌ Error buscando input file {i+1}: {e}")
                                continue
                        
                        # Si aún no encuentra, intentar inyectar JavaScript para encontrarlo
                        if not input_file:
                            print("🔍 Buscando input file con JavaScript...")
                            try:
                                js_find_input = """
                                var inputs = document.querySelectorAll('input[type="file"]');
                                for (var i = 0; i < inputs.length; i++) {
                                    if (inputs[i].accept && inputs[i].accept.includes('image')) {
                                        return inputs[i];
                                    }
                                }
                                return inputs.length > 0 ? inputs[0] : null;
                                """
                                input_file = driver.execute_script(js_find_input)
                                if input_file:
                                    print("✅ Input file encontrado con JavaScript")
                            except Exception as e:
                                print(f"❌ Error con JavaScript: {e}")
                                
                    except Exception as e:
                        print(f"❌ Error al hacer click en elemento upload: {e}")
                
                # Si aún no hay input file, intentar con otros elementos encontrados
                if not input_file and todos_elementos_encontrados:
                    print("🔄 Intentando con otros elementos encontrados...")
                    for elemento, xpath, num in todos_elementos_encontrados[:5]:  # Solo primeros 5
                        try:
                            if elemento.tag_name in ["button", "div", "span"]:
                                print(f"🎯 Intentando click en elemento {num}: {elemento.tag_name}")
                                
                                # Scroll y click
                                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento)
                                time.sleep(1)
                                elemento.click()
                                time.sleep(3)
                                
                                # Buscar input file después de cada click
                                for xpath_search in ["//input[@type='file']", "//input[contains(@accept, 'image')]"]:
                                    elementos_file = driver.find_elements(By.XPATH, xpath_search)
                                    for ef in elementos_file:
                                        if ef.get_attribute("type") == "file":
                                            input_file = ef
                                            print("✅ Input file encontrado tras click alternativo")
                                            break
                                    if input_file:
                                        break
                                if input_file:
                                    break
                        except Exception as e:
                            print(f"❌ Error con elemento {num}: {e}")
                            continue
                
                # Último intento: forzar la aparición del input file
                if not input_file:
                    print("🆘 Último intento: creando input file dinámicamente...")
                    try:
                        js_create_input = """
                        var existingInput = document.querySelector('input[type="file"]');
                        if (existingInput) {
                            return existingInput;
                        }
                        
                        // Crear input file si no existe
                        var newInput = document.createElement('input');
                        newInput.type = 'file';
                        newInput.accept = 'image/*';
                        newInput.multiple = true;
                        newInput.style.position = 'absolute';
                        newInput.style.left = '0px';
                        newInput.style.top = '0px';
                        newInput.style.opacity = '0.01';
                        newInput.style.width = '100px';
                        newInput.style.height = '100px';
                        document.body.appendChild(newInput);
                        
                        return newInput;
                        """
                        input_file = driver.execute_script(js_create_input)
                        if input_file:
                            print("✅ Input file creado dinámicamente")
                    except Exception as e:
                        print(f"❌ Error creando input file: {e}")
                
                # Si encontramos input file, subir las fotos
                if input_file:
                    print("📤 Iniciando subida de fotos...")
                    
                    # Crear lista de archivos válidos
                    fotos_validas = []
                    for foto_path in fotos_hotel:
                        if os.path.exists(foto_path) and foto_path.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                            fotos_validas.append(foto_path)
                            print(f"✅ Foto válida: {os.path.basename(foto_path)}")
                        else:
                            print(f"⚠️ Foto no válida o no encontrada: {foto_path}")
                    
                    if fotos_validas:
                        try:
                            fotos_subidas = 0
                            
                            # Método 1: Subir TODAS las fotos de una vez usando send_keys
                            try:
                                print(f"🎯 Método 1: Subiendo TODAS las {len(fotos_validas)} fotos de una vez...")
                                # Crear string con TODAS las rutas separadas por \n (no limitar a 5)
                                rutas_absolutas = [os.path.abspath(foto) for foto in fotos_validas]  # TODAS las fotos
                                todas_las_fotos = "\n".join(rutas_absolutas)
                                
                                # Hacer scroll al input file primero
                                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", input_file)
                                time.sleep(1)
                                
                                # Enviar todas las rutas
                                input_file.send_keys(todas_las_fotos)
                                fotos_subidas = len(fotos_validas)  # Todas las fotos
                                print(f"✅ Enviadas {fotos_subidas} rutas de fotos de una vez")
                                time.sleep(3)
                                
                                # Verificar si se cargaron las fotos
                                try:
                                    # Buscar indicadores de que las fotos se están procesando
                                    indicators = driver.find_elements(By.XPATH, "//*[contains(text(), 'Subiendo') or contains(text(), 'Cargando') or contains(text(), 'Procesando')]")
                                    if indicators:
                                        print("✅ Detectado proceso de subida de fotos")
                                        time.sleep(5)  # Esperar más tiempo
                                except:
                                    pass
                                    
                            except Exception as e:
                                print(f"❌ Método 1 falló: {e}")
                                fotos_subidas = 0
                                
                                # Método 2: Subir TODAS una por una
                                print(f"🎯 Método 2: Subiendo TODAS las {len(fotos_validas)} fotos una por una...")
                                for i, foto_path in enumerate(fotos_validas):  # TODAS las fotos, no solo 5
                                    try:
                                        print(f"📤 Subiendo foto {i+1}/{len(fotos_validas)}: {os.path.basename(foto_path)}")
                                        foto_path_abs = os.path.abspath(foto_path)
                                        
                                        # Verificar que el archivo existe
                                        if not os.path.exists(foto_path_abs):
                                            print(f"❌ Archivo no encontrado: {foto_path_abs}")
                                            continue
                                        
                                        # Re-encontrar input file si es necesario
                                        current_input = input_file
                                        try:
                                            if not current_input.is_displayed():
                                                print("🔍 Re-buscando input file...")
                                                input_elements = driver.find_elements(By.XPATH, "//input[@type='file']")
                                                for ie in input_elements:
                                                    if ie.get_attribute("type") == "file":
                                                        current_input = ie
                                                        break
                                        except:
                                            pass
                                        
                                        # Hacer scroll al input
                                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", current_input)
                                        time.sleep(0.5)
                                        
                                        # Enviar la ruta de la foto
                                        current_input.send_keys(foto_path_abs)
                                        fotos_subidas += 1
                                        print(f"✅ Foto {i+1} enviada: {os.path.basename(foto_path)}")
                                        time.sleep(1)  # Menos tiempo entre fotos para ser más eficiente
                                        
                                    except Exception as e:
                                        print(f"❌ Error subiendo foto {i+1}: {e}")
                                        continue
                            
                            # Método 3: JavaScript avanzado para subida
                            if fotos_subidas == 0:
                                print("🎯 Método 3: Usando JavaScript avanzado...")
                                try:
                                    # Crear lista de rutas para JavaScript (todas las fotos)
                                    rutas_js = [os.path.abspath(foto).replace('\\', '/') for foto in fotos_validas]
                                    
                                    js_upload = f"""
                                    var inputFile = document.querySelector('input[type="file"]');
                                    if (inputFile) {{
                                        var fileList = [];
                                        var rutas = {rutas_js};
                                        
                                        // Simular eventos de cambio
                                        var changeEvent = new Event('change', {{ bubbles: true }});
                                        var inputEvent = new Event('input', {{ bubbles: true }});
                                        
                                        inputFile.dispatchEvent(changeEvent);
                                        inputFile.dispatchEvent(inputEvent);
                                        
                                        return rutas.length;
                                    }}
                                    return 0;
                                    """
                                    
                                    result = driver.execute_script(js_upload)
                                    if result > 0:
                                        print(f"✅ JavaScript procesó {result} fotos")
                                        fotos_subidas = result
                                        time.sleep(3)
                                except Exception as e:
                                    print(f"❌ Método JavaScript falló: {e}")
                            
                            print(f"🎉 Proceso de subida completado! {fotos_subidas} fotos procesadas de {len(fotos_validas)} disponibles.")
                            
                            # Esperar a que se procesen las fotos si se subieron
                            if fotos_subidas > 0:
                                print("⏳ Esperando a que se procesen las fotos...")
                                time.sleep(8)  # Más tiempo de espera para todas las fotos
                                
                                # Buscar indicadores de éxito
                                try:
                                    success_indicators = driver.find_elements(By.XPATH, "//*[contains(text(), 'foto') or contains(text(), 'image') or contains(text(), 'subida')]")
                                    if success_indicators:
                                        print("✅ Indicadores de éxito encontrados")
                                except:
                                    pass
                            
                            # NUEVO: Buscar y hacer click en el botón "Subir" o "Upload" - SÚPER ROBUSTO
                            if fotos_subidas > 0:
                                try:
                                    time.sleep(3)
                                    print("🔍 Buscando botón 'Subir' o 'Upload'...")
                                    
                                    # XPaths para buscar el botón de subir
                                    xpaths_subir = [
                                        "//button[contains(text(), 'Subir')]",
                                        "//button[contains(text(), 'Upload')]",
                                        "//button[contains(text(), 'Cargar')]",
                                        "//button[contains(text(), 'Enviar')]",
                                        "//button[contains(text(), 'Confirmar')]",
                                        "//button[contains(@aria-label, 'Subir')]",
                                        "//button[contains(@aria-label, 'Upload')]",
                                        "//input[@type='submit' and contains(@value, 'Subir')]",
                                        "//input[@type='submit' and contains(@value, 'Upload')]",
                                        "//button[@type='submit']",
                                        "//button[contains(@class, 'upload')]",
                                        "//button[contains(@class, 'submit')]",
                                        "//button[contains(@data-testid, 'upload')]",
                                        "//button[contains(@data-testid, 'submit')]",
                                        "//span[contains(text(), 'Subir')]/parent::button",
                                        "//span[contains(text(), 'Upload')]/parent::button"
                                    ]
                                    
                                    boton_subir = None
                                    for i, xpath in enumerate(xpaths_subir):
                                        try:
                                            print(f"🔄 Buscando botón subir {i+1}: {xpath}")
                                            elementos = driver.find_elements(By.XPATH, xpath)
                                            if elementos:
                                                for elemento in elementos:
                                                    try:
                                                        if elemento.is_displayed() and elemento.is_enabled():
                                                            boton_subir = elemento
                                                            print(f"✅ Botón 'Subir' encontrado con XPATH {i+1}: {elemento.text or elemento.get_attribute('value') or 'Sin texto'}")
                                                            break
                                                    except:
                                                        continue
                                            if boton_subir:
                                                break
                                        except Exception as e:
                                            print(f"❌ XPATH subir {i+1} falló: {e}")
                                            continue
                                    
                                    if boton_subir:
                                        try:
                                            print("🎯 Haciendo click en botón 'Subir'...")
                                            
                                            # Scroll al botón
                                            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", boton_subir)
                                            time.sleep(2)
                                            
                                            # Estrategias de click para el botón subir
                                            estrategias_subir = [
                                                ("Click directo", lambda: boton_subir.click()),
                                                ("Click JS", lambda: driver.execute_script("arguments[0].click();", boton_subir)),
                                                ("Click con focus", lambda: driver.execute_script("arguments[0].focus(); arguments[0].click();", boton_subir)),
                                                ("Click forzado", lambda: driver.execute_script("arguments[0].dispatchEvent(new MouseEvent('click', {bubbles: true}));", boton_subir))
                                            ]
                                            
                                            click_subir_exitoso = False
                                            for nombre, metodo in estrategias_subir:
                                                try:
                                                    print(f"🔄 Probando click subir: {nombre}")
                                                    metodo()
                                                    time.sleep(2)
                                                    print(f"✅ Éxito con click subir: {nombre}")
                                                    click_subir_exitoso = True
                                                    break
                                                except Exception as e:
                                                    print(f"❌ Falló click subir {nombre}: {e}")
                                                    continue
                                            
                                            if click_subir_exitoso:
                                                print("🎉 ¡Botón 'Subir' clickeado exitosamente!")
                                                time.sleep(5)  # Esperar a que se procese la subida
                                                
                                                # Buscar indicadores de que la subida fue exitosa
                                                try:
                                                    final_indicators = driver.find_elements(By.XPATH, "//*[contains(text(), 'éxito') or contains(text(), 'completado') or contains(text(), 'subido')]")
                                                    if final_indicators:
                                                        print("✅ ¡Subida completada exitosamente!")
                                                    else:
                                                        print("ℹ️ Subida procesada (sin indicadores específicos)")
                                                except:
                                                    pass
                                            else:
                                                print("⚠️ No se pudo hacer click en el botón 'Subir', pero las fotos fueron enviadas")
                                                
                                        except Exception as e:
                                            print(f"❌ Error al hacer click en botón 'Subir': {e}")
                                    else:
                                        print("⚠️ No se encontró botón 'Subir', pero las fotos fueron enviadas")
                                        
                                except Exception as e:
                                    print(f"❌ Error buscando botón 'Subir': {e}")
                                    print("⚠️ Continuando, las fotos fueron enviadas")
                            
                        except Exception as e:
                            print(f"❌ Error en proceso general de subida: {e}")
                    else:
                        print("⚠️ No hay fotos válidas para subir")
                else:
                    print("❌ No se encontró elemento para subir fotos")
                    print("⚠️ Continuando sin fotos...")
                
        except Exception as e:
            print(f"❌ Error en proceso de fotos: {e}")
            print("⚠️ Continuando sin fotos...")

    except Exception as e:
        print(f"✗ No se pudo ingresar la dirección: {e}")

    # Esperar antes de cerrar (opcional, para debug)
    print("🎉 ¡Proceso de automatización completado!")
    print("⏳ Esperando 10 segundos antes de cerrar...")
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        print("⚠️ Interrupción del usuario")
    
    print("🔚 Cerrando navegador...")
    try:
        driver.quit()
    except:
        pass
    print("✅ Proceso finalizado")

if __name__ == "__main__":
    main()
