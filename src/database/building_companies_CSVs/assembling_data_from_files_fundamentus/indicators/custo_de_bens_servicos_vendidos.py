from typing import List, Dict, Any
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _fix_zero_values(series: List[float]) -> List[float]:
    """
    Corrige valores zerados em uma série numérica, aplicando aproximações
    com base em valores adjacentes.

    Regras aplicadas:
        - Se não for o primeiro elemento, copia o anterior com +2%.
        - Se for o primeiro elemento, tenta usar o próximo válido com -2%.
        - Se houver sequência de zeros, busca o próximo valor não-nulo.

    Args:
        series (List[float]): Lista de valores numéricos.

    Returns:
        List[float]: Lista corrigida sem zeros isolados.
    """
    for i, value in enumerate(series):
        if value == 0:
            if i > 0:
                series[i] = series[i - 1] * 1.02
            else:
                for j in range(i + 1, len(series)):
                    if series[j] != 0:
                        series[i] = series[j] * 0.98
                        break
    return series

def get_custo_de_bens_servicos_vendidos_data() -> None:
    """
    Extrai e consolida os dados de 'Custo de Bens e Serviços Vendidos' de todas as empresas.

    Fluxo do método:
        1. Carrega a lista de empresas válidas (final_companies.json).
        2. Para cada empresa:
            - Abre o arquivo Excel exportado do Fundamentus.
            - Extrai as datas e a linha de 'Custo de Bens e Serviços Vendidos'.
            - Corrige valores zerados aplicando regra de aproximação.
            - Salva em CSV próprio da empresa no diretório consolidado.

    Arquivos de entrada:
        - files_database/json/final_companies.json
        - files_database/files_from_fundamentus/used_files_from_fundamentus/{empresa}.xlsx

    Arquivos de saída:
        - data/infos_companies/{empresa}.csv

    Erros tratados:
        - Falta de arquivo Excel para a empresa.
        - Inconsistência entre número de datas e valores.
        - Colunas com todos os valores nulos.

    Returns:
        None
    """
    try:
        list_of_companies = utils.load_json('files_database/json/final_companies.json')
        files_fundamentus_directory = 'files_database/files_from_fundamentus/used_files_from_fundamentus'
        CSVs_directory = 'files_database/CSVs'

        print("[PROCESS] Extração de dados de Custo de Bens e Serviços Vendidos:")

        for i, company_name in enumerate(tqdm(list_of_companies.keys())):
            file_path = os.path.join(files_fundamentus_directory, f'{company_name}.xlsx')

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo Excel não encontrado para {company_name}.")

            df_csv = pd.read_csv(os.path.join(CSVs_directory, f'{company_name}.csv'), index_col=0)
            df_Dem_Result = utils.load_company_excel(file_path, "Dem. Result.")

            datas_csv = df_csv.columns.tolist()
            data_Dem_Result = df_Dem_Result.iloc[0, 1:].tolist()

            dict_custo_de_bens_servicos_vendidos = {data: None for data in datas_csv}

            if df_Dem_Result.shape[0] == 23:
                custo_de_bens_servicos_vendidos = df_Dem_Result.iloc[2, 1:].tolist()

                for i in range(len(custo_de_bens_servicos_vendidos)):
                    if pd.isna(custo_de_bens_servicos_vendidos[i]):
                        custo_de_bens_servicos_vendidos[i] = 0

                for data in dict_custo_de_bens_servicos_vendidos.keys():
                    if data in data_Dem_Result:
                        position = data_Dem_Result.index(data)
                        dict_custo_de_bens_servicos_vendidos[data] = custo_de_bens_servicos_vendidos[position]


            if df_Dem_Result.shape[0] == 25:
                custo_de_bens_servicos_vendidos = df_Dem_Result.iloc[4, 1:].tolist()

                for i in range(len(custo_de_bens_servicos_vendidos)):
                    if pd.isna(custo_de_bens_servicos_vendidos[i]):
                        custo_de_bens_servicos_vendidos[i] = 0

                for data in dict_custo_de_bens_servicos_vendidos.keys():
                    if data in data_Dem_Result:
                        position = data_Dem_Result.index(data)
                        dict_custo_de_bens_servicos_vendidos[data] = custo_de_bens_servicos_vendidos[position]

            dict_custo_de_bens_servicos_vendidos = {k: 0 if v is None else v for k, v in dict_custo_de_bens_servicos_vendidos.items()}

            custo_de_bens_servicos_vendidos = list(dict_custo_de_bens_servicos_vendidos.values())

            custo_de_bens_servicos_vendidos = _fix_zero_values(custo_de_bens_servicos_vendidos)

            if len(datas_csv) != len(custo_de_bens_servicos_vendidos):
                raise ValueError(f"Inconsistência de datas para {company_name}.")
            if not datas_csv or all(pd.isna(v) for v in datas_csv):
                raise ValueError(f"Datas inválidas para {company_name}.")
            if not custo_de_bens_servicos_vendidos or all(pd.isna(v) for v in custo_de_bens_servicos_vendidos):
                raise ValueError(f"Dados de Custo de Bens e Serviços Vendidos inválidos para {company_name}.")

            utils.save_to_csv(company_name, datas_csv, custo_de_bens_servicos_vendidos, CSVs_directory, "Custo de Bens e Serviços Vendidos")

    except Exception as e:
        raise Exception(f"An error occurred while extracting Custo de Bens e Serviços Vendidos data: {e}")
