import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from src.database import utils

try:
    from status_investing import *

except ImportError:
    from .status_investing import *

def run_collection_metadata():
    """
    Executa o processo completo de coleta de informações adicionais das empresas
    já salvas anteriormente em um arquivo JSON.

    Fluxo de execução:
        1. Inicializa o ChromeDriver (modo headless por padrão).
        2. Acessa a página inicial do StatusInvest.
        3. Fecha pop-ups caso apareçam.
        4. Percorre os tickers e coleta informações adicionais (segmento, setor etc.).
        5. Salva os dados coletados em um novo arquivo JSON.

    Garantias:
        - O ChromeDriver é encerrado corretamente no final, 
          mesmo em caso de erro durante o processo.

    Raises:
        Exception: Caso ocorra falha em qualquer etapa da coleta.
    """
    chrome_driver = None
    try:
        chrome_driver = utils.initialize_chrome_driver(False)
        chrome_driver.get("https://statusinvest.com.br/")

        try:
            close_popup_in_fundamentus(chrome_driver)
        except Exception:
            pass

        collect_companies_metadata(chrome_driver)

    except Exception as e:
        raise Exception(f"Erro durante o processo de coleta de informações: {e}")
    finally:
        if chrome_driver:
            try:
                chrome_driver.quit()
            except Exception:
                pass
