from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_lucro_liquido: int, index_receita_liquida: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Lucro Líquido e Receita Líquida de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_lucro_liquido (int): Índice da linha do Lucro Líquido no DataFrame.
        index_receita_liquida (int): Índice da linha da Receita Líquida no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [receita_liquida, margem_de_lucro] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_receita_liquida, index_lucro_liquido):
        return None

    receita_liquida = df.iloc[index_receita_liquida, :].tolist()
    lucro_liquido = df.iloc[index_lucro_liquido, :].tolist()
    return [receita_liquida, lucro_liquido]


def _compute_margem_de_lucro(receita_liquida: List[float], lucro_liquido: List[float]) -> List[Optional[float]]:
    """
    Calcula a Margem de Lucro = Lucro Líquido / Receita Líquida para cada período.

    Args:
        receita_liquida (List[float]): Valores da Receita Líquida.
        lucro_liquido (List[float]): Valores do Lucro Líquido.

    Retorno:
        List[Optional[float]]: Lista com valores de Margem de Lucro ou None quando não for possível calcular.
    """
    margem_de_lucro = []
    for i in range(len(receita_liquida)):
        if receita_liquida[i] is None or lucro_liquido[i] is None or receita_liquida[i] == 0:
            margem_de_lucro.append(0)
        else:
            margem_de_lucro.append(lucro_liquido[i] / receita_liquida[i])
    return margem_de_lucro


def _update_csv_with_margem_de_lucro(file_path: str, margem_de_lucro: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Margem de Lucro ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        margem_de_lucro (List[Optional[float]]): Valores calculados de Margem de Lucro.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_margem = pd.DataFrame([margem_de_lucro], columns=df.columns, index=['Margem de Lucro'])
    df_updated = pd.concat([df, df_margem], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_margem_lucro_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo da Margem de Lucro para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Receita Líquida e Lucro Líquido
            - Calcula a Margem de Lucro
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_LUCRO_LIQUIDO = 7
        INDEX_RECEITA_LIQUIDA = 5

        print(f"[PROCESS] Iniciando o cálculo da Margem de Lucro.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_LUCRO_LIQUIDO, INDEX_RECEITA_LIQUIDA)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo da Margem de Lucro.")

                receita_liquida, lucro_liquido = data
                margem_de_lucro = _compute_margem_de_lucro(receita_liquida, lucro_liquido)

                _update_csv_with_margem_de_lucro(file_path, margem_de_lucro)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo da Margem de Lucro: {e}")
