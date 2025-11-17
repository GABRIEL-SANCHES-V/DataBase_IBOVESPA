from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_ativo_circulante: int, index_passivo_circulante: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Ativo Circulante e Passivo Circulante de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_assets (int): Índice da linha do Ativo Total no DataFrame.
        index_net_income (int): Índice da linha do Lucro Líquido no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [ativo_circulante, passivo_circulante] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_ativo_circulante, index_passivo_circulante):
        return None

    ativo_circulante = df.iloc[index_ativo_circulante, :].tolist()
    passivo_circulante = df.iloc[index_passivo_circulante, :].tolist()
    return [ativo_circulante, passivo_circulante]


def _compute_liquidez_corrente(ativo_circulante: List[float], passivo_circulante: List[float]) -> List[Optional[float]]:
    """
    Calcula a Liquidez Corrente = (Ativo Circulante / Passivo Circulante) para cada período.

    Args:
        ativo_circulante (List[float]): Valores do Ativo Circulante.
        passivo_circulante (List[float]): Valores do Passivo Circulante.

    Retorno:
        List[Optional[float]]: Lista com valores de Liquidez Corrente ou None quando não for possível calcular.
    """
    liquidez_corrente = []
    for i in range(len(ativo_circulante)):
        if passivo_circulante[i] is None or passivo_circulante[i] == 0:
            liquidez_corrente.append(None)
        else:
            liquidez_corrente.append((ativo_circulante[i] / passivo_circulante[i]) * 100)
    return liquidez_corrente


def _update_csv_with_liquidez_corrente(file_path: str, liquidez_corrente: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Liquidez Corrente ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        liquidez_corrente (List[Optional[float]]): Valores calculados de Liquidez Corrente.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_liquidez = pd.DataFrame([liquidez_corrente], columns=df.columns, index=['Liquidez Corrente'])
    df_updated = pd.concat([df, df_liquidez], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_liquidez_corrente_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo da Liquidez Corrente para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Ativo Circulante e Passivo Circulante
            - Calcula o Liquidez Corrente
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_ATIVO_CIRCULANTE = 1
        INDEX_PASSIVO_CIRCULANTE = 2

        print(f"[PROCESS] Iniciando o cálculo de Liquidez Corrente.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_ATIVO_CIRCULANTE, INDEX_PASSIVO_CIRCULANTE)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo de Liquidez Corrente.")

                ativo_circulante, passivo_circulante = data
                liquidez_corrente = _compute_liquidez_corrente(ativo_circulante, passivo_circulante)

                _update_csv_with_liquidez_corrente(file_path, liquidez_corrente)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo de ROA: {e}")
