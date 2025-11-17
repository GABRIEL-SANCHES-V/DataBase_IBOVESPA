from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_ativo_total: int, index_patrimonio_liquido: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Ativo Total e Patrimônio Líquido de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_ativo_total (int): Índice da linha do Ativo Total no DataFrame.
        index_patrimonio_liquido (int): Índice da linha do Patrimônio Líquido no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [patrimonio_liquido, ativo_total] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_patrimonio_liquido, index_ativo_total):
        return None

    patrimonio_liquido = df.iloc[index_patrimonio_liquido, :].tolist()
    ativo_total = df.iloc[index_ativo_total, :].tolist()
    return [patrimonio_liquido, ativo_total]


def _compute_alavancagem_financeira(ativo_total: List[float], patrimonio_liquido: List[float]) -> List[Optional[float]]:
    """
    Calcula a Alavancagem Financeira = Ativo Total / Patrimônio Líquido para cada período.

    Args:
        ativo_total (List[float]): Valores do Ativo Total.
        patrimonio_liquido (List[float]): Valores do Patrimônio Líquido.

    Retorno:
        List[Optional[float]]: Lista com valores de Alavancagem Financeira ou None quando não for possível calcular.
    """
    alavancagem_financeira = []
    for i in range(len(ativo_total)):
        if ativo_total[i] is None or patrimonio_liquido[i] is None or patrimonio_liquido[i] == 0:
            alavancagem_financeira.append(0)
        else:
            alavancagem_financeira.append(ativo_total[i] / patrimonio_liquido[i])
    return alavancagem_financeira


def _update_csv_with_alavancagem_financeira(file_path: str, alavancagem_financeira: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Alavancagem Financeira ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        alavancagem_financeira (List[Optional[float]]): Valores calculados de Alavancagem Financeira.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_alavancagem = pd.DataFrame([alavancagem_financeira], columns=df.columns, index=['Alavancagem Financeira'])
    df_updated = pd.concat([df, df_alavancagem], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_alavancagem_financeira_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo da Alavancagem Financeira para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Ativo Total e Patrimônio Líquido
            - Calcula a Alavancagem Financeira
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_ATIVO_TOTAL = 0
        INDEX_PATRIMONIO_LIQUIDO = 4

        print(f"[PROCESS] Iniciando o cálculo da Alavancagem Financeira.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_ATIVO_TOTAL, INDEX_PATRIMONIO_LIQUIDO)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo da Alavancagem Financeira.")

                patrimonio_liquido, ativo_total = data
                alavancagem_financeira = _compute_alavancagem_financeira(ativo_total, patrimonio_liquido)

                _update_csv_with_alavancagem_financeira(file_path, alavancagem_financeira)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo da Alavancagem Financeira: {e}")
