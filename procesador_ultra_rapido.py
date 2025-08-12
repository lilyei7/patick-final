#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 PROCESADOR ULTRA RÁPIDO DE HOTELES
====================================
OPTIMIZADO PARA VELOCIDAD MÁXIMA conservando:
✅ Imágenes de alta calidad
✅ Amenidades completas
✅ Direcciones precisas
"""

import os
import sys
import time
import sqlite3
import re
import hashlib
import requests
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
import warnings
warnings.filterwarnings("ignore")

class ProcessorUltraRapido:
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.script_dir, 'hoteles_ultra_rapido.db')
        self.imagenes_dir = os.path.join(self.script_dir, 'imagenes_ultra')
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
    def configurar_driver_rapido(self):
        """Configura un driver ultra optimizado para velocidad"""
        chrome_options = Options()
        
        # OPTIMIZACIONES EXTREMAS DE VELOCIDAD
        chrome_options.add_argument('--headless=new')  # Nuevo modo headless más rápido
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-features=VizDisplayCompositor')
        
        # Desactivar elementos que ralentizan
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--disable-images')  # Desactivamos carga de imágenes en navegador
        chrome_options.add_argument('--disable-javascript')  # Lo activaremos solo cuando necesitemos
        chrome_options.add_argument('--disable-css')
        chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--disable-features=TranslateUI')
        chrome_options.add_argument('--disable-iframes')
        chrome_options.add_argument('--disable-popup-blocking')
        
        # Optimizaciones de red
        chrome_options.add_argument('--aggressive-cache-discard')
        chrome_options.add_argument('--disable-background-timer-throttling')
        chrome_options.add_argument('--disable-renderer-backgrounding')
        chrome_options.add_argument('--disable-backgrounding-occluded-windows')
        
        # Configuración de memoria
        chrome_options.add_argument('--memory-pressure-off')
        chrome_options.add_argument('--max_old_space_size=4096')
        
        # Timeouts ultra cortos
        chrome_options.add_argument('--timeout=10000')
        chrome_options.add_argument('--page-load-strategy=eager')
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(15)  # Máximo 15 segundos por página
            self.driver.implicitly_wait(3)  # Máximo 3 segundos esperando elementos
            return True
        except Exception as e:
            print(f"❌ Error configurando driver: {e}")
            return False

    def configurar_base_datos(self):
        """Configura la base de datos optimizada"""
        print("🔧 Configurando base de datos ultra rápida...")
        
        os.makedirs(self.imagenes_dir, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Optimizaciones de SQLite para velocidad
        cursor.execute('PRAGMA journal_mode = WAL')
        cursor.execute('PRAGMA synchronous = NORMAL')
        cursor.execute('PRAGMA cache_size = 10000')
        cursor.execute('PRAGMA temp_store = MEMORY')
        
        # Tabla de hoteles
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hoteles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                direccion TEXT,
                fecha_procesado TIMESTAMP,
                total_imagenes INTEGER DEFAULT 0,
                total_amenidades INTEGER DEFAULT 0,
                tiempo_procesado REAL
            )
        ''')
        
        # Tabla de amenidades con índice
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS amenidades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hotel_id INTEGER,
                amenidad TEXT NOT NULL,
                FOREIGN KEY (hotel_id) REFERENCES hoteles (id)
            )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_amenidades_hotel ON amenidades (hotel_id)')
        
        # Tabla de imágenes con índice
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS imagenes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hotel_id INTEGER,
                nombre_archivo TEXT NOT NULL,
                ancho INTEGER,
                alto INTEGER,
                tamaño_kb REAL,
                hash_imagen TEXT,
                FOREIGN KEY (hotel_id) REFERENCES hoteles (id)
            )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_imagenes_hotel ON imagenes (hotel_id)')
        
        conn.commit()
        conn.close()
        print("✅ Base de datos configurada")

    def extraer_datos_ultra_rapido(self, url):
        """Extrae TODOS los datos de un hotel en UNA SOLA pasada ultra rápida"""
        print(f"  🚀 Cargando página...")
        
        try:
            # Cargar página con timeout corto
            start_time = time.time()
            self.driver.get(url)
            
            # Esperar solo el contenido esencial (máximo 5 segundos)
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except TimeoutException:
                pass  # Continuar aunque no cargue completamente
            
            # Obtener HTML completo de una vez
            html_content = self.driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')
            
            load_time = time.time() - start_time
            print(f"  ⚡ Página cargada en {load_time:.1f}s")
            
            # EXTRACCIÓN PARALELA DE DATOS
            datos = {
                'nombre': self.extraer_nombre_rapido(soup),
                'direccion': self.extraer_direccion_rapida(soup),
                'amenidades': self.extraer_amenidades_rapidas(soup),
                'imagenes_urls': self.extraer_imagenes_urls_rapidas(soup)
            }
            
            return datos
            
        except Exception as e:
            print(f"  ❌ Error extrayendo datos: {e}")
            return None

    def extraer_nombre_rapido(self, soup):
        """Extrae el nombre del hotel de forma ultra rápida"""
        selectores = [
            'h1[data-testid="title"]',
            'h1.pp-header__title',
            'h1#hp_hotel_name',
            'h1[class*="title"]',
            '.property-title h1',
            'h1'
        ]
        
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                nombre = elemento.get_text(strip=True)
                if len(nombre) > 5:
                    return nombre
        
        return "Hotel Booking"

    def extraer_direccion_rapida(self, soup):
        """Extrae la dirección de forma ultra rápida"""
        selectores = [
            '[data-testid="address"]',
            '.hp_address_subtitle',
            '.hotel_address',
            '.property_address',
            '[class*="address"]',
            'span[data-node_tt_id="location_score_tooltip"]'
        ]
        
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                direccion = elemento.get_text(strip=True)
                if len(direccion) > 10:
                    return direccion
        
        return "Dirección no disponible"

    def extraer_amenidades_rapidas(self, soup):
        """Extrae amenidades con 4 estrategias ultra rápidas"""
        amenidades = set()
        
        # Estrategia 1: Data attributes
        for elem in soup.find_all(attrs={"data-testid": re.compile(r"facility|amenity|feature")}):
            texto = elem.get_text(strip=True)
            if texto and len(texto) < 50:
                amenidades.add(texto)
        
        # Estrategia 2: Clases específicas
        selectores_clase = [
            '.bui-list__item', '.facility-list__item', '.amenity-item',
            '.property-highlight__content', '.important_facility'
        ]
        for selector in selectores_clase:
            for elem in soup.select(selector):
                texto = elem.get_text(strip=True)
                if texto and 3 < len(texto) < 50:
                    amenidades.add(texto)
        
        # Estrategia 3: Texto con palabras clave
        palabras_clave = ['wifi', 'pool', 'gym', 'spa', 'restaurant', 'bar', 'parking', 'breakfast', 'room service', 'air conditioning']
        texto_completo = soup.get_text().lower()
        for palabra in palabras_clave:
            if palabra in texto_completo:
                amenidades.add(palabra.title())
        
        # Estrategia 4: Listas estructuradas
        for lista in soup.find_all(['ul', 'ol']):
            items = lista.find_all('li')[:10]  # Máximo 10 items por lista
            for item in items:
                texto = item.get_text(strip=True)
                if texto and 3 < len(texto) < 40:
                    amenidades.add(texto)
        
        return list(amenidades)[:50]  # Máximo 50 amenidades

    def extraer_imagenes_urls_rapidas(self, soup):
        """Extrae URLs de imágenes de forma ultra rápida"""
        urls_imagenes = []
        
        # Buscar imágenes en el HTML
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
            if src and 'booking.com' in src and any(size in src for size in ['1024', '1280', '1920']):
                # Convertir a alta resolución
                url_hd = src.replace('max300', 'max1024').replace('max400', 'max1024')
                if url_hd not in urls_imagenes:
                    urls_imagenes.append(url_hd)
                    if len(urls_imagenes) >= 15:  # Máximo 15 imágenes
                        break
        
        return urls_imagenes

    def descargar_imagenes_paralelo(self, urls_imagenes, hotel_id, nombre_hotel):
        """Descarga imágenes en paralelo para máxima velocidad"""
        if not urls_imagenes:
            return []
        
        print(f"  📷 Descargando {len(urls_imagenes)} imágenes en paralelo...")
        
        nombre_limpio = re.sub(r'[^\w\s-]', '', nombre_hotel)[:30]
        nombre_limpio = re.sub(r'[-\s]+', '_', nombre_limpio)
        
        carpeta_hotel = os.path.join(self.imagenes_dir, f"hotel_{hotel_id}_{nombre_limpio}")
        os.makedirs(carpeta_hotel, exist_ok=True)
        
        imagenes_info = []
        
        def descargar_imagen(args):
            idx, url = args
            try:
                response = self.session.get(url, timeout=10, stream=True)
                if response.status_code == 200:
                    # Validar que es una imagen
                    img = Image.open(BytesIO(response.content))
                    ancho, alto = img.size
                    
                    # Solo guardar imágenes de buena calidad
                    if ancho >= 800 and alto >= 400:
                        tamaño_kb = len(response.content) / 1024
                        hash_img = hashlib.md5(response.content).hexdigest()[:12]
                        
                        nombre_archivo = f"hotel_{nombre_limpio}_{idx+1}.jpg"
                        ruta_completa = os.path.join(carpeta_hotel, nombre_archivo)
                        
                        with open(ruta_completa, 'wb') as f:
                            f.write(response.content)
                        
                        return {
                            'nombre_archivo': nombre_archivo,
                            'ancho': ancho,
                            'alto': alto,
                            'tamaño_kb': tamaño_kb,
                            'hash_imagen': hash_img
                        }
            except Exception:
                pass
            return None
        
        # Descargar en paralelo con máximo 5 hilos
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(descargar_imagen, (i, url)) for i, url in enumerate(urls_imagenes)]
            
            for future in as_completed(futures, timeout=30):
                try:
                    resultado = future.result()
                    if resultado:
                        imagenes_info.append(resultado)
                        print(f"    ✅ Imagen {len(imagenes_info)}: {resultado['nombre_archivo']} ({resultado['ancho']}x{resultado['alto']}, {resultado['tamaño_kb']:.1f}KB)")
                except Exception:
                    continue
        
        return imagenes_info

    def guardar_datos_bd(self, hotel_id, datos, imagenes_info, tiempo_procesado):
        """Guarda todos los datos de una vez en la BD"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Actualizar hotel
            cursor.execute('''
                UPDATE hoteles 
                SET direccion = ?, total_imagenes = ?, total_amenidades = ?, tiempo_procesado = ?
                WHERE id = ?
            ''', (datos['direccion'], len(imagenes_info), len(datos['amenidades']), tiempo_procesado, hotel_id))
            
            # Insertar amenidades en lote
            if datos['amenidades']:
                amenidades_data = [(hotel_id, amenidad) for amenidad in datos['amenidades']]
                cursor.executemany('INSERT INTO amenidades (hotel_id, amenidad) VALUES (?, ?)', amenidades_data)
            
            # Insertar imágenes en lote
            if imagenes_info:
                imagenes_data = [
                    (hotel_id, img['nombre_archivo'], img['ancho'], img['alto'], img['tamaño_kb'], img['hash_imagen'])
                    for img in imagenes_info
                ]
                cursor.executemany('''
                    INSERT INTO imagenes (hotel_id, nombre_archivo, ancho, alto, tamaño_kb, hash_imagen) 
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', imagenes_data)
            
            conn.commit()
            
        except Exception as e:
            print(f"  ❌ Error guardando en BD: {e}")
            conn.rollback()
        finally:
            conn.close()

    def procesar_hotel_ultra_rapido(self, url, hotel_num, total_hoteles):
        """Procesa un hotel completo de forma ultra rápida"""
        tiempo_inicio = time.time()
        
        # Extraer nombre del hotel desde URL
        nombre_hotel = self.extraer_nombre_url(url)
        
        print(f"\n{'='*70}")
        print(f"🏨 HOTEL [{hotel_num:02d}/{total_hoteles:02d}]: {nombre_hotel}")
        print(f"🔗 URL: {url[:80]}...")
        print(f"{'='*70}")
        
        # Insertar hotel en BD
        hotel_id = self.insertar_hotel_bd(nombre_hotel, url)
        if not hotel_id:
            print("  ❌ Error insertando hotel")
            return False
        
        try:
            # EXTRACCIÓN ULTRA RÁPIDA
            datos = self.extraer_datos_ultra_rapido(url)
            if not datos:
                return False
            
            print(f"  🏨 Nombre real: {datos['nombre']}")
            print(f"  📍 Dirección: {datos['direccion']}")
            print(f"  ✅ Amenidades encontradas: {len(datos['amenidades'])}")
            
            # DESCARGA DE IMÁGENES EN PARALELO
            imagenes_info = self.descargar_imagenes_paralelo(datos['imagenes_urls'], hotel_id, datos['nombre'])
            print(f"  ✅ Total imágenes obtenidas: {len(imagenes_info)}")
            
            # GUARDAR TODO EN BD
            tiempo_procesado = time.time() - tiempo_inicio
            self.guardar_datos_bd(hotel_id, datos, imagenes_info, tiempo_procesado)
            
            print(f"  ✅ COMPLETADO EN {tiempo_procesado:.1f}s:")
            print(f"     📋 {len(datos['amenidades'])} amenidades")
            print(f"     🖼️ {len(imagenes_info)} imágenes")
            print(f"     📍 {datos['direccion']}")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error procesando hotel: {e}")
            return False

    def extraer_nombre_url(self, url):
        """Extrae nombre del hotel desde la URL"""
        try:
            match = re.search(r'/hotel/[a-z]{2}/([^.]+)\.', url)
            if match:
                nombre = match.group(1).replace('-', ' ').title()
                return nombre
            return f"Hotel_{int(time.time())}"
        except:
            return f"Hotel_{int(time.time())}"

    def insertar_hotel_bd(self, nombre, url):
        """Inserta hotel en BD y retorna ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO hoteles (nombre, url, fecha_procesado)
                VALUES (?, ?, ?)
            ''', (nombre, url, datetime.now()))
            
            cursor.execute('SELECT id FROM hoteles WHERE url = ?', (url,))
            hotel_id = cursor.fetchone()
            
            conn.commit()
            conn.close()
            
            return hotel_id[0] if hotel_id else None
            
        except Exception as e:
            conn.close()
            print(f"❌ Error insertando hotel: {e}")
            return None

    def cargar_urls_hoteles(self):
        """Carga URLs desde hoteles.txt"""
        hoteles_file = os.path.join(self.script_dir, 'hoteles.txt')
        urls = []
        
        try:
            with open(hoteles_file, 'r', encoding='utf-8') as f:
                for linea in f:
                    linea = linea.strip()
                    if linea and 'booking.com/hotel' in linea:
                        urls.append(linea)
            return urls
        except Exception as e:
            print(f"❌ Error cargando URLs: {e}")
            return []

    def generar_reporte_ultra_rapido(self):
        """Genera reporte final optimizado"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print(f"\n{'='*80}")
        print("📊 REPORTE FINAL ULTRA RÁPIDO")
        print(f"{'='*80}")
        
        cursor.execute('SELECT COUNT(*) FROM hoteles')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT SUM(total_imagenes), SUM(total_amenidades), AVG(tiempo_procesado) FROM hoteles')
        stats = cursor.fetchone()
        total_imgs, total_amenidades, tiempo_promedio = stats
        
        print(f"🏨 HOTELES PROCESADOS: {total}")
        print(f"🖼️ IMÁGENES TOTALES: {total_imgs or 0}")
        print(f"📋 AMENIDADES TOTALES: {total_amenidades or 0}")
        print(f"⚡ TIEMPO PROMEDIO: {tiempo_promedio:.1f}s por hotel" if tiempo_promedio else "⚡ TIEMPO PROMEDIO: 0s")
        print(f"📊 PROMEDIO POR HOTEL: {(total_imgs or 0)/total:.1f} imágenes, {(total_amenidades or 0)/total:.1f} amenidades")
        
        # Top hoteles
        print(f"\n🏆 TOP 5 HOTELES CON MÁS DATOS:")
        cursor.execute('''
            SELECT nombre, total_imagenes, total_amenidades, direccion
            FROM hoteles 
            ORDER BY (total_imagenes + total_amenidades) DESC 
            LIMIT 5
        ''')
        
        for i, (nombre, imgs, amenidades, direccion) in enumerate(cursor.fetchall(), 1):
            print(f"   {i}. {nombre[:50]}...")
            print(f"      📷 {imgs} imágenes | 📋 {amenidades} amenidades")
            print(f"      📍 {direccion[:60]}...")
        
        conn.close()
        print(f"{'='*80}")

    def run(self):
        """Ejecuta el procesador ultra rápido"""
        print("🚀 PROCESADOR ULTRA RÁPIDO DE HOTELES")
        print("=" * 60)
        print("OPTIMIZADO PARA VELOCIDAD MÁXIMA")
        print()
        
        # Configurar
        self.configurar_base_datos()
        
        if not self.configurar_driver_rapido():
            print("❌ Error configurando driver")
            return
        
        # Cargar URLs
        urls = self.cargar_urls_hoteles()
        if not urls:
            print("❌ No se encontraron URLs")
            return
        
        print(f"📋 ENCONTRADOS: {len(urls)} hoteles para procesar")
        
        # Procesar hoteles
        exitosos = 0
        tiempo_inicio = time.time()
        
        try:
            for i, url in enumerate(urls, 1):
                try:
                    if self.procesar_hotel_ultra_rapido(url, i, len(urls)):
                        exitosos += 1
                    
                    # Pausa mínima entre hoteles
                    if i < len(urls):
                        print(f"⏳ Pausa de 1 segundo...")
                        time.sleep(1)
                        
                except KeyboardInterrupt:
                    print(f"\n⏹️ Proceso interrumpido por el usuario en hotel {i}")
                    break
                except Exception as e:
                    print(f"❌ Error crítico en hotel {i}: {e}")
                    continue
        
        finally:
            if self.driver:
                self.driver.quit()
        
        # Estadísticas finales
        tiempo_total = time.time() - tiempo_inicio
        print(f"\n⏰ TIEMPO TOTAL: {tiempo_total/60:.1f} minutos")
        print(f"✅ EXITOSOS: {exitosos}/{len(urls)}")
        print(f"❌ FALLIDOS: {len(urls) - exitosos}/{len(urls)}")
        
        self.generar_reporte_ultra_rapido()
        
        print("🎉 ¡PROCESAMIENTO ULTRA RÁPIDO COMPLETADO!")

if __name__ == "__main__":
    processor = ProcessorUltraRapido()
    processor.run()
