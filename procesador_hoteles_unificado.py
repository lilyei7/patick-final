#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🏨 PROCESADOR UNIFICADO DE HOTELES - BATCH SCRAPING
===================================================
Procesa TODOS los hoteles del archivo hoteles.txt en una sola operación
Extrae imágenes, amenidades y direcciones directamente en la base de datos
"""

import os
import sys
import time
import sqlite3
import re
import hashlib
import requests
from datetime import datetime
import traceback
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from PIL import Image
import io
from bs4 import BeautifulSoup

class ProcesadorHotelesUnificado:
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.script_dir, 'hoteles_completos.db')
        self.carpeta_img = os.path.join(self.script_dir, 'imagenes_hotel')
        os.makedirs(self.carpeta_img, exist_ok=True)
        self.configurar_base_datos()
        
    def configurar_base_datos(self):
        """Configura la base de datos unificada"""
        print("Configurando base de datos unificada...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de hoteles
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hoteles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                direccion TEXT,
                carpeta_imagenes TEXT,
                fecha_procesado TIMESTAMP,
                total_imagenes INTEGER DEFAULT 0,
                amenidades_count INTEGER DEFAULT 0,
                estado TEXT DEFAULT 'pendiente',
                error_msg TEXT
            )
        ''')
        
        # Tabla de amenidades
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS amenidades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hotel_id INTEGER,
                amenidad TEXT NOT NULL,
                categoria TEXT,
                FOREIGN KEY (hotel_id) REFERENCES hoteles (id)
            )
        ''')
        
        # Tabla de imágenes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS imagenes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hotel_id INTEGER,
                nombre_archivo TEXT NOT NULL,
                ruta_completa TEXT NOT NULL,
                ancho INTEGER,
                alto INTEGER,
                tamaño_kb REAL,
                hash_imagen TEXT,
                FOREIGN KEY (hotel_id) REFERENCES hoteles (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("Base de datos configurada correctamente")

    def cargar_urls_hoteles(self):
        """Carga todas las URLs desde hoteles.txt"""
        urls = []
        hoteles_file = os.path.join(self.script_dir, 'hoteles.txt')
        
        try:
            with open(hoteles_file, 'r', encoding='utf-8') as f:
                for linea in f:
                    linea = linea.strip()
                    if linea and 'booking.com/hotel' in linea:
                        urls.append(linea)
            return urls
        except Exception as e:
            print(f"Error cargando URLs: {e}")
            return []

    def limpiar_nombre_hotel(self, url):
        """Extrae y limpia el nombre del hotel desde la URL"""
        try:
            match = re.search(r'/hotel/[a-z]{2}/([^.]+)\.', url)
            if match:
                nombre_raw = match.group(1)
                nombre = nombre_raw.replace('-', ' ').title()
                nombre_carpeta = re.sub(r'[^\w\s-]', '', nombre).strip()
                nombre_carpeta = re.sub(r'[-\s]+', '_', nombre_carpeta)
                return nombre, nombre_carpeta
            else:
                return "Hotel_Desconocido", "Hotel_Desconocido"
        except Exception:
            return f"Hotel_{int(time.time())}", f"Hotel_{int(time.time())}"

    def crear_carpeta_hotel(self, nombre_hotel):
        """Crea carpeta específica para el hotel"""
        nombre_limpio = re.sub(r'[^\w\s-]', '', nombre_hotel).strip().replace(' ', '_')[:30]
        carpeta_hotel = os.path.join(self.carpeta_img, nombre_limpio)
        os.makedirs(carpeta_hotel, exist_ok=True)
        return carpeta_hotel, nombre_limpio

    def extract_amenities_ultra_robust(self, driver, soup):
        """Extrae amenidades usando múltiples estrategias ultra robustas"""
        amenities = []
        
        print("  🔍 Extrayendo amenidades...")
        
        # Estrategia 1: Buscar por data-testid específicos
        try:
            groups = soup.find_all('div', {'data-testid': 'facility-group-container'})
            for group in groups:
                group_name_tag = group.find('h3')
                group_name = group_name_tag.get_text(strip=True) if group_name_tag else None
                items = group.find_all('li')
                for item in items:
                    amenity_text = None
                    span = item.find('span', class_='f6b6d2a959')
                    if span:
                        amenity_text = span.get_text(strip=True)
                    else:
                        span = item.find('span')
                        if span:
                            amenity_text = span.get_text(strip=True)
                    if not amenity_text:
                        amenity_text = item.get_text(strip=True)
                    if amenity_text and len(amenity_text) > 2:
                        if group_name:
                            amenities.append(f"{group_name}: {amenity_text}")
                        else:
                            amenities.append(amenity_text)
        except Exception as e:
            print(f"    ⚠️ Estrategia 1 falló: {e}")
        
        # Estrategia 2: Buscar secciones de propiedades
        if len(amenities) < 5:
            try:
                groups = soup.find_all('section', class_='propertySectionFixedSpacing')
                for group in groups:
                    items = group.find_all('li')
                    for item in items:
                        amenity_text = item.get_text(strip=True)
                        if amenity_text and len(amenity_text) > 2:
                            amenities.append(amenity_text)
            except Exception as e:
                print(f"    ⚠️ Estrategia 2 falló: {e}")
        
        # Estrategia 3: Buscar cualquier <li> con contenido relevante
        if len(amenities) < 5:
            try:
                all_li = soup.find_all('li')
                for item in all_li:
                    amenity_text = item.get_text(strip=True)
                    if amenity_text and 3 < len(amenity_text) < 100:
                        keywords = ['wifi', 'pool', 'gym', 'spa', 'restaurant', 'bar', 'air', 'parking', 'breakfast', 'internet', 'tv', 'room', 'service', 'free', 'fitness', 'business', 'reception', 'concierge', 'laundry', 'cleaning']
                        if any(keyword in amenity_text.lower() for keyword in keywords):
                            amenities.append(amenity_text)
            except Exception as e:
                print(f"    ⚠️ Estrategia 3 falló: {e}")
        
        # Estrategia 4: Buscar usando Selenium directamente
        if len(amenities) < 3:
            try:
                amenity_elements = driver.find_elements(By.CSS_SELECTOR, '[data-testid*="facility"], [data-testid*="amenity"], .facility, .amenity')
                for elem in amenity_elements:
                    text = elem.text.strip()
                    if text and 2 < len(text) < 100:
                        amenities.append(text)
            except Exception as e:
                print(f"    ⚠️ Estrategia 4 falló: {e}")
        
        # Estrategia 5: ULTRA AGRESIVA - Buscar amenidades comunes en el HTML
        if len(amenities) < 3:
            try:
                html = str(soup)
                common_amenities = [
                    'WiFi', 'Wi-Fi', 'Internet', 'Piscina', 'Pool', 'Gimnasio', 'Gym', 'Fitness',
                    'Spa', 'Restaurante', 'Restaurant', 'Bar', 'Aire acondicionado', 'Air conditioning',
                    'Parking', 'Estacionamiento', 'Desayuno', 'Breakfast', 'Room service',
                    'Servicio de habitaciones', 'Reception', 'Recepción', 'Concierge',
                    'Business center', 'Centro de negocios', 'Lavandería', 'Laundry',
                    'TV', 'Television', 'Cable', 'Satellite', 'Minibar', 'Safe', 'Seguro',
                    'Balcony', 'Balcón', 'Terrace', 'Terraza', 'Garden', 'Jardín'
                ]
                for amenity in common_amenities:
                    if amenity.lower() in html.lower() and amenity not in amenities:
                        amenities.append(amenity)
            except Exception as e:
                print(f"    ⚠️ Estrategia 5 falló: {e}")
        
        # Estrategia 6: MEGA AGRESIVA - Buscar en cualquier texto
        if len(amenities) < 5:
            try:
                selectors = [
                    '[class*="facility"]', '[class*="amenity"]', '[class*="feature"]',
                    'li', 'span', 'div[class*="property"]'
                ]
                for selector in selectors:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        try:
                            text = elem.text.strip()
                            if 3 < len(text) < 80:
                                keywords = ['wifi', 'internet', 'pool', 'gym', 'spa', 'restaurant', 'bar', 'parking', 'breakfast', 'air', 'reception', 'room', 'service']
                                if any(keyword in text.lower() for keyword in keywords):
                                    if text not in amenities:
                                        amenities.append(text)
                        except:
                            continue
            except Exception as e:
                print(f"    ⚠️ Estrategia 6 falló: {e}")
        
        # Limpiar y eliminar duplicados
        amenities = list(dict.fromkeys([a.strip() for a in amenities if a and len(a.strip()) > 2]))
        print(f"  ✅ Amenidades encontradas: {len(amenities)}")
        
        return amenities

    def extract_images_ultra_robust(self, driver, carpeta_img, nombre_limpio):
        """Extrae imágenes usando múltiples estrategias ultra robustas"""
        print("  🖼️ Extrayendo imágenes...")
        
        rutas_locales = []
        hashes_usados = set()
        imagenes_descargadas = 0
        MAX_IMAGES = 15
        img_urls = set()
        
        def guardar_imagen(img_data, nombre_img, es_screenshot=False):
            try:
                img_pil = Image.open(io.BytesIO(img_data))
                width, height = img_pil.size
                if width >= 300 and height >= 200 and img_pil.mode in ["RGB", "RGBA"]:
                    ruta_img = os.path.join(carpeta_img, nombre_img)
                    img_pil.save(ruta_img, 'JPEG', quality=90)
                    rutas_locales.append(ruta_img)
                    return True, width, height, len(img_data)
            except Exception as e:
                print(f"    ⚠️ Error guardando imagen: {e}")
            return False, 0, 0, 0
        
        # Estrategia 1: Buscar en todos los elementos <img>
        try:
            all_imgs = driver.find_elements(By.TAG_NAME, 'img')
            print(f"    📷 Encontrados {len(all_imgs)} elementos img")
            
            for img in all_imgs:
                for attr in ['src', 'data-src', 'srcset', 'data-original', 'data-lazy']:
                    url = img.get_attribute(attr)
                    if url and ('bstatic.com' in url or 'booking.com' in url):
                        if 'srcset' in attr and url:
                            for src_part in url.split(','):
                                clean_url = src_part.strip().split(' ')[0]
                                if clean_url:
                                    img_urls.add(clean_url)
                        else:
                            img_urls.add(url)
        except Exception as e:
            print(f"    ⚠️ Error estrategia 1: {e}")
        
        # Estrategia 2: Buscar en scripts JavaScript
        try:
            scripts = driver.find_elements(By.TAG_NAME, 'script')
            for script in scripts:
                content = script.get_attribute('innerHTML')
                if content and ('bstatic.com' in content or 'booking.com' in content):
                    urls_script = re.findall(r'https://[^"\']*bstatic\.com[^"\']*\.jpg[^"\']*', content)
                    for url in urls_script:
                        img_urls.add(url)
        except Exception as e:
            print(f"    ⚠️ Error estrategia 2: {e}")
        
        # Estrategia 3: Generar variaciones de alta resolución
        try:
            base_urls = list(img_urls)
            for url in base_urls:
                if 'bstatic.com' in url and '/max' in url:
                    for size in ['max1920x1440', 'max1600x1200', 'max1280x960', 'max1024x768']:
                        new_url = re.sub(r'/max\d+x\d+/', f'/{size}/', url)
                        img_urls.add(new_url)
        except Exception as e:
            print(f"    ⚠️ Error estrategia 3: {e}")
        
        print(f"    🔗 URLs de imágenes encontradas: {len(img_urls)}")
        
        # Estrategia 4: Descargar imágenes
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.booking.com/'
        }
        
        for idx, url_img in enumerate(list(img_urls)):
            if imagenes_descargadas >= MAX_IMAGES:
                break
            
            try:
                response = requests.get(url_img, timeout=10, headers=headers)
                if response.status_code == 200 and len(response.content) > 5000:
                    hash_img = hashlib.md5(response.content).hexdigest()
                    if hash_img not in hashes_usados:
                        nombre_img = f"hotel_{nombre_limpio}_{imagenes_descargadas+1}.jpg"
                        success, width, height, size_bytes = guardar_imagen(response.content, nombre_img)
                        if success:
                            hashes_usados.add(hash_img)
                            imagenes_descargadas += 1
                            print(f"    ✅ Imagen {imagenes_descargadas}/{MAX_IMAGES}: {nombre_img} ({width}x{height}, {size_bytes/1024:.1f}KB)")
            except Exception:
                continue
        
        # Estrategia 5: Screenshots como fallback
        if imagenes_descargadas < MAX_IMAGES:
            print("    📸 Usando screenshots como fallback...")
            try:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(2)
                
                all_imgs = driver.find_elements(By.TAG_NAME, 'img')
                for img_element in all_imgs:
                    if imagenes_descargadas >= MAX_IMAGES:
                        break
                    
                    try:
                        if img_element.is_displayed():
                            size = img_element.size
                            if size['width'] >= 300 and size['height'] >= 200:
                                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", img_element)
                                time.sleep(0.3)
                                screenshot = img_element.screenshot_as_png
                                
                                hash_img = hashlib.md5(screenshot).hexdigest()
                                if hash_img not in hashes_usados:
                                    nombre_img = f"hotel_{nombre_limpio}_screenshot_{imagenes_descargadas+1}.jpg"
                                    success, width, height, size_bytes = guardar_imagen(screenshot, nombre_img, es_screenshot=True)
                                    if success:
                                        hashes_usados.add(hash_img)
                                        imagenes_descargadas += 1
                                        print(f"    📸 Screenshot {imagenes_descargadas}/{MAX_IMAGES}: {nombre_img} ({width}x{height})")
                    except Exception:
                        continue
            except Exception as e:
                print(f"    ⚠️ Error en screenshots: {e}")
        
        print(f"  ✅ Total imágenes obtenidas: {imagenes_descargadas}")
        return rutas_locales

    def extraer_direccion(self, driver):
        """Extrae la dirección del hotel usando múltiples estrategias"""
        direccion = "Sin dirección"
        try:
            # Estrategia 1: Buscar div con clase específica
            direccion_div = driver.find_elements(By.CSS_SELECTOR, 'div.b99b6ef58f.cb4b7a25d9.b06461926f')
            if direccion_div:
                for line in direccion_div[0].text.split('\n'):
                    if re.search(r'\d{5,6} [A-Za-zÁÉÍÓÚáéíóúñÑ,. ]+', line):
                        direccion = line.strip()
                        break
                if direccion == "Sin dirección":
                    direccion = direccion_div[0].text.strip().split('\n')[0]
            else:
                # Estrategia 2: Buscar span con dirección
                direccion_span = driver.find_elements(By.CSS_SELECTOR, 'span.hp_address_subtitle, span[data-testid="address"]')
                if direccion_span:
                    direccion = direccion_span[0].text.strip()
            
            # Estrategia 3: Buscar en HTML completo
            if direccion == "Sin dirección":
                html = driver.page_source
                match = re.search(r'([A-ZÁÉÍÓÚÑ0-9,\.\- ]+\d{5,6} [A-Za-zÁÉÍÓÚáéíóúñÑ,. ]+)', html)
                if match:
                    direccion = match.group(1).strip()
        except Exception as e:
            print(f"  ⚠️ Error extrayendo dirección: {e}")
        
        return direccion

    def procesar_hotel_individual(self, url, hotel_numero, total_hoteles):
        """Procesa un hotel individual de forma unificada"""
        
        nombre, nombre_carpeta = self.limpiar_nombre_hotel(url)
        print(f"\n{'='*70}")
        print(f"🏨 HOTEL [{hotel_numero:02d}/{total_hoteles:02d}]: {nombre}")
        print(f"🔗 URL: {url[:80]}...")
        print(f"📁 Carpeta: {nombre_carpeta}")
        print(f"{'='*70}")
        
        # Configurar Selenium
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-logging')
        chrome_options.add_argument('--log-level=3')
        
        driver = None
        try:
            print("  🚀 Iniciando navegador...")
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            wait = WebDriverWait(driver, 15)
            
            # Extraer nombre real del hotel
            try:
                nombre_real = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'h2.hp__hotel-name, h1'))).text.strip()
                print(f"  🏨 Nombre real: {nombre_real}")
            except:
                nombre_real = nombre
            
            # Crear carpeta específica
            carpeta_img, nombre_limpio = self.crear_carpeta_hotel(nombre_real)
            
            # Extraer dirección
            print("  📍 Extrayendo dirección...")
            direccion = self.extraer_direccion(driver)
            print(f"  📍 Dirección: {direccion}")
            
            # Extraer amenidades
            html = driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            amenidades = self.extract_amenities_ultra_robust(driver, soup)
            
            # Extraer imágenes
            rutas_locales = self.extract_images_ultra_robust(driver, carpeta_img, nombre_limpio)
            
            # Guardar todo en la base de datos
            print("  💾 Guardando en base de datos...")
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Insertar hotel
            cursor.execute('''
                INSERT OR REPLACE INTO hoteles 
                (nombre, url, direccion, carpeta_imagenes, fecha_procesado, total_imagenes, amenidades_count, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (nombre_real, url, direccion, nombre_carpeta, datetime.now(), len(rutas_locales), len(amenidades), 'completado'))
            
            hotel_id = cursor.lastrowid
            
            # Limpiar datos anteriores
            cursor.execute('DELETE FROM amenidades WHERE hotel_id = ?', (hotel_id,))
            cursor.execute('DELETE FROM imagenes WHERE hotel_id = ?', (hotel_id,))
            
            # Insertar amenidades
            for amenidad in amenidades:
                cursor.execute('INSERT INTO amenidades (hotel_id, amenidad) VALUES (?, ?)', (hotel_id, amenidad))
            
            # Insertar imágenes
            for ruta_local in rutas_locales:
                nombre_archivo = os.path.basename(ruta_local)
                try:
                    # Obtener info de la imagen
                    with Image.open(ruta_local) as img:
                        width, height = img.size
                    size_kb = os.path.getsize(ruta_local) / 1024
                    hash_img = hashlib.md5(open(ruta_local, 'rb').read()).hexdigest()
                    
                    cursor.execute('''
                        INSERT INTO imagenes (hotel_id, nombre_archivo, ruta_completa, ancho, alto, tamaño_kb, hash_imagen)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (hotel_id, nombre_archivo, ruta_local, width, height, size_kb, hash_img))
                except Exception as e:
                    print(f"    ⚠️ Error procesando imagen {ruta_local}: {e}")
            
            conn.commit()
            conn.close()
            
            print(f"  ✅ COMPLETADO:")
            print(f"     📋 {len(amenidades)} amenidades")
            print(f"     🖼️ {len(rutas_locales)} imágenes")
            print(f"     📍 Dirección: {direccion}")
            
            return True
            
        except Exception as e:
            print(f"  ❌ ERROR procesando hotel: {e}")
            traceback.print_exc()
            
            # Guardar error en BD
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO hoteles 
                    (nombre, url, fecha_procesado, estado, error_msg)
                    VALUES (?, ?, ?, ?, ?)
                ''', (nombre, url, datetime.now(), 'error', str(e)[:500]))
                conn.commit()
                conn.close()
            except:
                pass
            
            return False
            
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass

    def generar_reporte_final(self):
        """Genera un reporte final del procesamiento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print(f"\n{'='*80}")
        print("📊 REPORTE FINAL DE PROCESAMIENTO UNIFICADO")
        print(f"{'='*80}")
        
        # Estadísticas generales
        cursor.execute('SELECT COUNT(*) FROM hoteles')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM hoteles WHERE estado = "completado"')
        completados = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM hoteles WHERE estado = "error"')
        errores = cursor.fetchone()[0]
        
        cursor.execute('SELECT SUM(total_imagenes) FROM hoteles WHERE estado = "completado"')
        total_imagenes = cursor.fetchone()[0] or 0
        
        cursor.execute('SELECT SUM(amenidades_count) FROM hoteles WHERE estado = "completado"')
        total_amenidades = cursor.fetchone()[0] or 0
        
        print(f"🏨 HOTELES TOTALES: {total}")
        print(f"✅ COMPLETADOS: {completados} ({completados/total*100:.1f}%)")
        print(f"❌ ERRORES: {errores} ({errores/total*100:.1f}%)")
        print(f"🖼️ IMÁGENES TOTALES: {total_imagenes}")
        print(f"📋 AMENIDADES TOTALES: {total_amenidades}")
        print(f"📊 PROMEDIO POR HOTEL: {total_imagenes/completados:.1f} imágenes, {total_amenidades/completados:.1f} amenidades" if completados > 0 else "📊 PROMEDIO: 0")
        
        # Top hoteles
        print(f"\n🏆 TOP 5 HOTELES CON MÁS DATOS:")
        cursor.execute('''
            SELECT nombre, total_imagenes, amenidades_count, direccion 
            FROM hoteles 
            WHERE estado = "completado" 
            ORDER BY (total_imagenes + amenidades_count) DESC 
            LIMIT 5
        ''')
        
        for i, (nombre, imgs, amenidades, direccion) in enumerate(cursor.fetchall(), 1):
            print(f"   {i}. {nombre[:50]}...")
            print(f"      📷 {imgs} imágenes | 📋 {amenidades} amenidades")
            print(f"      📍 {direccion[:60]}...")
        
        conn.close()
        print(f"{'='*80}\n")

    def ejecutar_procesamiento_completo(self):
        """Ejecuta el procesamiento completo de todos los hoteles"""
        
        print("🏨 PROCESADOR UNIFICADO DE HOTELES")
        print("=" * 60)
        print("Procesando TODOS los hoteles con extracción directa a BD")
        print()
        
        # Cargar URLs
        urls = self.cargar_urls_hoteles()
        if not urls:
            print("❌ Error: No se encontraron URLs válidas en hoteles.txt")
            return
        
        print(f"📋 ENCONTRADOS: {len(urls)} hoteles para procesar")
        print()
        
        # Procesar cada hotel
        exitosos = 0
        fallidos = 0
        tiempo_inicio = time.time()
        
        for i, url in enumerate(urls, 1):
            try:
                if self.procesar_hotel_individual(url, i, len(urls)):
                    exitosos += 1
                else:
                    fallidos += 1
                
                # Pausa entre hoteles
                if i < len(urls):
                    print(f"⏳ Pausa de 3 segundos antes del siguiente hotel...")
                    time.sleep(3)
                    
            except KeyboardInterrupt:
                print(f"\n⏹️ Proceso interrumpido por el usuario en hotel {i}")
                break
            except Exception as e:
                print(f"💥 Error crítico procesando hotel {i}: {e}")
                fallidos += 1
                continue
        
        # Estadísticas finales
        tiempo_total = time.time() - tiempo_inicio
        print(f"\n⏰ TIEMPO TOTAL: {tiempo_total/60:.1f} minutos")
        print(f"✅ EXITOSOS: {exitosos}/{len(urls)}")
        print(f"❌ FALLIDOS: {fallidos}/{len(urls)}")
        
        # Generar reporte detallado
        self.generar_reporte_final()
        
        print("🎉 ¡PROCESAMIENTO UNIFICADO COMPLETADO!")

def main():
    """Función principal"""
    procesador = ProcesadorHotelesUnificado()
    procesador.ejecutar_procesamiento_completo()

if __name__ == "__main__":
    main()
