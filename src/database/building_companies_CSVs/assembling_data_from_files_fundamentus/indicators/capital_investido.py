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

def get_capital_investido_data() -> None:
    """
    Extrai e consolida os dados de 'Capital Investido' de todas as empresas.

    Fluxo do método:
        1. Carrega a lista de empresas válidas (final_companies.json).
        2. Para cada empresa:
            - Abre o arquivo Excel exportado do Fundamentus.
            - Extrai as datas e a linha para se calcular o 'Capital Investido'.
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

        print("[PROCESS] Extração de dados de Capital Investido:")

        for i, company_name in enumerate(tqdm(list_of_companies.keys())):
            file_path = os.path.join(files_fundamentus_directory, f'{company_name}.xlsx')

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo Excel não encontrado para {company_name}.")

            df = utils.load_company_excel(file_path)

            datas = df.iloc[0, 1:].tolist()

            if df.shape[0] == 57:
                capital_investido = df.iloc[50, 1:].tolist()

                for idx in range(len(capital_investido)):
                    if pd.isna(capital_investido[idx]):
                        capital_investido[idx] = 0

            elif df.shape[0] == 56:
                contas_a_receber = df.iloc[5, 1:].tolist()
                estoques = df.iloc[6, 1:].tolist()
                imobilizado = df.iloc[22, 1:].tolist()
                intangivel = df.iloc[23, 1:].tolist()
                passivo_circulante = df.iloc[26, 1:].tolist()

                contas_a_receber = _fix_zero_values(contas_a_receber)
                estoques = _fix_zero_values(estoques)
                imobilizado = _fix_zero_values(imobilizado)
                intangivel = _fix_zero_values(intangivel)
                passivo_circulante = _fix_zero_values(passivo_circulante)

                contas_a_receber = [0 if pd.isna(value) else value for value in contas_a_receber]
                estoques = [0 if pd.isna(value) else value for value in estoques]
                imobilizado = [0 if pd.isna(value) else value for value in imobilizado]
                intangivel = [0 if pd.isna(value) else value for value in intangivel]
                passivo_circulante = [0 if pd.isna(value) else value for value in passivo_circulante]

                capital_investido = [((contas_a_receber[i] + estoques[i] + imobilizado[i] + intangivel[i]) - passivo_circulante[i] * 0.7) for i in range(len(contas_a_receber))]


            capital_investido = _fix_zero_values(capital_investido)

            if len(datas) != len(capital_investido):
                raise ValueError(f"Inconsistência de datas para {company_name}.")
            if not datas or all(pd.isna(v) for v in datas):
                raise ValueError(f"Datas inválidas para {company_name}.")
            if not capital_investido or all(pd.isna(v) for v in capital_investido):
                raise ValueError(f"Dados de Capital Investido inválidos para {company_name}.")

            utils.save_to_csv(company_name, datas, capital_investido, CSVs_directory, "Capital_Investido")

    except Exception as e:
        raise Exception(f"An error occurred while extracting Capital Investido data: {e}")