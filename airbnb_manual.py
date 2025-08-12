# -*- coding: utf-8 -*-
import time
import os
import json
import sqlite3
import glob
import re
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import google.generativeai as genai

class CreadorAnunciosAirbnb:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.api_key = "AIzaSyDkxQbKk0k7N63PU02XDOhW4Q0mb2yUC54"
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")
    
    def configurar_driver_stealth(self):
        """Configuración del driver con máxima protección anti-detección"""
        print("Paso 1: Configurando Chrome WebDriver (modo stealth)...")
        
        chrome_options = Options()
        
        # Opciones básicas de stealth
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Configuraciones adicionales anti-detección
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-images")
        chrome_options.add_argument("--disable-javascript")  # Temporalmente para evitar detección
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")
        
        # Configuraciones de ventana
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--start-maximized")
        
        # Preferencias
        prefs = {
            "profile.default_content_setting_values": {
                "notifications": 2,
                "media_stream": 2,
            },
            "profile.managed_default_content_settings": {
                "images": 2
            }
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Scripts avanzados anti-detección
            stealth_js = """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['es-ES', 'es', 'en'],
                });
                
                Object.defineProperty(navigator, 'platform', {
                    get: () => 'Win32',
                });
                
                window.chrome = {
                    runtime: {},
                };
            """
            
            self.driver.execute_script(stealth_js)
            self.wait = WebDriverWait(self.driver, 30)
            
            print("✓ Driver stealth configurado exitosamente")
            return True
            
        except Exception as e:
            print(f"✗ Error al configurar driver stealth: {e}")
            return False
    
    def configurar_driver_manual(self):
        """Configuración mínima para navegación manual"""
        print("Paso 1: Configurando Chrome WebDriver (modo manual)...")
        
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 30)
            
            print("✓ Driver manual configurado exitosamente")
            print("! MODO MANUAL ACTIVADO - Navegación asistida")
            return True
            
        except Exception as e:
            print(f"✗ Error al configurar driver manual: {e}")
            return False
    
    def modo_manual_asistido(self):
        """Modo donde el usuario navega manualmente con asistencia del script"""
        print("\n=== MODO MANUAL ASISTIDO ===")
        print("El script te guiará paso a paso. Sigue las instrucciones en pantalla.")
        
        try:
            # Paso 1: Abrir Airbnb
            print("\n1. Abriendo Airbnb...")
            self.driver.get("https://www.airbnb.com")
            time.sleep(3)
            
            # Cargar cookies si existen
            if os.path.exists("cookies.json"):
                print("2. Cargando cookies...")
                try:
                    with open("cookies.json", "r") as f:
                        cookies = json.load(f)
                    
                    for cookie in cookies:
                        try:
                            self.driver.add_cookie(cookie)
                        except:
                            continue
                    
                    self.driver.refresh()
                    time.sleep(3)
                    print("✓ Cookies cargadas")
                except:
                    print("! Error cargando cookies")
            
            # Obtener datos del hotel
            print("\n3. Obteniendo datos del hotel...")
            datos_hotel = self.obtener_datos_hotel()
            if not datos_hotel:
                print("✗ No se pudieron obtener datos del hotel")
                return False
            
            print(f"✓ Hotel seleccionado: {datos_hotel['nombre']}")
            print(f"  Ubicación: {datos_hotel['ciudad']}, {datos_hotel['pais']}")
            
            # Instrucciones manuales
            print("\n4. INSTRUCCIONES MANUALES:")
            print("   a) En el navegador que se abrió, inicia sesión en Airbnb si no lo has hecho")
            print("   b) Ve a 'Anuncia tu alojamiento' o 'Become a Host'")
            print("   c) Sigue el proceso hasta llegar a la configuración de la propiedad")
            
            input("\nPresiona Enter cuando hayas iniciado el proceso de creación de anuncio...")
            
            # Ayudar con los datos
            print("\n5. DATOS DEL HOTEL PARA USAR:")
            print(f"   - Nombre: {datos_hotel['nombre']}")
            print(f"   - Dirección: {datos_hotel['direccion']}")
            print(f"   - Ciudad: {datos_hotel['ciudad']}")
            print(f"   - País: {datos_hotel['pais']}")
            
            # Generar título y descripción con IA
            print("\n6. Generando contenido con IA...")
            titulo, descripcion = self.generar_titulo_descripcion(datos_hotel)
            
            print(f"\n   TÍTULO SUGERIDO:")
            print(f"   {titulo}")
            print(f"\n   DESCRIPCIÓN SUGERIDA:")
            print(f"   {descripcion}")
            
            print("\n7. Copia y pega el título y descripción en los campos correspondientes")
            
            input("\nPresiona Enter cuando hayas completado el anuncio...")
            
            print("✓ Proceso manual completado exitosamente")
            return True
            
        except Exception as e:
            print(f"✗ Error en modo manual: {e}")
            return False
    
    def obtener_datos_hotel(self, hotel_id=None):
        """Obtener datos del hotel desde la base de datos"""
        try:
            conn = sqlite3.connect("hoteles_hiper_rapido.db")
            cursor = conn.cursor()
            
            if hotel_id:
                cursor.execute("SELECT * FROM hoteles WHERE id = ?", (hotel_id,))
            else:
                cursor.execute("SELECT * FROM hoteles ORDER BY RANDOM() LIMIT 1")
            
            hotel = cursor.fetchone()
            conn.close()
            
            if hotel:
                # Extraer ciudad y país de la dirección
                direccion_completa = hotel[3]
                partes_direccion = direccion_completa.split(',')
                if len(partes_direccion) >= 2:
                    ciudad = partes_direccion[-2].strip()
                    pais = partes_direccion[-1].strip()
                else:
                    ciudad = "Ciudad no especificada"
                    pais = "País no especificado"
                
                datos_hotel = {
                    'id': hotel[0],
                    'nombre': hotel[1],
                    'url': hotel[2],
                    'direccion': hotel[3],
                    'ciudad': ciudad,
                    'pais': pais,
                    'fecha_procesado': hotel[4],
                    'total_imagenes': hotel[5],
                    'total_amenidades': hotel[6],
                    'tiempo_procesado': hotel[7],
                    'descripcion': f"Excelente hotel en {ciudad}, {pais}. Con {hotel[6]} amenidades disponibles."
                }
                return datos_hotel
            else:
                return None
        except Exception as e:
            print(f"Error al obtener datos del hotel: {e}")
            return None
    
    def generar_titulo_descripcion(self, datos_hotel):
        """Generar título y descripción usando IA"""
        try:
            # Generar título
            prompt_titulo = f"""
            Genera un título atractivo para un anuncio de Airbnb basado en este hotel:
            Nombre: {datos_hotel['nombre']}
            Ciudad: {datos_hotel['ciudad']}
            País: {datos_hotel['pais']}
            
            El título debe ser atractivo, máximo 50 caracteres, en español.
            """
            
            titulo_response = self.model.generate_content(prompt_titulo)
            titulo = titulo_response.text.strip()
            
            # Generar descripción
            prompt_descripcion = f"""
            Genera una descripción atractiva para un anuncio de Airbnb basado en este hotel:
            Nombre: {datos_hotel['nombre']}
            Ciudad: {datos_hotel['ciudad']}
            País: {datos_hotel['pais']}
            
            La descripción debe ser atractiva, máximo 500 caracteres, en español, 
            mencionando comodidades, ubicación y por qué es especial.
            """
            
            descripcion_response = self.model.generate_content(prompt_descripcion)
            descripcion = descripcion_response.text.strip()
            
            return titulo, descripcion
        except Exception as e:
            print(f"Error al generar contenido con IA: {e}")
            titulo_fallback = f"Hermoso alojamiento en {datos_hotel['ciudad']}"
            descripcion_fallback = f"Disfruta de una estancia cómoda en {datos_hotel['nombre']}, ubicado en el corazón de {datos_hotel['ciudad']}, {datos_hotel['pais']}."
            return titulo_fallback, descripcion_fallback
    
    def ejecutar_proceso_completo(self):
        """Ejecutar proceso con opciones múltiples"""
        print("=== CREADOR DE ANUNCIOS AIRBNB ===")
        print("\nSelecciona el modo de operación:")
        print("1. Modo Manual Asistido (Recomendado)")
        print("2. Modo Automático (Experimental)")
        
        while True:
            try:
                opcion = input("\nIngresa tu opción (1 o 2): ").strip()
                if opcion in ['1', '2']:
                    break
                else:
                    print("Por favor ingresa 1 o 2")
            except KeyboardInterrupt:
                print("\nProceso cancelado por el usuario")
                return False
        
        if opcion == '1':
            # Modo manual asistido
            if not self.configurar_driver_manual():
                return False
            return self.modo_manual_asistido()
        
        elif opcion == '2':
            # Modo automático experimental
            print("\n⚠️  MODO EXPERIMENTAL - Puede fallar debido a detección de automatización")
            if not self.configurar_driver_stealth():
                return False
            
            # Aquí iría la lógica automática (el código original)
            print("Modo automático no disponible actualmente debido a restricciones de Airbnb")
            return False
        
        return False

def main():
    """Función principal"""
    creador = CreadorAnunciosAirbnb()
    
    try:
        exito = creador.ejecutar_proceso_completo()
        
        if exito:
            print("\n✓ Proceso completado exitosamente")
        else:
            print("\n✗ Error en el proceso")
            
    except KeyboardInterrupt:
        print("\n\nProceso interrumpido por el usuario")
    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
    finally:
        if creador.driver:
            try:
                input("\nPresiona Enter para cerrar el navegador...")
                creador.driver.quit()
            except:
                pass

if __name__ == "__main__":
    main()
