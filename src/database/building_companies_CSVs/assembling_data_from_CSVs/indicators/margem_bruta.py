from typing import List, Optional
from tqdm import tqdm
import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database import utils

def _extract_financial_data(df: pd.DataFrame, index_receita_liquida: int, index_custo_produtos_vendidos: int) -> Optional[List[List[float]]]:
    """
    Extrai as séries de Receita Líquida e Custo de Produtos Vendidos de um DataFrame.

    Args:
        df (pd.DataFrame): DataFrame com os dados financeiros.
        index_receita_liquida (int): Índice da linha da Receita Líquida no DataFrame.
        index_custo_produtos_vendidos (int): Índice da linha do Custo de Produtos Vendidos no DataFrame.

    Retorno:
        Optional[List[List[float]]]: Lista [receita_liquida, custo_produtos_vendidos] ou None se não houver dados suficientes.
    """
    if df.shape[0] <= max(index_receita_liquida, index_custo_produtos_vendidos):
        return None

    receita_liquida = df.iloc[index_receita_liquida, :].tolist()
    custo_produtos_vendidos = df.iloc[index_custo_produtos_vendidos, :].tolist()
    return [receita_liquida, custo_produtos_vendidos]


def _compute_margem_bruta(receita_liquida: List[float], custo_produtos_vendidos: List[float]) -> List[Optional[float]]:
    """
    Calcula a Margem Bruta = (Receita Líquida - Custo de Produtos Vendidos) / Receita Líquida para cada período.

    Args:
        receita_liquida (List[float]): Valores da Receita Líquida.
        custo_produtos_vendidos (List[float]): Valores do Custo de Produtos Vendidos.

    Retorno:
        List[Optional[float]]: Lista com valores de Margem Bruta ou None quando não for possível calcular.
    """
    margem_bruta = []
    for i in range(len(receita_liquida)):
        if receita_liquida[i] is None or receita_liquida[i] == 0:
            margem_bruta.append(0)
        else:
            margem_bruta.append((receita_liquida[i] - custo_produtos_vendidos[i]) / receita_liquida[i])
    return margem_bruta


def _update_csv_with_margem_bruta(file_path: str, margem_bruta: List[Optional[float]]) -> None:
    """
    Adiciona a linha de Margem Bruta ao CSV existente e sobrescreve o arquivo.

    Args:
        file_path (str): Caminho completo do arquivo CSV a ser atualizado.
        margem_bruta (List[Optional[float]]): Valores calculados de Margem Bruta.
    """
    df = pd.read_csv(file_path, index_col=0)
    df_margem = pd.DataFrame([margem_bruta], columns=df.columns, index=['Margem Bruta'])
    df_updated = pd.concat([df, df_margem], axis=0)
    df_updated.to_csv(file_path, index=True, float_format='%.4f')


def process_margem_bruta_for_companies(directory: str = "files_database/CSVs") -> None:
    """
    Orquestra o cálculo da Margem Bruta para todos os arquivos CSV de empresas.

    Etapas executadas:
        1. Lista os arquivos CSV no diretório informado.
        2. Para cada arquivo:
            - Lê o DataFrame
            - Extrai Receita Líquida e Custo de Produtos Vendidos
            - Calcula o Margem Bruta
            - Atualiza o CSV com os valores calculados

    Args:
        directory (str): Diretório onde estão armazenados os arquivos CSV.
    
    Exceções:
        Exception: Caso ocorra erro em qualquer etapa do processo.
    """
    try:
        files = utils.list_csv_files(directory)

        INDEX_RECEITA_LIQUIDA = 5
        INDEX_CUSTO_PRODUTOS_VENDIDOS = 6

        print(f"[PROCESS] Iniciando o cálculo de Margem Bruta.")

        for file_name in tqdm(files):
            file_path = os.path.join(directory, file_name)
            try:
                df = pd.read_csv(file_path, index_col=0)

                data = _extract_financial_data(df, INDEX_RECEITA_LIQUIDA, INDEX_CUSTO_PRODUTOS_VENDIDOS)
                if data is None:
                    raise Exception("Dados insuficientes para cálculo de Margem Bruta.")

                receita_liquida, custo_produtos_vendidos = data
                margem_bruta = _compute_margem_bruta(receita_liquida, custo_produtos_vendidos)

                _update_csv_with_margem_bruta(file_path, margem_bruta)

            except Exception as file_error:
                raise Exception(f"Erro ao processar '{file_name}': {file_error}")

    except Exception as e:
        raise Exception(f"Erro geral no cálculo de ROA: {e}")
