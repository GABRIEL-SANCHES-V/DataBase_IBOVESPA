from typing import List
import pandas as pd
import shutil
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from src.database import utils
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.custo_de_bens_servicos_vendidos import get_custo_de_bens_servicos_vendidos_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.capital_social_realizado import get_capital_social_realizado_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.divida_de_longo_prazo import get_divida_de_longo_prazo_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.passivo_circulante import get_passivo_circulante_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.patrimonio_liquido import get_patrimonio_liquido_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.capital_investido import get_capital_investido_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.ativo_circulante import get_ativo_circulante_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.receita_liquida import get_receita_liquida_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.lucro_liquido import get_lucro_liquido_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.ativo_total import get_ativo_total_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.ebit import get_ebit_data
from src.database.building_companies_CSVs.assembling_data_from_files_fundamentus.indicators.cfo import get_cfo_data

def CSVs_initialize_of_companies(company_names: List[str]):
    """
    Inicializa arquivos CSV para as empresas fornecidas.

    Para cada empresa da lista, verifica se já existe um arquivo CSV
    correspondente no diretório `files_database/CSVs`. Caso não exista,
    cria um arquivo vazio (com DataFrame inicial).

    Args:
        company_names (List[str]): Lista de nomes padronizados das empresas.

    Observações:
        - Os arquivos são salvos no diretório `files_database/CSVs`.
        - Caso o arquivo já exista, nada é sobrescrito.
        - Arquivos são inicializados com um DataFrame vazio.
    """
    try:
        path = 'files_database/CSVs'
        if os.path.exists(path):
            shutil.rmtree(path)

        os.makedirs(path, exist_ok=True)

        for company_name in company_names:
            file_path = f'{path}/{company_name}.csv'

            if not os.path.exists(file_path):
                df = pd.DataFrame()
                df.to_csv(file_path, index=False, float_format='%.4f')

    except Exception as e:
        raise Exception(f"An error occurred while initializing the CSV file: {e}")

def run_assembling_from_fundamentus():
    """
    Orquestra o processo de montagem dos arquivos CSV das empresas
    a partir dos dados extraídos do site Fundamentus.

    Fluxo de execução:
        1. Carrega a lista final de empresas a partir do JSON
           localizado em `files_database/json/final_companies.json`.
        2. Inicializa (ou reinicializa) os arquivos CSV de cada empresa
           no diretório `files_database/CSVs`.
        3. Executa em sequência os métodos de extração e consolidação
           dos indicadores financeiros, incluindo:
                - Ativo Total
                - Ativo Circulante
                - Passivo Circulante
                - Capital Social Realizado
                - Patrimônio Líquido
                - Receita Líquida
                - Custo de Bens/Serviços Vendidos
                - Lucro Líquido
                - EBIT
                - Capital Investido
                - Dívida de Longo Prazo
                - CFO (Fluxo de Caixa Operacional)

    Entradas:
        - Nenhuma entrada direta. Os dados de empresas são carregados
          a partir do arquivo JSON citado acima.

    Saídas:
        - Não há retorno direto.
        - Arquivos CSV são criados/atualizados no diretório
          `files_database/CSVs`, um para cada empresa.

    Exceções:
        - Levanta Exception caso ocorra erro durante qualquer etapa
          do processo de montagem.
    """
    try:
        list_of_companies = utils.load_json('files_database/json/final_companies.json')

        CSVs_initialize_of_companies(
            company_names=list_of_companies.keys()
        )

        get_ativo_total_data()
        get_ativo_circulante_data()
        get_passivo_circulante_data()
        get_capital_social_realizado_data()
        get_patrimonio_liquido_data()
        get_receita_liquida_data()
        get_custo_de_bens_servicos_vendidos_data()
        get_lucro_liquido_data()
        get_ebit_data()
        get_capital_investido_data()
        get_divida_de_longo_prazo_data()
        get_cfo_data()

    except Exception as e:
        raise Exception(f"An error occurred while assembling data from Fundamentus: {e}")


if __name__ == "__main__":
    try:
        run_assembling_from_fundamentus()

    except Exception as e:
        print(f"An error occurred: {e}")
