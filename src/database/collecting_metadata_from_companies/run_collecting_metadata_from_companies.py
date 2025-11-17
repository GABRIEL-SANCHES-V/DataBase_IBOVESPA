import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database.collecting_metadata_from_companies.scraping.collection_metadata import run_collection_metadata

def run_pipeline_collection_metadata() -> bool:
    """
    Executa o pipeline de coleta e sincronização de metadados das empresas.

    Args:
        None

    Returns:
        bool: Retorna True se o processo de coleta e sincronização for concluído com sucesso.

    Raises:
        Exception: Caso ocorra algum erro durante a execução do pipeline.
    """
    try:
        run_collection_metadata()
        return True

    except Exception as e:
        raise Exception(f"Erro ao executar o pipeline de coleta: {e}")
    