import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.run_assembling_from_fundamentus import run_assembling_from_fundamentus
from src.database.building_companies_CSVs.assembling_data_from_CSVs.run_assembling_from_CSVs import run_assembling_from_CSVs


def run_building_CSVs() -> None:
    """
    Orquestra todo o processo de construção dos arquivos CSV das empresas.

    - Executa a coleta inicial de indicadores financeiros brutos (Parte 1).
    - Executa o cálculo dos indicadores derivados (Parte 2).
    - Garante que a base consolidada de cada empresa esteja pronta
      para uso nas próximas etapas de análise.

    Args:
        None

    Returns:
        None
    """
    try:
        run_assembling_from_fundamentus()
        run_assembling_from_CSVs()
    except Exception as e:
        raise Exception(f"An error occurred while building the CSV files: {e}")


if __name__ == "__main__":
    run_building_CSVs()