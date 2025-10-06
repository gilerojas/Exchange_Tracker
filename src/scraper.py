# scraper.py

"""
Scrapes USD-DOP exchange rate from Banco Popular using Selenium + Selenium Manager.
Implements fallback strategy: tries old method first, then new modal method.
Compatible with macOS, Linux (GitHub Actions), and headless execution.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def _get_rate_old_method(driver):
    """
    OLD METHOD: Direct extraction from home page (pre-Oct 2025 site structure).
    
    Args:
        driver: Selenium WebDriver instance
        
    Returns:
        tuple: (compra, venta) as strings, or (None, None) if not found
    """
    try:
        logger.info("🔄 Trying OLD method (direct home page extraction)...")
        
        driver.get("https://popularenlinea.com/empresarial/Paginas/Home.aspx")
        time.sleep(5)
        
        compra = driver.find_element(By.ID, "compra_peso_dolar_desktop").get_attribute("value")
        venta = driver.find_element(By.ID, "venta_peso_dolar_desktop").get_attribute("value")
        
        # Validate rates are not empty
        if compra and venta and compra.strip() and venta.strip():
            logger.info(f"✅ OLD method successful: Compra={compra}, Venta={venta}")
            return compra, venta
        else:
            logger.warning("⚠️  OLD method returned empty values")
            return None, None
            
    except Exception as e:
        logger.warning(f"⚠️  OLD method failed: {e}")
        return None, None


def _get_rate_new_method(driver):
    """
    NEW METHOD: Modal-based extraction (Oct 2025+ site structure).
    Navigates through CALCULADORAS → Divisas menu to extract rates.
    
    Args:
        driver: Selenium WebDriver instance
        
    Returns:
        tuple: (compra, venta) as strings, or (None, None) if not found
    """
    try:
        logger.info("🔄 Trying NEW method (modal-based extraction)...")
        
        wait = WebDriverWait(driver, 15)
        actions = ActionChains(driver)
        
        # Step 1: Navigate to main site
        driver.get("https://popularenlinea.com")
        time.sleep(3)
        
        # Step 2: Hover over "CALCULADORAS" menu
        calculadoras = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(translate(text(), 'ÁÉÍÓÚÑ', 'AEIOUN'), 'CALCULADORA')]")
            )
        )
        actions.move_to_element(calculadoras).perform()
        time.sleep(2)
        
        # Step 3: Click on "Divisas"
        divisas = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Divisas')]"))
        )
        divisas.click()
        time.sleep(3)
        
        # Step 4: Extract exchange rates from modal inputs
        compra = wait.until(
            EC.presence_of_element_located((By.ID, "compra_peso_dolar_modal"))
        ).get_attribute("value")
        
        venta = driver.find_element(By.ID, "venta_peso_dolar_modal").get_attribute("value")
        
        # Validate rates are not empty
        if compra and venta and compra.strip() and venta.strip():
            logger.info(f"✅ NEW method successful: Compra={compra}, Venta={venta}")
            return compra, venta
        else:
            logger.warning("⚠️  NEW method returned empty values")
            return None, None
            
    except Exception as e:
        logger.warning(f"⚠️  NEW method failed: {e}")
        return None, None


def get_usd_exchange_rate():
    """
    Main function to scrape USD-DOP exchange rate from Banco Popular.
    Tries old method first, falls back to new method if needed.
    
    Returns:
        tuple: (compra, venta) as strings with the exchange rates
        
    Raises:
        RuntimeError: If both methods fail to extract rates
    """
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")  # Overcome limited resource problems in containers
    options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        # Strategy 1: Try OLD method first (faster if it works)
        compra, venta = _get_rate_old_method(driver)
        
        if compra and venta:
            return compra, venta
        
        # Strategy 2: Fallback to NEW method
        logger.info("🔄 OLD method didn't work, trying NEW method...")
        compra, venta = _get_rate_new_method(driver)
        
        if compra and venta:
            return compra, venta
        
        # Both methods failed
        raise RuntimeError("Both extraction methods failed to retrieve exchange rates")
        
    except Exception as e:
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