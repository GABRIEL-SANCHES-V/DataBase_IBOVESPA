import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils
from src.database.selection_of_companies.scraping import collection_companies
from src.database.selection_of_companies.processing import sync


def run_collection_companies() -> bool:
    """
    Executa o pipeline de coleta e sincronização de empresas.

    1. Coleta os tickers e informações brutas via scraping (StatusInvest e Fundamentus).
    2. Sincroniza os dados coletados para manter apenas empresas válidas em comum.
    3. Salva os resultados finais em arquivos JSON.

    Returns:
        bool: True se todo o processo rodar com sucesso.

    Raises:
        RuntimeError: Se ocorrer erro durante o processo de coleta ou sincronização.
    """
    try:
        collection_companies.run_collection_companies()
        sync.synchronize_company_data()

        print(f'[INFO] Coleta concluída com sucesso {len(os.listdir("files_database/used_files_from_fundamentus"))} arquivos e {len(utils.load_json("files_database/json/jsons_selection_of_companies/companies_select.json"))} empresas no JSON.')

        return True
    except Exception as e:
        raise RuntimeError(f"Error during the collection process: {e}") from e
