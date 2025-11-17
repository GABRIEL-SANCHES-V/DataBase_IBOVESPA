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

def get_capital_social_realizado_data() -> None:
    """
    Extrai e consolida os dados de 'Capital Social Realizado' de todas as empresas.

    Fluxo do método:
        1. Carrega a lista de empresas válidas (final_companies.json).
        2. Para cada empresa:
            - Abre o arquivo Excel exportado do Fundamentus.
            - Extrai as datas e a linha de 'Capital Social Realizado'.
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

        print("[PROCESS] Extração de dados de Capital Social Realizado:")

        for i, company_name in enumerate(tqdm(list_of_companies.keys())):
            file_path = os.path.join(files_fundamentus_directory, f'{company_name}.xlsx')

            if not os.path.exists(file_path):
                print(f"[ERRO] Arquivo não encontrado para {company_name} ({i}).")
                continue

            df = utils.load_company_excel(file_path)

            datas = df.iloc[0, 1:].tolist()

            if df.shape[0] == 57:
                capital_social_realizado = df.iloc[51, 1:].tolist()

                for idx in range(len(capital_social_realizado)):
                    if pd.isna(capital_social_realizado[idx]):
                        capital_social_realizado[idx] = 0

            if df.shape[0] == 56:
                capital_social_realizado = df.iloc[47, 1:].tolist()

                for idx in range(len(capital_social_realizado)):
                    if pd.isna(capital_social_realizado[idx]):
                        capital_social_realizado[idx] = 0

            capital_social_realizado = _fix_zero_values(capital_social_realizado)

            if len(datas) != len(capital_social_realizado):
                raise ValueError(f"Inconsistência de datas para {company_name}.")
            if not datas or all(pd.isna(v) for v in datas):
                raise ValueError(f"Datas inválidas para {company_name}.")
            if not capital_social_realizado or all(pd.isna(v) for v in capital_social_realizado):
                raise ValueError(f"Dados de Capital Social Realizado inválidos para {company_name}.")

            utils.save_to_csv(company_name, datas, capital_social_realizado, CSVs_directory, "Capital Social Realizado")

    except Exception as e:
        raise Exception(f"An error occurred while extracting Capital Social Realizado data: {e}")
