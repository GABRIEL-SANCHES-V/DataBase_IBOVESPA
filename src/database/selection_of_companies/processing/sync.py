from typing import List, Dict, Any
import shutil
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from src.database import utils

try:
    from normalize import normalize_company_name as _normalize_company_name

except ImportError:
    from .normalize import normalize_company_name as _normalize_company_name

def _selecting_companies_in_common_status_and_fundamentus(
    status_invest_tickers: List[str],
    fundamentus_tickers: List[List[Any]]
) -> Dict[str, Dict[str, str]]:
    """
    Seleciona empresas que estão presentes em ambas as fontes de dados
    (StatusInvest e Fundamentus).

    Args:
        status_invest_tickers (List[str]): Lista de tickers vindos do StatusInvest.
        fundamentus_tickers (List[List[Any]]): Lista de [ticker, nome_empresa, ...] vindos do Fundamentus.

    Returns:
        Dict[str, Dict[str, str]]: Dicionário com o nome normalizado da empresa como chave
                                   e informações associadas (ticker).
    """
    common_tickers: Dict[str, Dict[str, str]] = {}

    for info in fundamentus_tickers:
        ticker = info[0]
        company_name = info[1]

        if ticker in status_invest_tickers:
            normalized_name = _normalize_company_name(company_name)
            common_tickers[normalized_name] = {"ticker": ticker}

    return common_tickers


def _selecting_companies_with_files(companies: Dict[str, Dict[str, str]]) -> Dict[str, Dict[str, str]]:
    """
    Garante que apenas empresas com arquivos .xlsx associados permaneçam no dicionário.
    Remove empresas sem arquivos e exclui arquivos órfãos (sem empresa correspondente).

    Args:
        companies (Dict[str, Dict[str, str]]): Dicionário de empresas e seus dados.

    Returns:
        Dict[str, Dict[str, str]]: Dicionário atualizado apenas com empresas que possuem arquivos válidos.

    Raises:
        RuntimeError: Se ocorrer erro durante o processo de validação.
    """
    try:
        directory = 'files_database/files_from_fundamentus/files_companies_from_fundamentus_norm'
        directory_used_files = 'files_database/files_from_fundamentus/used_files_from_fundamentus'


        available_files = [f.replace('.xlsx', '') for f in os.listdir(directory) if f.endswith('.xlsx')]
        available_files_set = set(available_files)
        
        registered_companies_set = set(companies.keys())

        missing_files_companies = registered_companies_set - available_files_set

        for company in missing_files_companies:
            companies.pop(company, None)

        shutil.rmtree(directory_used_files, ignore_errors=True)
        os.makedirs(directory_used_files, exist_ok=True)

        for company in companies.keys():
            file_path_old = os.path.join(directory, f"{company}.xlsx")
            file_path_new = os.path.join(directory_used_files, f"{company}.xlsx")
            shutil.copy2(file_path_old, file_path_new)

        return companies

    except Exception as e:
        raise RuntimeError(f"Error checking company files: {e}") from e




def synchronize_company_data() -> Dict[str, Dict[str, str]]:
    """
    Sincroniza os dados das empresas coletados do StatusInvest e Fundamentus.

    Processa os arquivos JSON das duas fontes, identifica empresas em comum
    e salva o resultado em `files_database/json/final_companies.json`.

    Returns:
        Dict[str, Dict[str, str]]: Dicionário final de empresas sincronizadas.

    Raises:
        RuntimeError: Se houver erro durante a sincronização.
    """
    try:
        status_invest_tickers = utils.load_json(
            "files_database/json/jsons_selection_of_companies/companies_of_status_invest.json"
        )
        fundamentus_tickers = utils.load_json(
            "files_database/json/jsons_selection_of_companies/companies_of_fundamentus.json"
        )

        common_tickers = _selecting_companies_in_common_status_and_fundamentus(
            status_invest_tickers, fundamentus_tickers
        )

        utils.save_json(common_tickers, "files_database/json/jsons_selection_of_companies/companies_select.json")

        final_companies = _selecting_companies_with_files(common_tickers)

        utils.save_json(final_companies, "files_database/json/jsons_selection_of_companies/companies_select.json")

        list_files = os.listdir('files_database/files_from_fundamentus/used_files_from_fundamentus')
        list_companies_name_from_files = [f.replace('.xlsx', '') for f in list_files if f.endswith('.xlsx')]
        list_companies_name_from_json = utils.load_json("files_database/json/jsons_selection_of_companies/companies_select.json").keys()

        if sorted(list_companies_name_from_files) == sorted(list_companies_name_from_json):
            print('[INFO] Sincronização concluída com sucesso. JSON final e arquivos estão consistentes.')


    except Exception as e:
        raise RuntimeError(f"Error during data synchronization: {e}") from e
    
if __name__ == "__main__":
    synchronize_company_data()

