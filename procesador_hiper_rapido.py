#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⚡ PROCESADOR HIPER RÁPIDO DE HOTELES (SIN NAVEGADOR)
===================================================
EXTRACCIÓN ULTRA VELOCE usando solo requests + BeautifulSoup
✅ Imágenes HD    ✅ Amenidades    ✅ Direcciones    ✅ 10x MÁS RÁPIDO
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
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
import warnings
warnings.filterwarnings("ignore")

class ProcessorHiperRapido:
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.script_dir, 'hoteles_hiper_rapido.db')
        self.imagenes_dir = os.path.join(self.script_dir, 'imagenes_hiper')
        
        # Session ultra optimizada
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Pool de conexiones para velocidad máxima
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10,
            pool_maxsize=20,
            max_retries=2
        )
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)

    def configurar_base_datos(self):
        """Configura BD con optimizaciones extremas"""
        print("⚡ Configurando base de datos hiper rápida...")
        
        os.makedirs(self.imagenes_dir, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # OPTIMIZACIONES EXTREMAS SQLite
        cursor.execute('PRAGMA journal_mode = MEMORY')  # Máxima velocidad
        cursor.execute('PRAGMA synchronous = OFF')       # Sin sincronización
        cursor.execute('PRAGMA cache_size = 50000')      # Caché gigante
        cursor.execute('PRAGMA temp_store = MEMORY')     # Todo en memoria
        cursor.execute('PRAGMA mmap_size = 268435456')   # 256MB mmap
        
        # Tablas optimizadas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hoteles (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                direccion TEXT,
                fecha_procesado TIMESTAMP,
                total_imagenes INTEGER DEFAULT 0,
                total_amenidades INTEGER DEFAULT 0,
                tiempo_procesado REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS amenidades (
                id INTEGER PRIMARY KEY,
                hotel_id INTEGER,
                amenidad TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS imagenes (
                id INTEGER PRIMARY KEY,
                hotel_id INTEGER,
                nombre_archivo TEXT NOT NULL,
                ancho INTEGER,
                alto INTEGER,
                tamaño_kb REAL,
                hash_imagen TEXT
            )
        ''')
        
        # Índices para velocidad
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_hotel_url ON hoteles (url)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_amenidades_hotel ON amenidades (hotel_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_imagenes_hotel ON imagenes (hotel_id)')
        
        conn.commit()
        conn.close()
        print("✅ BD configurada para velocidad máxima")

    def extraer_datos_hiper_rapido(self, url):
        """Extrae TODOS los datos en UNA petición HTTP ultra rápida"""
        print(f"  ⚡ Descargando HTML...")
        
        try:
            # Petición HTTP ultra rápida (timeout 8 segundos máximo)
            start_time = time.time()
            response = self.session.get(url, timeout=8)
            response.raise_for_status()
            
            # Parse HTML ultra rápido
            soup = BeautifulSoup(response.content, 'html.parser')
            load_time = time.time() - start_time
            print(f"  🚀 HTML descargado y parseado en {load_time:.1f}s")
            
            # EXTRACCIÓN SIMULTÁNEA de todos los datos
            datos = {
                'nombre': self.extraer_nombre_hiper_rapido(soup),
                'direccion': self.extraer_direccion_hiper_rapida(soup),
                'amenidades': self.extraer_amenidades_hiper_rapidas(soup),
                'imagenes_urls': self.extraer_imagenes_hiper_rapidas(soup, url)
            }
            
            return datos
            
        except requests.RequestException as e:
            print(f"  ❌ Error de red: {e}")
            return None
        except Exception as e:
            print(f"  ❌ Error procesando: {e}")
            return None

    def extraer_nombre_hiper_rapido(self, soup):
        """Extrae nombre con selectors ultra optimizados"""
        # Selectors ordenados por velocidad de búsqueda
        for selector in ['h1[data-testid="title"]', 'h1#hp_hotel_name', 'h1.pp-header__title', 'h1']:
            elem = soup.select_one(selector)
            if elem:
                nombre = elem.get_text(strip=True)
                if len(nombre) > 5:
                    return nombre[:100]  # Limitar longitud
        return "Hotel Booking"

    def extraer_direccion_hiper_rapida(self, soup):
        """Extrae dirección con búsqueda optimizada"""
        # Búsqueda por atributos específicos (más rápido)
        for attr, pattern in [
            ('data-testid', 'address'),
            ('class', 'hp_address_subtitle'),
            ('class', 'hotel_address'),
            ('class', 'property_address')
        ]:
            elem = soup.find(attrs={attr: re.compile(pattern, re.I)})
            if elem:
                direccion = elem.get_text(strip=True)
                if len(direccion) > 10:
                    return direccion[:200]
        
        # Búsqueda de texto que parezca dirección
        texto = soup.get_text()
        direccion_match = re.search(r'[A-Z][^.!?]*\d+[^.!?]*(?:México|Mexico|MX)[^.!?]*', texto)
        if direccion_match:
            return direccion_match.group(0)[:200]
        
        return "Dirección no disponible"

    def extraer_amenidades_hiper_rapidas(self, soup):
        """Extrae amenidades con algoritmo ultra optimizado"""
        amenidades = set()
        
        # ESTRATEGIA 1: Búsqueda por data-testid (más específico)
        for elem in soup.find_all(attrs={"data-testid": re.compile(r"facility|amenity|feature", re.I)}):
            texto = elem.get_text(strip=True)
            if 3 < len(texto) < 40:
                amenidades.add(texto)
        
        # ESTRATEGIA 2: Clases comunes de amenidades
        for clase in ['.bui-list__item', '.facility-list__item', '.amenity-item', '.important_facility']:
            for elem in soup.select(clase):
                texto = elem.get_text(strip=True)
                if 3 < len(texto) < 40 and not any(word in texto.lower() for word in ['más', 'ver', 'todo', 'mostrar']):
                    amenidades.add(texto)
                if len(amenidades) >= 60:  # Límite para velocidad
                    break
        
        # ESTRATEGIA 3: Palabras clave específicas en HTML
        amenidades_comunes = [
            'Wi-Fi gratuito', 'WiFi gratis', 'Internet gratuito',
            'Piscina', 'Alberca', 'Pool', 'Gimnasio', 'Gym', 'Fitness',
            'Spa', 'Masajes', 'Sauna', 'Jacuzzi',
            'Restaurante', 'Restaurant', 'Bar', 'Cafetería',
            'Estacionamiento gratuito', 'Parking gratuito', 'Aparcamiento',
            'Desayuno incluido', 'Breakfast', 'Aire acondicionado', 'A/C',
            'Servicio a la habitación', 'Room service', 'Recepción 24 horas',
            'Centro de negocios', 'Business center', 'Lavandería',
            'Terraza', 'Balcón', 'Vista al mar', 'Vista a la ciudad',
            'Transporte al aeropuerto', 'Airport shuttle', 'Consejería'
        ]
        
        texto_html = soup.get_text().lower()
        for amenidad in amenidades_comunes:
            if amenidad.lower() in texto_html:
                amenidades.add(amenidad)
            if len(amenidades) >= 50:
                break
        
        # ESTRATEGIA 4: Listas estructuradas (solo primeras 5 listas)
        for lista in soup.find_all(['ul', 'ol'])[:5]:
            for item in lista.find_all('li')[:8]:  # Máximo 8 items por lista
                texto = item.get_text(strip=True)
                if 3 < len(texto) < 35:
                    amenidades.add(texto)
        
        return list(amenidades)[:45]  # Máximo 45 amenidades

    def extraer_imagenes_hiper_rapidas(self, soup, url_base):
        """Extrae URLs de imágenes con algoritmo hiper optimizado"""
        urls_imagenes = []
        
        # Extraer dominio base para URLs relativas
        dominio = 'https://cf.bstatic.com'
        
        # BÚSQUEDA ULTRA RÁPIDA de imágenes
        for img in soup.find_all('img', limit=50):  # Límite para velocidad
            src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
            if src:
                # Convertir URL relativa a absoluta
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    src = dominio + src
                
                # Filtrar solo imágenes de Booking de alta calidad
                if 'booking.com' in src or 'bstatic.com' in src:
                    # Convertir a máxima resolución disponible
                    src_hd = src
                    for old, new in [
                        ('max300', 'max1024'), ('max400', 'max1024'), 
                        ('max500', 'max1024'), ('max600', 'max1024'),
                        ('square60', 'max1024'), ('square200', 'max1024')
                    ]:
                        src_hd = src_hd.replace(old, new)
                    
                    if src_hd not in urls_imagenes:
                        urls_imagenes.append(src_hd)
                        if len(urls_imagenes) >= 20:  # Máximo 20 URLs
                            break
        
        return urls_imagenes

    def descargar_imagenes_hiper_rapido(self, urls_imagenes, hotel_id, nombre_hotel):
        """Descarga imágenes en paralelo EXTREMO"""
        if not urls_imagenes:
            return []
        
        print(f"  📷 Descargando {len(urls_imagenes)} imágenes (paralelo x8)...")
        
        # Nombre de carpeta optimizado
        nombre_limpio = re.sub(r'[^\w\s-]', '', nombre_hotel)[:25]
        nombre_limpio = re.sub(r'[-\s]+', '_', nombre_limpio)
        
        carpeta_hotel = os.path.join(self.imagenes_dir, f"hotel_{hotel_id}_{nombre_limpio}")
        os.makedirs(carpeta_hotel, exist_ok=True)
        
        imagenes_info = []
        
        def descargar_imagen_hiper_rapida(args):
            idx, url = args
            try:
                # Descarga ultra rápida (timeout 5s)
                response = self.session.get(url, timeout=5, stream=True)
                if response.status_code == 200:
                    content = response.content
                    
                    # Validación rápida de imagen
                    try:
                        img = Image.open(BytesIO(content))
                        ancho, alto = img.size
                        
                        # Filtro de calidad mínima
                        if ancho >= 500 and alto >= 300:
                            tamaño_kb = len(content) / 1024
                            hash_img = hashlib.md5(content).hexdigest()[:10]
                            
                            nombre_archivo = f"hotel_{nombre_limpio}_{idx+1}.jpg"
                            ruta_completa = os.path.join(carpeta_hotel, nombre_archivo)
                            
                            # Escritura directa (sin with)
                            f = open(ruta_completa, 'wb')
                            f.write(content)
                            f.close()
                            
                            return {
                                'nombre_archivo': nombre_archivo,
                                'ancho': ancho,
                                'alto': alto,
                                'tamaño_kb': round(tamaño_kb, 1),
                                'hash_imagen': hash_img
                            }
                    except:
                        pass
            except:
                pass
            return None
        
        # DESCARGA PARALELA EXTREMA (8 hilos simultáneos)
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = {executor.submit(descargar_imagen_hiper_rapida, (i, url)): i for i, url in enumerate(urls_imagenes)}
            
            for future in as_completed(futures, timeout=25):
                try:
                    resultado = future.result()
                    if resultado:
                        imagenes_info.append(resultado)
                        print(f"    ✅ Imagen {len(imagenes_info)}: {resultado['ancho']}x{resultado['alto']}, {resultado['tamaño_kb']}KB")
                        if len(imagenes_info) >= 15:  # Máximo 15 imágenes
                            break
                except:
                    continue
        
        return imagenes_info

    def guardar_datos_bd_hiper_rapido(self, hotel_id, datos, imagenes_info, tiempo_procesado):
        """Guarda datos con transacción ultra optimizada"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # TRANSACCIÓN ÚNICA para todo
            cursor.execute('BEGIN IMMEDIATE')
            
            # Actualizar hotel
            cursor.execute('''
                UPDATE hoteles 
                SET direccion = ?, total_imagenes = ?, total_amenidades = ?, tiempo_procesado = ?
                WHERE id = ?
            ''', (datos['direccion'], len(imagenes_info), len(datos['amenidades']), tiempo_procesado, hotel_id))
            
            # Insertar amenidades en lote ultra rápido
            if datos['amenidades']:
                cursor.executemany('INSERT INTO amenidades (hotel_id, amenidad) VALUES (?, ?)', 
                                 [(hotel_id, amenidad) for amenidad in datos['amenidades']])
            
            # Insertar imágenes en lote
            if imagenes_info:
                cursor.executemany('''INSERT INTO imagenes (hotel_id, nombre_archivo, ancho, alto, tamaño_kb, hash_imagen) VALUES (?, ?, ?, ?, ?, ?)''',
                                 [(hotel_id, img['nombre_archivo'], img['ancho'], img['alto'], img['tamaño_kb'], img['hash_imagen']) for img in imagenes_info])
            
            cursor.execute('COMMIT')
            
        except Exception as e:
            cursor.execute('ROLLBACK')
            print(f"  ❌ Error BD: {e}")
        finally:
            conn.close()

    def procesar_hotel_hiper_rapido(self, url, hotel_num, total_hoteles):
        """Procesa hotel completo HIPER RÁPIDO"""
        tiempo_inicio = time.time()
        
        nombre_hotel = self.extraer_nombre_url(url)
        
        print(f"\n{'='*70}")
        print(f"⚡ HOTEL [{hotel_num:02d}/{total_hoteles:02d}]: {nombre_hotel}")
        print(f"🔗 URL: {url[:75]}...")
        print(f"{'='*70}")
        
        # Insertar en BD
        hotel_id = self.insertar_hotel_bd(nombre_hotel, url)
        if not hotel_id:
            print("  ❌ Error insertando hotel")
            return False
        
        try:
            # EXTRACCIÓN HIPER RÁPIDA
            datos = self.extraer_datos_hiper_rapido(url)
            if not datos:
                return False
            
            print(f"  🏨 Nombre: {datos['nombre'][:60]}...")
            print(f"  📍 Dirección: {datos['direccion'][:60]}...")
            print(f"  📋 Amenidades: {len(datos['amenidades'])}")
            
            # DESCARGA HIPER RÁPIDA
            imagenes_info = self.descargar_imagenes_hiper_rapido(datos['imagenes_urls'], hotel_id, datos['nombre'])
            
            # GUARDAR TODO
            tiempo_procesado = time.time() - tiempo_inicio
            self.guardar_datos_bd_hiper_rapido(hotel_id, datos, imagenes_info, tiempo_procesado)
            
            print(f"  🎉 COMPLETADO EN {tiempo_procesado:.1f}s - {len(datos['amenidades'])} amenidades, {len(imagenes_info)} imágenes")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return False

    def extraer_nombre_url(self, url):
        """Extrae nombre desde URL"""
        match = re.search(r'/hotel/[a-z]{2}/([^.]+)\.', url)
        if match:
            return match.group(1).replace('-', ' ').title()[:50]
        return f"Hotel_{int(time.time())}"

    def insertar_hotel_bd(self, nombre, url):
        """Inserta hotel ultra rápido"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT OR IGNORE INTO hoteles (nombre, url, fecha_procesado) VALUES (?, ?, ?)',
                         (nombre, url, datetime.now()))
            cursor.execute('SELECT id FROM hoteles WHERE url = ?', (url,))
            hotel_id = cursor.fetchone()
            conn.commit()
            conn.close()
            return hotel_id[0] if hotel_id else None
        except Exception as e:
            conn.close()
            return None

    def cargar_urls_hoteles(self):
        """Carga URLs optimizado"""
        hoteles_file = os.path.join(self.script_dir, 'hoteles.txt')
        try:
            with open(hoteles_file, 'r', encoding='utf-8') as f:
                return [linea.strip() for linea in f if linea.strip() and 'booking.com/hotel' in linea]
        except:
            return []

    def generar_reporte_hiper_rapido(self):
        """Reporte optimizado"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print(f"\n{'='*80}")
        print("🚀 REPORTE HIPER RÁPIDO")
        print(f"{'='*80}")
        
        cursor.execute('SELECT COUNT(*), SUM(total_imagenes), SUM(total_amenidades), AVG(tiempo_procesado) FROM hoteles')
        total, imgs, amenidades, tiempo_avg = cursor.fetchone()
        
        print(f"⚡ HOTELES: {total} | 🖼️ IMÁGENES: {imgs or 0} | 📋 AMENIDADES: {amenidades or 0}")
        print(f"🚀 VELOCIDAD: {tiempo_avg:.1f}s promedio por hotel")
        print(f"📊 PROMEDIO: {(imgs or 0)/total:.1f} imágenes, {(amenidades or 0)/total:.1f} amenidades por hotel")
        
        print(f"\n🏆 TOP 3 HOTELES:")
        cursor.execute('SELECT nombre, total_imagenes, total_amenidades FROM hoteles ORDER BY (total_imagenes + total_amenidades) DESC LIMIT 3')
        for i, (nombre, imgs, amenidades) in enumerate(cursor.fetchall(), 1):
            print(f"   {i}. {nombre[:45]}... | 📷{imgs} 📋{amenidades}")
        
        conn.close()
        print(f"{'='*80}")

    def run(self):
        """Ejecutor principal HIPER RÁPIDO"""
        print("⚡ PROCESADOR HIPER RÁPIDO DE HOTELES")
        print("=" * 50)
        print("🚀 SIN NAVEGADOR - REQUESTS PURO - 10x MÁS RÁPIDO")
        print()
        
        # Configurar
        self.configurar_base_datos()
        
        # Cargar URLs
        urls = self.cargar_urls_hoteles()
        if not urls:
            print("❌ No se encontraron URLs en hoteles.txt")
            return
        
        print(f"📋 ENCONTRADOS: {len(urls)} hoteles")
        
        # PROCESAMIENTO HIPER RÁPIDO
        exitosos = 0
        tiempo_inicio = time.time()
        
        try:
            for i, url in enumerate(urls, 1):
                try:
                    if self.procesar_hotel_hiper_rapido(url, i, len(urls)):
                        exitosos += 1
                    
                    # Pausa mínima
                    if i < len(urls):
                        time.sleep(0.5)  # Solo 0.5 segundos!
                        
                except KeyboardInterrupt:
                    print(f"\n⏹️ Interrumpido en hotel {i}")
                    break
                except Exception as e:
                    print(f"❌ Error en hotel {i}: {e}")
                    continue
        
        finally:
            self.session.close()
        
        # REPORTE FINAL
        tiempo_total = time.time() - tiempo_inicio
        print(f"\n⚡ TIEMPO TOTAL: {tiempo_total/60:.1f} minutos")
        print(f"✅ EXITOSOS: {exitosos}/{len(urls)} ({exitosos/len(urls)*100:.1f}%)")
        print(f"🚀 VELOCIDAD: {tiempo_total/exitosos:.1f}s por hotel" if exitosos > 0 else "")
        
        self.generar_reporte_hiper_rapido()
        print("🎉 ¡PROCESAMIENTO HIPER RÁPIDO COMPLETADO!")

if __name__ == "__main__":
    processor = ProcessorHiperRapido()
    processor.run()
