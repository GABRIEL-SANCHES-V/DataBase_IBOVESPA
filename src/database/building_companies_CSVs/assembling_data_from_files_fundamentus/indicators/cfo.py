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

def get_cfo_data() -> None:
    """
    Extrai e consolida os dados de 'CFO' de todas as empresas.

    Fluxo do método:
        1. Carrega a lista de empresas válidas (final_companies.json).
        2. Para cada empresa:
            - Abre o arquivo Excel exportado do Fundamentus.
            - Extrai as datas e as linhas para se calcular o 'CFO'. 
                - CFO (overal)= Lucro Liquido + (6,5% * Imobilizado) + contas a Receber + Estoques + Fornecedores + Provisões
                - CFO (Bancos) = Receitas da Intermediação Financeira + Despesas da Intermediação Financeira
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

        print("[PROCESS] Extração de dados de CFO:")

        for i, company_name in enumerate(tqdm(list_of_companies.keys())):
            file_path = os.path.join(files_fundamentus_directory, f'{company_name}.xlsx')

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo Excel não encontrado para {company_name}.")

            df = utils.load_company_excel(file_path)
            df_csv = pd.read_csv(os.path.join(CSVs_directory, f'{company_name}.csv'), index_col=0)
            df_Dem_Result = utils.load_company_excel(file_path, "Dem. Result.")

            datas_csv = df_csv.columns.tolist()
            data_Dem_Result = df_Dem_Result.iloc[0, 1:].tolist()


            if df_Dem_Result.shape[0] == 23:
                dict_cfo = {data: None for data in datas_csv}

                receita_da_intermediacao_financeira = df.iloc[1, 1:].tolist()
                despesas_da_intermediacao_financeira = df.iloc[2, 1:].tolist()

                receita_da_intermediacao_financeira = _fix_zero_values(receita_da_intermediacao_financeira)
                despesas_da_intermediacao_financeira = _fix_zero_values(despesas_da_intermediacao_financeira)

                receita_da_intermediacao_financeira = [0 if pd.isna(value) else value for value in receita_da_intermediacao_financeira]
                despesas_da_intermediacao_financeira = [0 if pd.isna(value) else value for value in despesas_da_intermediacao_financeira]

                cfo = [receita_da_intermediacao_financeira[i] - despesas_da_intermediacao_financeira[i] for i in range(len(receita_da_intermediacao_financeira))]

                for data in dict_cfo.keys():
                    if data in data_Dem_Result:
                        position = data_Dem_Result.index(data)
                        dict_cfo[data] = cfo[position]

                dict_cfo = {k: 0 if v is None else v for k, v in dict_cfo.items()}

                cfo = list(dict_cfo.values())

            if df.shape[0] == 56:

                lucro_liquido = df_csv.iloc[7, 0:].tolist()
                imobilizado = df.iloc[22, 1:].tolist()
                contas_a_receber = df.iloc[5, 1:].tolist()
                estoques = df.iloc[6, 1:].tolist()
                fornecedores = df.iloc[20, 1:].tolist()
                provisoes = df.iloc[34, 1:].tolist()

                lucro_liquido = _fix_zero_values(lucro_liquido)
                imobilizado = _fix_zero_values(imobilizado)
                contas_a_receber = _fix_zero_values(contas_a_receber)
                estoques = _fix_zero_values(estoques)
                fornecedores = _fix_zero_values(fornecedores)
                provisoes = _fix_zero_values(provisoes)

                lucro_liquido = [0 if pd.isna(value) else value for value in lucro_liquido]
                imobilizado = [0 if pd.isna(value) else value for value in imobilizado]
                contas_a_receber = [0 if pd.isna(value) else value for value in contas_a_receber]
                estoques = [0 if pd.isna(value) else value for value in estoques]
                fornecedores = [0 if pd.isna(value) else value for value in fornecedores]
                provisoes = [0 if pd.isna(value) else value for value in provisoes]

                cfo = [lucro_liquido[i] + (0.065 * imobilizado[i]) + contas_a_receber[i] + estoques[i] + fornecedores[i] + provisoes[i] for i in range(len(lucro_liquido))]


            cfo = _fix_zero_values(cfo)

            if len(datas_csv) != len(cfo):
                raise ValueError(f"Inconsistência de datas para {company_name}.")
            if not datas_csv or all(pd.isna(v) for v in datas_csv):
                raise ValueError(f"Datas inválidas para {company_name}.")
            if not cfo or all(pd.isna(v) for v in cfo):
                raise ValueError(f"Dados de CFO inválidos para {company_name}.")

            utils.save_to_csv(company_name, datas_csv, cfo, CSVs_directory, "CFO")

    except Exception as e:
        raise Exception(f"An error occurred while extracting CFO data: {e}")