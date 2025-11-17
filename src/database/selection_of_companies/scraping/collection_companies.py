import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

try:
    from status_investing import *
    from fundamentus import *
except ImportError:
    from .status_investing import *
    from .fundamentus import *

from src.database import utils


def run_collection_companies():
    """
    Executa o processo completo de coleta de empresas/tickers em duas fontes:
    
    1. **StatusInvest**  
       - Abre a página de busca avançada.  
       - Fecha pop-up inicial (se existir).  
       - Aplica filtro de empresas.  
       - Coleta os tickers e salva em JSON.  

    2. **Fundamentus**  
       - Abre a página de busca avançada (versão mobile).  
       - Aplica filtro de liquidez mínima.  
       - Coleta tickers e empresas associadas e salva em JSON.  

    O método garante que o ChromeDriver seja encerrado corretamente, mesmo em caso de erro.
    """
    chrome_driver = None
    try:
        chrome_driver = utils.initialize_chrome_driver(False)
        chrome_driver.get("https://statusinvest.com.br/acoes/busca-avancada")

        try:
            close_popup_in_fundamentus(chrome_driver)
        except Exception:
            pass

        filter_companies_status_invest(chrome_driver)
        collection_tickers_status_invest(chrome_driver)
        chrome_driver.quit()

        chrome_driver = utils.initialize_chrome_driver(show_browser=False)
        chrome_driver.get("https://www.fundamentus.com.br/buscaavancada.php?interface=mobile")

        filter_companies_fundamentus(chrome_driver)
        collection_tickers_fundamentus(chrome_driver)

    except Exception as e:
        raise Exception(f"Erro durante o processo de coleta: {e}")

    finally:
        if chrome_driver:
            try:
                chrome_driver.quit()
            except Exception:
                pass