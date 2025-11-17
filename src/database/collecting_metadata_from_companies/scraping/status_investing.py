from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium import webdriver
from tqdm import tqdm
import time
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

STATUSINVEST_URL = "https://statusinvest.com.br/acoes/"
XPATH_SEGMENTO = "//a[contains(@title, 'Ver outras empresas do segmento')]/strong[@class='value']"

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

def _find_element_scrolling(driver: webdriver.Chrome, by: By, selector: str,
                           timeout: float = 20.0, scroll_step: int = 600, pause: float = 0.5):
    """
    Busca um elemento na página rolando gradualmente até encontrá-lo ou esgotar o tempo.

    Args:
        driver (webdriver.Chrome): Instância do navegador controlada pelo Selenium.
        by (By): Estratégia de localização (ex: By.XPATH, By.CSS_SELECTOR).
        selector (str): Seletor do elemento (XPath, CSS, etc.).
        timeout (float, opcional): Tempo máximo em segundos antes de desistir. Default = 20.0.
        scroll_step (int, opcional): Pixels rolados a cada passo. Default = 600.
        pause (float, opcional): Intervalo em segundos entre cada rolagem. Default = 0.5.

    Returns:
        WebElement | None: O elemento encontrado e visível, ou None caso não seja localizado.
    """
    try:
        end_time = time.time() + timeout
        last_scroll = -1

        while time.time() < end_time:
            elems = driver.find_elements(by, selector)
            if elems:
                for el in elems:
                    if el.is_displayed():
                        return el

            driver.execute_script(f"window.scrollBy(0, {scroll_step});")
            time.sleep(pause)

            scroll_pos = driver.execute_script("return window.pageYOffset || document.documentElement.scrollTop;")
            if scroll_pos == last_scroll:
                break
            last_scroll = scroll_pos

        return None

    except Exception as e:
        raise Exception(f"Erro ao buscar elemento com rolagem: {e}") from e


def _extract_company_metadata(driver: webdriver.Chrome, ticker: str,
                              screenshot_dir: str = "screenshots") -> dict:
    """
    Extrai metadados de uma empresa (segmento e subsetor) no StatusInvest.

    Caso não encontre o elemento esperado, salva uma screenshot para debug.

    Args:
        driver (webdriver.Chrome): Instância do navegador Selenium.
        ticker (str): Código da empresa (ticker).
        screenshot_dir (str, opcional): Diretório para salvar screenshots em caso de erro. Default = "screenshots".

    Returns:
        dict: Dicionário com chaves "subsetor" (str | None) e "segmento" (str).
    """
    try:
        url = f"{STATUSINVEST_URL}{ticker}"
        driver.get(url)

        segmento_elem = _find_element_scrolling(driver, By.XPATH, XPATH_SEGMENTO, timeout=20)

        if not segmento_elem:
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(screenshot_dir, f"{ticker}.png")
            try:
                driver.save_screenshot(screenshot_path)
            except Exception:
                pass
            raise Exception(f"Elemento de segmento não encontrado para {ticker}. Screenshot: {screenshot_path}")

        segmento = segmento_elem.text.strip()
        try:
            a_elem = segmento_elem.find_element(By.XPATH, "./ancestor::a[1]")
            href = a_elem.get_attribute("href") or ""
        except Exception:
            href = ""

        subsetor = None
        if href:
            href_parts = href.strip("/").split("/")
            if len(href_parts) > 6:
                subsetor = href_parts[6].replace("-", " ").title()
            else:
                last = href_parts[-1] if href_parts else ""
                subsetor = last.replace("-", " ").title() if last else None

        return {"subsetor": subsetor, "segmento": segmento}
    except Exception as e:
        raise Exception(f"Erro ao extrair metadados para {ticker}: {e}") from e


def collect_companies_metadata(driver: webdriver.Chrome):
    """
    Itera sobre todas as empresas e coleta seus metadados (subsetor e segmento).

    Caso a coleta falhe em modo headless, pode re-tentar apenas o ticker problemático
    com o navegador visível para debug.

    Args:
        driver (webdriver.Chrome): Instância do navegador Selenium em uso.

    Returns:
        None: O JSON de empresas é atualizado e salvo em disco.
    """
    try:
        json_file = "files_database/json/jsons_selection_of_companies/companies_select.json"
        json_save = "files_database/json/final_companies.json"
        
        companies = utils.load_json(json_file)

        for company, info in tqdm(list(companies.items())):
            time.sleep(3)
            ticker = info.get("ticker")
            try:
                metadata = _extract_company_metadata(driver, ticker)
                companies[company].update(metadata)
                time.sleep(3)
            except Exception as e:
                raise Exception(f"[ERRO] {ticker} - Falha ao coletar dados: {e}") from e
            
        utils.save_json(companies, json_save)

    except Exception as e:
        raise Exception(f"Erro ao coletar metadados das empresas: {e}") from e
