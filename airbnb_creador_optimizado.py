#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import json
import os
import sqlite3
import re
import requests
import platform
import glob
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, WebDriverException, TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

def log(msg):
    print(f"[LOG] {msg}")

class CreadorAnunciosAirbnb:
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.script_dir, 'hoteles_hiper_rapido.db')
        self.cookies_path = os.path.join(self.script_dir, 'cookies.json')
        self.driver = None
        self.wait = None
        self.GEMINI_API_KEY = 'AIzaSyDkxQbKk0k7N63PU02XDOhW4Q0mb2yUC54'
    
    def configurar_driver(self):
        """Configura Chrome con tamaño optimizado"""
        log("Configurando Chrome Driver con tamaño optimizado...")
        
        options = Options()
        # TAMAÑO MÁS GRANDE PARA VER TODOS LOS ELEMENTOS
        options.add_argument('--window-size=1600,900')  # Ventana más grande
        options.add_argument('--window-position=0,0')   # Esquina superior izquierda
        
        # Optimizaciones de rendimiento
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')
        
        # Configuraciones de usuario
        options.add_argument('--disable-web-security')
        options.add_argument('--allow-running-insecure-content')
        options.add_argument('--ignore-certificate-errors')
        
        # Instalar ChromeDriver automáticamente
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # FORZAR TAMAÑO DE VENTANA después de crear
            self.driver.set_window_size(1600, 900)
            self.driver.set_window_position(0, 0)
            
            self.wait = WebDriverWait(self.driver, 30)
            log("✅ Chrome configurado correctamente con tamaño 1600x900")
            return True
            
        except Exception as e:
            log(f"❌ Error configurando Chrome: {e}")
            return False

    def publicar_anuncio(self):
        """Hace click en el botón 'Publicar' para finalizar el anuncio"""
        try:
            log("📤 Buscando botón 'Publicar'...")
            # Estrategias para encontrar el botón
            locators = [
                (By.XPATH, "//button[contains(text(), 'Publicar') and not(@disabled)]"),
                (By.XPATH, "//button[@type='submit' and contains(., 'Publicar') and not(@disabled)]"),
                (By.XPATH, "//button[contains(@aria-label, 'Publicar') and not(@disabled)]"),
                (By.XPATH, "//button[contains(@class, 'publish')]"),
            ]
            for locator in locators:
                try:
                    boton = WebDriverWait(self.driver, 15).until(
                        EC.element_to_be_clickable(locator)
                    )
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
                    time.sleep(1)
                    boton.click()
                    log(" Click en 'Publicar' exitoso")
                    return True
                except Exception as e:
                    log(f" Estrategia fallida para 'Publicar': {e}")
                    continue
            log("❌ No se pudo encontrar el botón 'Publicar'")
            return False
        except Exception as e:
            log(f" Error al intentar publicar: {e}")
            return False

    def flujo_completo(self):
        """Ejecuta el flujo completo de creación y publicación"""
        if not self.configurar_driver():
            return
        if not self.cargar_cookies():
            return
        self.datos_hotel = self.obtener_datos_hotel()
        if not self.datos_hotel:
            return
        if not self.iniciar_creacion_anuncio():
            return
        if not self.automatizar_pasos_iniciales():
            return
        direccion_formateada = self.formatear_direccion(self.datos_hotel['direccion'])
        if not self.configurar_direccion(direccion_formateada):
            return
        if not self.configurar_habitaciones():
            return
        if not self.seleccionar_amenidades(self.datos_hotel['amenidades']):
            return
        if not self.subir_imagenes(self.datos_hotel['imagenes']):
            return
        if not self.configurar_titulo_descripcion():
            return
        
        # Paso 8: Publicar
        if self.publicar_anuncio():
            log("🎉 ¡ANUNCIO PUBLICADO EXITOSAMENTE!")
        else:
            log("❌ No se pudo publicar el anuncio")

# Iniciar el proceso cuando se ejecuta el script
if __name__ == "__main__":
    try:
        log("🚀 Iniciando creador de anuncios de Airbnb...")
        creador = CreadorAnunciosAirbnb()
        creador.flujo_completo()
    except Exception as e:
        log(f"❌ Error crítico: {e}")
    finally:
        log("✅ Proceso finalizado")
