# scraper.py

"""
Scrapes USD-DOP exchange rate from Banco Popular using Selenium.
Updated Jan 2026: Banco Popular migrated all exchange rate elements to modal-based IDs.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def _get_driver(headless=True):
    """
    Create and return a configured Chrome WebDriver instance.
    
    Args:
        headless: If True, run Chrome in headless mode.
        
    Returns:
        selenium.webdriver.Chrome
    """
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    
    # Core stability options
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    # Anti-detection
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    driver.implicitly_wait(10)
    
    return driver


def get_usd_exchange_rate():
    """
    Main function to scrape USD-DOP exchange rate from Banco Popular.
    
    As of Jan 2026, all rate elements use modal-based IDs (_modal suffix)
    regardless of page location. The empresarial page loads these elements
    immediately without requiring modal interaction.
    
    Returns:
        tuple: (compra, venta) as strings with the exchange rates
        
    Raises:
        RuntimeError: If extraction fails
    """
    driver = _get_driver(headless=True)
    
    try:
        logger.info("🔄 Extracting USD-DOP rates from Banco Popular...")
        
        # Navigate to empresarial page (rates load immediately)
        driver.get("https://popularenlinea.com/empresarial/Paginas/Home.aspx")
        
        # Wait for page to fully load
        WebDriverWait(driver, 20).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
        time.sleep(3)
        
        # Extract rates using modal-based IDs
        wait = WebDriverWait(driver, 15)
        
        compra_elem = wait.until(
            EC.presence_of_element_located((By.ID, "compra_peso_dolar_modal"))
        )
        compra = compra_elem.get_attribute("value")
        
        venta_elem = driver.find_element(By.ID, "venta_peso_dolar_modal")
        venta = venta_elem.get_attribute("value")
        
        # Validate rates
        if not (compra and venta and compra.strip() and venta.strip()):
            raise RuntimeError("Extracted values are empty")
        
        logger.info(f"✅ Extraction successful: Compra={compra}, Venta={venta}")
        return compra, venta
        
    except Exception as e:
        logger.error(f"❌ Extraction failed: {e}")
        raise RuntimeError(f"Failed to extract exchange rates: {e}")
    
    finally:
        driver.quit()
        logger.info("🔚 Browser closed")


if __name__ == "__main__":
    try:
        logger.info("="*60)
        logger.info("🚀 Starting USD-DOP Exchange Rate Scraper")
        logger.info("="*60)
        
        compra, venta = get_usd_exchange_rate()
        
        logger.info("="*60)
        logger.info("✅ Tasas extraídas exitosamente:")
        logger.info(f"   Compra: RD$ {compra}")
        logger.info(f"   Venta:  RD$ {venta}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error("="*60)
        logger.error(f"❌ Error: {e}")
        logger.error("="*60)
        exit(1)