from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_assets: int, index_net_income: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Ativo Total e Lucro Líquido de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_assets (int): Índice da linha do Ativo Total no DataFrame.
        index_net_income (int): Índice da linha do Lucro Líquido no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [total_assets, net_income] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_assets, index_net_income):
        return None

    total_assets = df.iloc[index_assets, :].tolist()
    net_income = df.iloc[index_net_income, :].tolist()
    return [total_assets, net_income]


def _compute_roa(total_assets: List[float], net_income: List[float]) -> List[Optional[float]]:
    """
    Calcula o ROA = (Lucro Líquido / Ativo Total) * 100 para cada período.

    Args:
        total_assets (List[float]): Valores do Ativo Total.
        net_income (List[float]): Valores do Lucro Líquido.

    Retorno:
        List[Optional[float]]: Lista com valores de ROA ou None quando não for possível calcular.
    """
    roa = []
    for i in range(len(total_assets)):
        if total_assets[i] is None or total_assets[i] == 0:
            roa.append(None)
        else:
            roa.append((net_income[i] / total_assets[i]) * 100)
    return roa


def _update_csv_with_roa(file_path: str, roa: List[Optional[float]]) -> None:
    """
    Adiciona a linha de ROA ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        roa (List[Optional[float]]): Valores calculados de ROA.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_roa = pd.DataFrame([roa], columns=df.columns, index=['ROA'])
    df_updated = pd.concat([df, df_roa], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_roa_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo do ROA para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Ativo Total e Lucro Líquido
            - Calcula o ROA
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_ATIVO_TOTAL = 0
        INDEX_LUCRO_LIQUIDO = 7

        print(f"[PROCESS] Iniciando o cálculo de ROA.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_ATIVO_TOTAL, INDEX_LUCRO_LIQUIDO)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo de ROA.")

                total_assets, net_income = data
                roa = _compute_roa(total_assets, net_income)

                _update_csv_with_roa(file_path, roa)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo de ROA: {e}")
