import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.alavancagem_financeira import process_alavancagem_financeira_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.liquidez_corrente import process_liquidez_corrente_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.giro_de_ativos import process_giro_de_ativos_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.ernings_yield import process_earnings_yield_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.margem_lucro import process_margem_lucro_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.margem_bruta import process_margem_bruta_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.roic import process_roic_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.roa import process_roa_for_companies
from src.database.building_companies_CSVs.assembling_data_from_CSVs.indicators.ev import process_ev_for_companies

def run_assembling_from_CSVs():
    """
    Orquestra o processo de cálculo dos indicadores a partir
    dos dados dos arquivos CSV das empresas.

    Executa em sequência os métodos de extração e consolidação
    dos indicadores financeiros, incluindo:
            - ROA
            - Margem de Lucro
            - Margem Bruta
            - ROIC
            - Earnings Yield
            - EV
            - Alavancagem Financeira
            - Giro de Ativos
            - Liquidez Corrente

    Entradas:
        - Nenhuma entrada direta. Os dados de empresas são carregados
          a partir do arquivo JSON citado acima.

    Saídas:
        - Não há retorno direto.
        - Arquivos CSV são atualizados no diretório
          `files_database/CSVs`, um para cada empresa.

    Exceções:
        - Levanta Exception caso ocorra erro durante qualquer etapa
          do processo de montagem.
    """
    try:
        process_roa_for_companies()
        process_liquidez_corrente_for_companies()
        process_margem_bruta_for_companies()
        process_giro_de_ativos_for_companies()
        process_margem_lucro_for_companies()
        process_alavancagem_financeira_for_companies()
        process_ev_for_companies()
        process_roic_for_companies()
        process_earnings_yield_for_companies()

    except Exception as e:
        raise Exception(f"An error occurred while assembling data from CSVs: {e}")


if __name__ == "__main__":
    try:
        run_assembling_from_CSVs()

    except Exception as e:
        print(f"An error occurred: {e}")
