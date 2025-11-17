from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_ativo_total: int, index_caixa_operacional: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Ativo Total e Caixa Operacional de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_ativo_total (int): Índice da linha do Ativo Total no DataFrame.
        index_caixa_operacional (int): Índice da linha do Caixa Operacional no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [caixa_operacional, ativo_total] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_caixa_operacional, index_ativo_total):
        return None

    caixa_operacional = df.iloc[index_caixa_operacional, :].tolist()
    ativo_total = df.iloc[index_ativo_total, :].tolist()
    return [caixa_operacional, ativo_total]


def _compute_ev(ativo_total: List[float], caixa_operacional: List[float]) -> List[Optional[float]]:
    """
    Calcula o EV (Enterprise Value) = Ativo Total - Caixa Operacional para cada período.

    Args:
        ativo_total (List[float]): Valores do Ativo Total.
        caixa_operacional (List[float]): Valores do Caixa Operacional.

    Retorno:
        List[Optional[float]]: Lista com valores de EV ou None quando não for possível calcular.
    """
    ev = []
    for i in range(len(ativo_total)):
        if ativo_total[i] is None or caixa_operacional[i] is None or caixa_operacional[i] == 0:
            ev.append(0)
        else:
            ev.append(ativo_total[i] - caixa_operacional[i])
    return ev


def _update_csv_with_ev(file_path: str, ev: List[Optional[float]]) -> None:
    """
    Adiciona a linha de EV ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        ev (List[Optional[float]]): Valores calculados de EV.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_ev = pd.DataFrame([ev], columns=df.columns, index=['EV'])
    df_updated = pd.concat([df, df_ev], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_ev_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo do EV (Enterprise Value) para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Ativo Total e Caixa Operacional
            - Calcula o EV
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_ATIVO_TOTAL = 0
        INDEX_CAIXA_OPERACIONAL = 11

        print(f"[PROCESS] Iniciando o cálculo da EV.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_ATIVO_TOTAL, INDEX_CAIXA_OPERACIONAL)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo da EV.")

                caixa_operacional, ativo_total = data
                ev = _compute_ev(ativo_total, caixa_operacional)

                _update_csv_with_ev(file_path, ev)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo da EV: {e}")
