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
    
    def verificar_driver_activo(self):
        """Verificar si el driver sigue activo"""
        try:
            self.driver.current_url
            return True
        except WebDriverException:
            return False
        
    def configurar_driver(self):
        """Paso 1: Configuracion del driver de Chrome"""
        print("Paso 1: Configurando Chrome WebDriver...")
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--remote-debugging-port=9222")
        
        # Configurar user agent más realista
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Configurar el directorio de descarga
        prefs = {
            "download.default_directory": os.getcwd(),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "profile.default_content_setting_values.notifications": 2,
            "profile.default_content_settings.popups": 0
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Scripts anti-detección
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("delete window.chrome")
            self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
            self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['es-ES', 'es']})")
            
            self.driver.set_window_size(1600, 900)
            self.wait = WebDriverWait(self.driver, 30)  # Aumentar timeout
            print("✓ Driver configurado exitosamente")
            return True
        except Exception as e:
            print(f"✗ Error al configurar el driver: {e}")
            return False
    
    def cargar_cookies(self):
        """Paso 2: Cargar cookies de sesion"""
        print("Paso 2: Cargando cookies...")
        try:
            self.driver.get("https://www.airbnb.com")
            time.sleep(3)
            
            if os.path.exists("cookies.json"):
                with open("cookies.json", "r") as f:
                    cookies = json.load(f)
                
                for cookie in cookies:
                    try:
                        self.driver.add_cookie(cookie)
                    except Exception as e:
                        print(f"Error al cargar cookie: {e}")
                        continue
                
                self.driver.refresh()
                time.sleep(3)
                
                # Verificar si el usuario está logueado
                try:
                    # Buscar elementos que indiquen que el usuario está logueado
                    profile_indicators = [
                        "//button[@aria-label='Menú del perfil principal']",
                        "//div[@data-testid='simple-header-profile-menu']",
                        "//button[contains(@class, 'profile')]",
                        "//span[contains(text(), 'Perfil')]",
                        "//a[contains(@href, '/users/show')]"
                    ]
                    
                    logged_in = False
                    for indicator in profile_indicators:
                        try:
                            element = self.driver.find_element(By.XPATH, indicator)
                            if element:
                                logged_in = True
                                break
                        except NoSuchElementException:
                            continue
                    
                    if logged_in:
                        print("✓ Cookies cargadas exitosamente - Usuario logueado")
                    else:
                        print("! Cookies cargadas pero usuario posiblemente no logueado")
                    
                    return True
                except:
                    print("✓ Cookies cargadas exitosamente")
                    return True
            else:
                print("! No se encontro archivo de cookies")
                return False
        except Exception as e:
            print(f"✗ Error al cargar cookies: {e}")
            return False
    
    def obtener_datos_hotel(self, hotel_id=None):
        """Paso 3: Obtener datos del hotel desde la base de datos"""
        print("Paso 3: Obteniendo datos del hotel...")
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
                direccion_completa = hotel[3]  # direccion
                # Intentar extraer ciudad y país de la dirección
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
                print(f"✓ Datos obtenidos para: {datos_hotel['nombre']}")
                return datos_hotel
            else:
                print("✗ No se encontraron hoteles en la base de datos")
                return None
        except Exception as e:
            print(f"✗ Error al obtener datos del hotel: {e}")
            return None
    
    def iniciar_creacion_anuncio(self):
        """Paso 4: Navegar a la seccion de crear anuncio"""
        print("Paso 4: Iniciando creacion de anuncio...")
        try:
            # Verificar que el driver sigue activo
            if not self.verificar_driver_activo():
                print("✗ Driver no está activo")
                return False
            
            # Primero intentar ir directamente a la página de host
            print("Navegando a página de host...")
            self.driver.get("https://www.airbnb.com/host/homes")
            time.sleep(8)  # Más tiempo para cargar
            
            # Verificar que la página cargó correctamente
            if not self.verificar_driver_activo():
                print("✗ Driver se desconectó durante la navegación")
                return False
            
            print(f"URL actual: {self.driver.current_url}")
            
            # Lista de selectores alternativos para el botón de crear anuncio
            selectores_crear = [
                "//a[contains(@href, '/host/homes/new')]",
                "//a[contains(@href, '/become-a-host')]",
                "//button[contains(text(), 'Anuncia tu alojamiento')]",
                "//button[contains(text(), 'Become a Host')]",
                "//a[contains(text(), 'Anuncia tu alojamiento')]",
                "//a[contains(text(), 'Become a Host')]",
                "//a[contains(text(), 'Crear anuncio')]",
                "//button[contains(text(), 'Crear anuncio')]"
            ]
            
            boton_encontrado = False
            for i, selector in enumerate(selectores_crear):
                try:
                    print(f"Intentando selector {i+1}/{len(selectores_crear)}: {selector}")
                    
                    # Reducir timeout para cada selector individual
                    wait_corto = WebDriverWait(self.driver, 5)
                    boton_crear = wait_corto.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    
                    # Scroll al elemento antes de hacer click
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", boton_crear)
                    time.sleep(2)
                    
                    boton_crear.click()
                    time.sleep(5)
                    print("✓ Navegacion a creacion de anuncio exitosa")
                    boton_encontrado = True
                    break
                    
                except TimeoutException:
                    print(f"! Selector no encontrado: {selector}")
                    continue
                except WebDriverException as e:
                    print(f"! Error con selector {selector}: {e}")
                    if not self.verificar_driver_activo():
                        print("✗ Driver se desconectó")
                        return False
                    continue
            
            if not boton_encontrado:
                # Intentar ir directamente a la URL de creación de anuncio
                print("Intentando ir directamente a la URL de creación...")
                try:
                    self.driver.get("https://www.airbnb.com/become-a-host")
                    time.sleep(8)
                    
                    if not self.verificar_driver_activo():
                        print("✗ Driver se desconectó durante navegación directa")
                        return False
                    
                    # Verificar si llegamos a la página correcta
                    current_url = self.driver.current_url
                    if "become-a-host" in current_url or "host" in current_url:
                        print("✓ Navegacion directa a creacion de anuncio exitosa")
                        return True
                    else:
                        print(f"✗ No se pudo acceder a la página de creación. URL actual: {current_url}")
                        
                        # Como última opción, intentar manualmente
                        print("Esperando intervención manual del usuario...")
                        print("Por favor, navega manualmente a la página de creación de anuncio en el navegador que se abrió")
                        print("Presiona Enter cuando estés en la página de creación de anuncio...")
                        input()
                        return True
                        
                except WebDriverException as e:
                    print(f"✗ Error en navegación directa: {e}")
                    return False
            
            return True
            
        except Exception as e:
            print(f"✗ Error al iniciar creacion de anuncio: {e}")
            return False
    
    def automatizar_pasos_iniciales(self):
        """Paso 5: Automatizar los primeros pasos del proceso"""
        print("Paso 5: Automatizando pasos iniciales...")
        try:
            # Paso inicial: tipo de propiedad
            time.sleep(3)
            
            # Seleccionar "Casa"
            try:
                casa_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'Casa')]")))
                casa_option.click()
                time.sleep(2)
            except TimeoutException:
                print("! No se encontro opcion 'Casa', continuando...")
            
            # Buscar boton siguiente/continuar
            for xpath in ["//button[contains(text(), 'Siguiente')]", "//button[contains(text(), 'Continuar')]", "//button[@type='submit']"]:
                try:
                    boton_siguiente = self.driver.find_element(By.XPATH, xpath)
                    if boton_siguiente.is_enabled():
                        boton_siguiente.click()
                        time.sleep(3)
                        break
                except NoSuchElementException:
                    continue
            
            print("✓ Pasos iniciales completados")
            return True
        except Exception as e:
            print(f"✗ Error en pasos iniciales: {e}")
            return False
    
    def configurar_direccion(self, datos_hotel):
        """Paso 6: Configurar la direccion del anuncio"""
        print("Paso 6: Configurando direccion...")
        try:
            time.sleep(3)
            
            # Buscar campo de direccion
            selectors_direccion = [
                "//input[@placeholder='Direccion']",
                "//input[contains(@placeholder, 'direccion')]",
                "//input[@name='address']",
                "//input[@id='address']"
            ]
            
            campo_direccion = None
            for selector in selectors_direccion:
                try:
                    campo_direccion = self.driver.find_element(By.XPATH, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if campo_direccion:
                direccion_completa = f"{datos_hotel['direccion']}, {datos_hotel['ciudad']}, {datos_hotel['pais']}"
                campo_direccion.clear()
                campo_direccion.send_keys(direccion_completa)
                time.sleep(3)
                
                # Buscar boton siguiente
                try:
                    boton_siguiente = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Siguiente')]")
                    boton_siguiente.click()
                    time.sleep(3)
                except NoSuchElementException:
                    print("! No se encontro boton siguiente")
                
                print("✓ Direccion configurada exitosamente")
                return True
            else:
                print("✗ No se encontro campo de direccion")
                return False
        except Exception as e:
            print(f"✗ Error al configurar direccion: {e}")
            return False
    
    def configurar_habitaciones(self):
        """Paso 7: Configurar habitaciones y capacidad"""
        print("Paso 7: Configurando habitaciones...")
        try:
            time.sleep(3)
            
            # Configurar numero de huespedes (4 por defecto)
            try:
                for i in range(3):  # Incrementar hasta 4 huespedes
                    boton_mas_huespedes = self.driver.find_element(By.XPATH, "//button[@aria-label='Aumentar']")
                    boton_mas_huespedes.click()
                    time.sleep(1)
                print("✓ Huespedes configurados: 4")
            except NoSuchElementException:
                print("! No se pudo configurar numero de huespedes")
            
            # Configurar habitaciones (2 por defecto)
            try:
                boton_mas_habitaciones = self.driver.find_element(By.XPATH, "//button[@aria-label='Aumentar habitaciones']")
                boton_mas_habitaciones.click()
                time.sleep(1)
                print("✓ Habitaciones configuradas: 2")
            except NoSuchElementException:
                print("! No se pudo configurar numero de habitaciones")
            
            # Continuar al siguiente paso
            try:
                boton_siguiente = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Siguiente')]")
                boton_siguiente.click()
                time.sleep(3)
            except NoSuchElementException:
                print("! No se encontro boton siguiente")
            
            print("✓ Configuracion de habitaciones completada")
            return True
        except Exception as e:
            print(f"✗ Error al configurar habitaciones: {e}")
            return False
    
    def seleccionar_amenidades(self):
        """Paso 8: Seleccionar amenidades"""
        print("Paso 8: Seleccionando amenidades...")
        try:
            time.sleep(3)
            
            # Lista de amenidades populares a seleccionar
            amenidades_deseadas = [
                "WiFi", "Aire acondicionado", "Cocina", "Estacionamiento gratuito",
                "TV", "Secadora de pelo", "Plancha", "Elementos basicos"
            ]
            
            for amenidad in amenidades_deseadas:
                try:
                    checkbox = self.driver.find_element(By.XPATH, f"//span[contains(text(), '{amenidad}')]/preceding::input[@type='checkbox'][1]")
                    if not checkbox.is_selected():
                        checkbox.click()
                        time.sleep(1)
                        print(f"✓ Amenidad seleccionada: {amenidad}")
                except NoSuchElementException:
                    print(f"! Amenidad no encontrada: {amenidad}")
                    continue
            
            # Continuar al siguiente paso
            try:
                boton_siguiente = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Siguiente')]")
                boton_siguiente.click()
                time.sleep(3)
            except NoSuchElementException:
                print("! No se encontro boton siguiente")
            
            print("✓ Amenidades seleccionadas exitosamente")
            return True
        except Exception as e:
            print(f"✗ Error al seleccionar amenidades: {e}")
            return False
    
    def subir_imagenes(self):
        """Paso 9: Subir imagenes del alojamiento"""
        print("Paso 9: Subiendo imagenes...")
        try:
            time.sleep(3)
            
            # Buscar imagenes en el directorio actual
            tipos_imagen = ['*.jpg', '*.jpeg', '*.png', '*.webp']
            imagenes = []
            for tipo in tipos_imagen:
                imagenes.extend(glob.glob(tipo))
            
            if not imagenes:
                print("! No se encontraron imagenes en el directorio")
                return False
            
            # Seleccionar las primeras 5 imagenes
            imagenes_seleccionadas = imagenes[:5]
            
            try:
                input_archivo = self.driver.find_element(By.XPATH, "//input[@type='file']")
                for imagen in imagenes_seleccionadas:
                    ruta_completa = os.path.abspath(imagen)
                    input_archivo.send_keys(ruta_completa)
                    time.sleep(2)
                    print(f"✓ Imagen subida: {imagen}")
                
                # Esperar a que se procesen las imagenes
                time.sleep(10)
                
                # Continuar al siguiente paso
                try:
                    boton_siguiente = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Siguiente')]")
                    boton_siguiente.click()
                    time.sleep(3)
                except NoSuchElementException:
                    print("! No se encontro boton siguiente")
                
                print("✓ Imagenes subidas exitosamente")
                return True
            except NoSuchElementException:
                print("✗ No se encontro campo de subida de archivos")
                return False
        except Exception as e:
            print(f"✗ Error al subir imagenes: {e}")
            return False
    
    def generar_titulo_descripcion(self, datos_hotel):
        """Generar titulo y descripcion usando IA"""
        try:
            # Generar titulo
            prompt_titulo = f"""
            Genera un titulo atractivo para un anuncio de Airbnb basado en este hotel:
            Nombre: {datos_hotel['nombre']}
            Ciudad: {datos_hotel['ciudad']}
            Pais: {datos_hotel['pais']}
            
            El titulo debe ser atractivo, max 50 caracteres, en español.
            """
            
            titulo_response = self.model.generate_content(prompt_titulo)
            titulo = titulo_response.text.strip()
            
            # Generar descripcion
            prompt_descripcion = f"""
            Genera una descripcion atractiva para un anuncio de Airbnb basado en este hotel:
            Nombre: {datos_hotel['nombre']}
            Ciudad: {datos_hotel['ciudad']}
            Pais: {datos_hotel['pais']}
            Descripcion: {datos_hotel['descripcion']}
            
            La descripcion debe ser atractiva, max 500 caracteres, en español, mencionando comodidades y ubicacion.
            """
            
            descripcion_response = self.model.generate_content(prompt_descripcion)
            descripcion = descripcion_response.text.strip()
            
            return titulo, descripcion
        except Exception as e:
            print(f"Error al generar contenido con IA: {e}")
            return f"Hermoso alojamiento en {datos_hotel['ciudad']}", f"Disfruta de una estancia comoda en {datos_hotel['nombre']}"
    
    def configurar_titulo_descripcion(self, datos_hotel):
        """Paso 10: Configurar titulo y descripcion"""
        print("Paso 10: Configurando titulo y descripcion...")
        try:
            time.sleep(3)
            
            # Generar contenido con IA
            titulo, descripcion = self.generar_titulo_descripcion(datos_hotel)
            
            # Configurar titulo
            try:
                campo_titulo = self.driver.find_element(By.XPATH, "//input[@placeholder='Titulo de tu anuncio']")
                campo_titulo.clear()
                campo_titulo.send_keys(titulo)
                print(f"✓ Titulo configurado: {titulo}")
            except NoSuchElementException:
                print("! No se encontro campo de titulo")
            
            # Configurar descripcion
            try:
                campo_descripcion = self.driver.find_element(By.XPATH, "//textarea[@placeholder='Descripcion']")
                campo_descripcion.clear()
                campo_descripcion.send_keys(descripcion)
                print(f"✓ Descripcion configurada")
            except NoSuchElementException:
                print("! No se encontro campo de descripcion")
            
            # Continuar al siguiente paso
            try:
                boton_siguiente = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Siguiente')]")
                boton_siguiente.click()
                time.sleep(3)
            except NoSuchElementException:
                print("! No se encontro boton siguiente")
            
            print("✓ Titulo y descripcion configurados exitosamente")
            return True
        except Exception as e:
            print(f"✗ Error al configurar titulo y descripcion: {e}")
            return False
    
    def publicar_anuncio(self):
        """Paso 11: Publicar el anuncio"""
        print("Paso 11: Publicando anuncio...")
        try:
            time.sleep(3)
            
            # Buscar boton de publicar
            botones_publicar = [
                "//button[contains(text(), 'Publicar')]",
                "//button[contains(text(), 'Finalizar')]",
                "//button[contains(text(), 'Enviar')]"
            ]
            
            for xpath in botones_publicar:
                try:
                    boton_publicar = self.driver.find_element(By.XPATH, xpath)
                    boton_publicar.click()
                    time.sleep(5)
                    print("✓ Anuncio publicado exitosamente")
                    return True
                except NoSuchElementException:
                    continue
            
            print("✗ No se encontro boton de publicar")
            return False
        except Exception as e:
            print(f"✗ Error al publicar anuncio: {e}")
            return False
    
    def ejecutar_proceso_completo(self, hotel_id=None):
        """Ejecutar todo el proceso de creacion de anuncio"""
        print("=== INICIANDO PROCESO DE CREACION DE ANUNCIO ===")
        
        try:
            # Paso 1: Configurar driver
            if not self.configurar_driver():
                return False
            
            # Paso 2: Cargar cookies
            if not self.cargar_cookies():
                print("Continuando sin cookies...")
            
            # Paso 3: Obtener datos del hotel
            datos_hotel = self.obtener_datos_hotel(hotel_id)
            if not datos_hotel:
                return False
            
            # Paso 4: Iniciar creacion de anuncio
            if not self.iniciar_creacion_anuncio():
                return False
            
            # Paso 5: Automatizar pasos iniciales
            if not self.automatizar_pasos_iniciales():
                return False
            
            # Paso 6: Configurar direccion
            if not self.configurar_direccion(datos_hotel):
                return False
            
            # Paso 7: Configurar habitaciones
            if not self.configurar_habitaciones():
                return False
            
            # Paso 8: Seleccionar amenidades
            if not self.seleccionar_amenidades():
                return False
            
            # Paso 9: Subir imagenes
            if not self.subir_imagenes():
                print("Continuando sin imagenes...")
            
            # Paso 10: Configurar titulo y descripcion
            if not self.configurar_titulo_descripcion(datos_hotel):
                return False
            
            # Paso 11: Publicar anuncio (movido al final como solicitado)
            if not self.publicar_anuncio():
                return False
            
            print("=== PROCESO COMPLETADO EXITOSAMENTE ===")
            return True
            
        except Exception as e:
            print(f"✗ Error en el proceso completo: {e}")
            return False
        finally:
            if self.driver:
                time.sleep(5)
                self.driver.quit()

def main():
    """Funcion principal"""
    creador = CreadorAnunciosAirbnb()
    
    # Ejecutar proceso completo
    exito = creador.ejecutar_proceso_completo()
    
    if exito:
        print("✓ Anuncio creado exitosamente")
    else:
        print("✗ Error al crear anuncio")

if __name__ == "__main__":
    main()
