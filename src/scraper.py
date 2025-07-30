# scraper.py

"""
Scrapes USD-DOP exchange rate from Banco Popular using Selenium + Selenium Manager.
Compatible with macOS and headless execution.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

def get_usd_exchange_rate():
    options = Options()
    options.add_argument("--headless")         # Ejecutar sin GUI
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    
    # Selenium Manager maneja el driver automáticamente
    driver = webdriver.Chrome(options=options)
    driver.get("https://popularenlinea.com/empresarial/Paginas/Home.aspx")

    # Espera estática: suficiente para cargar la tasa (optimizable)
    time.sleep(5)

    try:
        compra = driver.find_element(By.ID, "compra_peso_dolar_desktop").get_attribute("value")
        venta = driver.find_element(By.ID, "venta_peso_dolar_desktop").get_attribute("value")
    except Exception as e:
        driver.quit()
        raise RuntimeError(f"No se encontraron las tasas de cambio: {e}")

    driver.quit()
    return compra, venta
