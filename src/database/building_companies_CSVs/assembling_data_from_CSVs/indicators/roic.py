from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_ebit: int, index_capital_investido: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de EBIT e Capital Investido de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_ebit (int): Índice da linha do EBIT no DataFrame.
        index_capital_investido (int): Índice da linha do Capital Investido no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [ebit, capital_investido] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_capital_investido, index_ebit):
        return None

    ebit = df.iloc[index_ebit, :].tolist()
    capital_investido = df.iloc[index_capital_investido, :].tolist()
    return [ebit, capital_investido]


def _compute_roic(ebit: List[float], capital_investido: List[float]) -> List[Optional[float]]:
    """
    Calcula o ROIC (Return on Invested Capital) = EBIT / Capital Investido para cada período.

    Args:
        ebit (List[float]): Valores do EBIT.
        capital_investido (List[float]): Valores do Capital Investido.

    Retorno:
        List[Optional[float]]: Lista com valores de ROIC ou None quando não for possível calcular.
    """
    roic = []
    for i in range(len(ebit)):
        if ebit[i] is None or capital_investido[i] is None or capital_investido[i] == 0:
            roic.append(0)
        else:
            roic.append(ebit[i] / capital_investido[i])
    return roic

def _update_csv_with_roic(file_path: str, roic: List[Optional[float]]) -> None:
    """
    Adiciona a linha de ROIC ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        roic (List[Optional[float]]): Valores calculados de ROIC.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_roic = pd.DataFrame([roic], columns=df.columns, index=['ROIC'])
    df_updated = pd.concat([df, df_roic], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_roic_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo do ROIC (Return on Invested Capital) para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai EBIT e Capital Investido
            - Calcula o ROIC
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_EBIT = 8
        INDEX_CAPITAL_INVESTIDO = 9

        print(f"[PROCESS] Iniciando o cálculo da ROIC.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_EBIT, INDEX_CAPITAL_INVESTIDO)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo da ROIC.")

                ebit, capital_investido = data
                roic = _compute_roic(ebit, capital_investido)

                _update_csv_with_roic(file_path, roic)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo da ROIC: {e}")
