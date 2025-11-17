from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
import time
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def close_popup_in_fundamentus(driver: WebDriver, timeout: int = 20) -> None:
    """
    Fecha o popup inicial no site Fundamentus.

    Args:
        driver (WebDriver): Instância do Selenium WebDriver.
        timeout (int, opcional): Tempo máximo de espera em segundos. Default = 20.

    Raises:
        Exception: Se o popup não for encontrado ou já estiver fechado.
    """
    try:
        wait = WebDriverWait(driver, timeout)
        close_button = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "btn-close")))
        close_button.click()
    except Exception as e:
        raise Exception("Popup close button not found or already closed.") from e


def filter_companies_status_invest(driver: WebDriver, timeout: int = 20) -> None:
    """
    Aplica filtros na busca avançada do StatusInvest para selecionar empresas
    com liquidez diária mínima de 50.000.000 e mostra todos os resultados.

    Args:
        driver (WebDriver): Instância do Selenium WebDriver.
        timeout (int, opcional): Tempo máximo de espera em segundos. Default = 20.

    Raises:
        Exception: Se houver erro ao aplicar os filtros.
    """
    try:
        driver.execute_script("window.scrollBy(0, 1000);")
        
        campo_liquidez = driver.find_element(By.NAME, "liquidezmediadiaria|0")
        campo_liquidez.clear()
        campo_liquidez.send_keys("50000000")

        wait = WebDriverWait(driver, 5)

        search_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//button[contains(., "Buscar")]')))
        search_button.click()

        time.sleep(4)

        driver.execute_script("window.scrollBy(0, 200);")

        container = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "result-paginated"))
        )

        dropdown_input = container.find_element(By.CSS_SELECTOR, "div.select-wrapper input.select-dropdown")
        data_target = dropdown_input.get_attribute("data-target")
        dropdown_input.click()

        ul_selector = f"ul#{data_target}"
        ul_element = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ul_selector))
        )
        todos_item = ul_element.find_element(By.XPATH, ".//li[span[text()='TODOS']]")
        todos_item.click()

    except Exception as e:
        raise Exception("Error while filtering companies in StatusInvest.") from e

def collection_tickers_status_invest(driver: WebDriver, timeout: int = 20) -> list[str]:
    """
    Coleta tickers listados no StatusInvest após aplicar os filtros.

    Args:
        driver (WebDriver): Instância do Selenium WebDriver.
        timeout (int, opcional): Tempo máximo de espera em segundos. Default = 20.

    Returns:
        list[str]: Lista de tickers coletados.

    Raises:
        Exception: Se houver falha na coleta dos tickers.
    """
    try:
        time.sleep(10)

        ticker_elements = driver.find_elements(By.CSS_SELECTOR, "td[data-key='ticker'] a span.ticker")
        tickers = [el.text.strip() for el in ticker_elements if el.text.strip()]

        utils.save_json(tickers, "files_database/json/jsons_selection_of_companies/companies_of_status_invest.json")

        return tickers

    except Exception as e:
        raise Exception("Error while collecting tickers from StatusInvest.") from e
