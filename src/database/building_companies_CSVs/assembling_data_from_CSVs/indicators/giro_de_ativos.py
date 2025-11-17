from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_receita_liquida: int, index_ativo_total: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Receita Líquida e Giro de Ativos de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_receita_liquida (int): Índice da linha da Receita Líquida no DataFrame.
        index_ativo_total (int): Índice da linha do Ativo Total no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [receita_liquida, giro_de_ativos] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_receita_liquida, index_ativo_total):
        return None

    receita_liquida = df.iloc[index_receita_liquida, :].tolist()
    ativo_total = df.iloc[index_ativo_total, :].tolist()
    return [receita_liquida, ativo_total]


def _compute_giro_de_ativos(receita_liquida: List[float], ativo_total: List[float]) -> List[Optional[float]]:
    """
    Calcula o Giro de Ativos = Receita Líquida / Ativo Total para cada período.

    Args:
        receita_liquida (List[float]): Valores da Receita Líquida.
        ativo_total (List[float]): Valores do Ativo Total.

    Retorno:
        List[Optional[float]]: Lista com valores de Giro de Ativos ou None quando não for possível calcular.
    """
    giro_de_ativos = []
    for i in range(len(receita_liquida)):
        if receita_liquida[i] is None or ativo_total[i] is None or ativo_total[i] == 0:
            giro_de_ativos.append(0)
        else:
            giro_de_ativos.append(receita_liquida[i] / ativo_total[i])
    return giro_de_ativos


def _update_csv_with_giro_de_ativos(file_path: str, giro_de_ativos: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Giro de Ativos ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        giro_de_ativos (List[Optional[float]]): Valores calculados de Giro de Ativos.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_giro = pd.DataFrame([giro_de_ativos], columns=df.columns, index=['Giro de Ativos'])
    df_updated = pd.concat([df, df_giro], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_giro_de_ativos_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo do Giro de Ativos para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Receita Líquida e Ativo Total
            - Calcula o Giro de Ativos
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_RECEITA_LIQUIDA = 5
        INDEX_ATIVO_TOTAL = 0

        print(f"[PROCESS] Iniciando o cálculo de Giro de Ativos.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_RECEITA_LIQUIDA, INDEX_ATIVO_TOTAL)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo de Giro de Ativos.")

                receita_liquida, ativo_total = data
                giro_de_ativos = _compute_giro_de_ativos(receita_liquida, ativo_total)

                _update_csv_with_giro_de_ativos(file_path, giro_de_ativos)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo de Giro de Ativos: {e}")
