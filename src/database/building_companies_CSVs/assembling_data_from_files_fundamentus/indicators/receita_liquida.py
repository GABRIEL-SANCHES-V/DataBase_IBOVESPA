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

def get_receita_liquida_data() -> None:
    """
    Extrai e consolida os dados de 'Receita Líquida' de todas as empresas.

    Fluxo do método:
        1. Carrega a lista de empresas válidas (final_companies.json).
        2. Para cada empresa:
            - Abre o arquivo Excel exportado do Fundamentus.
            - Extrai as datas e a linha de 'Receita Líquida'.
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

        print("[PROCESS] Extração de dados de Receita Líquida:")

        for i, company_name in enumerate(tqdm(list_of_companies.keys())):
            file_path = os.path.join(files_fundamentus_directory, f'{company_name}.xlsx')

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo Excel não encontrado para {company_name}.")

            df_csv = pd.read_csv(os.path.join(CSVs_directory, f'{company_name}.csv'), index_col=0)
            df_Dem_Result = utils.load_company_excel(file_path, "Dem. Result.")

            datas_csv = df_csv.columns.tolist()
            data_Dem_Result = df_Dem_Result.iloc[0, 1:].tolist()

            dict_receitas_liquidas = {data: None for data in datas_csv}

            if df_Dem_Result.shape[0] == 23:
                receita_liquida = df_Dem_Result.iloc[1, 1:].tolist()

                for di in range(len(receita_liquida)):
                    if pd.isna(receita_liquida[di]):
                        receita_liquida[di] = 0

                receita_liquida = _fix_zero_values(receita_liquida)

                for data in dict_receitas_liquidas.keys():
                    if data in data_Dem_Result:
                        position = data_Dem_Result.index(data)
                        dict_receitas_liquidas[data] = receita_liquida[position]


            if df_Dem_Result.shape[0] == 25:
                receita_liquida = df_Dem_Result.iloc[3, 1:].tolist()

                for di in range(len(receita_liquida)):
                    if pd.isna(receita_liquida[di]):
                        receita_liquida[di] = 0

                receita_liquida = _fix_zero_values(receita_liquida)

                for data in dict_receitas_liquidas.keys():
                    if data in data_Dem_Result:
                        position = data_Dem_Result.index(data)
                        dict_receitas_liquidas[data] = receita_liquida[position]

            dict_receitas_liquidas = {k: 0 if v is None else v for k, v in dict_receitas_liquidas.items()}

            receita_liquida = list(dict_receitas_liquidas.values())

            receita_liquida = _fix_zero_values(receita_liquida)

            if len(datas_csv) != len(receita_liquida):
                raise ValueError(f"Inconsistência de datas para {company_name}.")
            if not datas_csv or all(pd.isna(v) for v in datas_csv):
                raise ValueError(f"Datas inválidas para {company_name}.")
            if not receita_liquida or all(pd.isna(v) for v in receita_liquida):
                raise ValueError(f"Dados de Receita Líquida inválidos para {company_name}.")

            utils.save_to_csv(company_name, datas_csv, receita_liquida, CSVs_directory, "Receita Líquida")

    except Exception as e:
        raise Exception(f"An error occurred while extracting Receita Líquida data: {e}")
