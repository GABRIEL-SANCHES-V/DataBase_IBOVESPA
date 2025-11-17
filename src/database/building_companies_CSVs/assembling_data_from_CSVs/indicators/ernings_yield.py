from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_ebit: int, index_ev: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de EBIT e EV (Enterprise Value) de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_ebit (int): Índice da linha do EBIT no DataFrame.
        index_ev (int): Índice da linha do EV no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [ebit, ev] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_ev, index_ebit):
        return None

    ebit = df.iloc[index_ebit, :].tolist()
    ev = df.iloc[index_ev, :].tolist()
    return [ebit, ev]


def _compute_earnings_yield(ebit: List[float], ev: List[float]) -> List[Optional[float]]:
    """
    Calcula o Earnings Yield = EBIT / EV para cada período.

    Args:
        ebit (List[float]): Valores do EBIT.
        ev (List[float]): Valores do EV.

    Retorno:
        List[Optional[float]]: Lista com valores de Earnings Yield ou None quando não for possível calcular.
    """
    earnings_yield = []
    for i in range(len(ebit)):
        if ebit[i] is None or ev[i] is None or ev[i] == 0:
            earnings_yield.append(0)
        else:
            earnings_yield.append(ebit[i] / ev[i])
    return earnings_yield

def _update_csv_with_earnings_yield(file_path: str, earnings_yield: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Earnings Yield ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        earnings_yield (List[Optional[float]]): Valores calculados de Earnings Yield.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_earnings_yield = pd.DataFrame([earnings_yield], columns=df.columns, index=['Earnings Yield'])
    df_updated = pd.concat([df, df_earnings_yield], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_earnings_yield_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo do Earnings Yield para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai EBIT e EV
            - Calcula o Earnings Yield
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_EBIT = 8
        INDEX_EV = 18

        print(f"[PROCESS] Iniciando o cálculo da Earnings Yield.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_EBIT, INDEX_EV)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo da Earnings Yield.")

                ebit, ev = data
                earnings_yield = _compute_earnings_yield(ebit, ev)

                _update_csv_with_earnings_yield(file_path, earnings_yield)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo da Earnings Yield: {e}")
