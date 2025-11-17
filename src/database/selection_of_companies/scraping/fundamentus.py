from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
import time
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def filter_companies_fundamentus(driver, timeout=20):
    """
    Aplica o filtro de empresas no site Fundamentus.
    
    - Aguarda a página carregar e rola até o campo de filtro.
    - Define o valor mínimo de liquidez no campo correspondente.
    - Clica no botão de busca para aplicar o filtro.
    
    Args:
        driver: Instância do WebDriver já conectado ao site.
        timeout (int): Tempo máximo (em segundos) de espera para elementos carregarem.
    """
    try:
        time.sleep(2)

        driver.execute_script("window.scrollBy(0, 500);")

        time.sleep(2)

        slider = driver.find_element(By.NAME, "liq_min")
        driver.execute_script("arguments[0].value = arguments[1];", slider, '479000')

        search_button = driver.find_element(By.NAME, "submit")
        driver.execute_script("document.querySelector('.bt-scrolltop').style.display = 'none';")
        ActionChains(driver).move_to_element(search_button).perform()
        search_button.click()

    except Exception as e:
        print("Error while filtering companies:", str(e))

def collection_tickers_fundamentus(driver, timeout=20):
    """
    Coleta os tickers e nomes das empresas exibidas após aplicar o filtro no Fundamentus.
    
    - Varre a tabela de resultados e extrai ticker e nome da empresa.
    - Salva os resultados em JSON na pasta `files_database/json/companies_of_fundamentus.json`.
    
    Args:
        driver: Instância do WebDriver após aplicar o filtro.
        timeout (int): Tempo máximo (em segundos) de espera para os resultados carregarem.
    """
    try:
        wait = WebDriverWait(driver, timeout)

        elementos = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "table tbody tr td:first-child a")
            )
        )

        resultados = []
        for el in elementos:
            ticker = el.text.strip()
            empresa = el.get_attribute("data-original-title").strip()
            resultados.append((ticker, empresa))

        utils.save_json(resultados, "files_database/json/jsons_selection_of_companies/companies_of_fundamentus.json")

    except Exception as e:
        print("Error while collecting tickets:", str(e))
