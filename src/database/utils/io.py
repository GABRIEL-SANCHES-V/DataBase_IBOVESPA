from typing import Any, List
import pandas as pd
import json
import os

def save_json(data: Any, filename: str) -> bool:
    """
    Salva dados em formato JSON em um arquivo.

    Args:
        data (Any): Os dados a serem salvos (dict, list, etc).
        filename (str): Caminho do arquivo onde será salvo.

    Returns:
        bool: True se o arquivo foi salvo com sucesso.

    Raises:
        RuntimeError: Se ocorrer erro ao salvar o arquivo.
    """
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        return True
    except Exception as e:
        raise RuntimeError(f"Error while saving JSON to {filename}: {e}")


def load_json(filename: str) -> dict:
    """
    Carrega dados de um arquivo JSON.

    Args:
        filename (str): Caminho do arquivo a ser lido.

    Returns:
        dict: Conteúdo do arquivo JSON.

    Raises:
        RuntimeError: Se ocorrer erro ao carregar o arquivo.
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise RuntimeError(f"Error while loading JSON from {filename}: {e}")
    

def load_company_excel(file_path: str, spread: str = None) -> pd.DataFrame:
    """
    Carrega o arquivo Excel de uma empresa.

    Args:
        file_path (str): Caminho do arquivo .xlsx.

    Returns:
        pd.DataFrame: DataFrame com os dados carregados.
    """
    if spread is None:
        return pd.read_excel(file_path, engine='openpyxl')
    else:
        return pd.read_excel(file_path, engine='openpyxl', sheet_name=spread)


def save_to_csv(company_name: str, datas: List[str], info: List[float], output_dir: str, index: str, first_save: bool = False):
    """
    Salva os dados no CSV da empresa.

    Args:
        company_name (str): Nome da empresa.
        datas (List[str]): Lista de datas.
        info (List[float]): Série de valores corrigida.
        output_dir (str): Diretório de saída dos CSVs.
        index (str): Nome do índice para o DataFrame.
        first_save (bool): Indica se é a primeira vez que os dados estão sendo salvos.
    """

    df_info = pd.DataFrame(
        [info],
        index=[index],
        columns=datas
    )

    if not first_save:
        df_original = pd.read_csv(os.path.join(output_dir, f'{company_name}.csv'), index_col=0)
        df_info = pd.concat([df_original, df_info], axis=0)

    output_path = os.path.join(output_dir, f'{company_name}.csv')
    with open(output_path, 'w', encoding='utf-8') as f:
        df_info.to_csv(f, index=True)

def list_csv_files(directory: str) -> List[str]:
    """
    Lista todos os arquivos CSV em um diretório.
    
    Args:
        directory (str): Caminho do diretório a ser verificado.

    Retorno:
        List[str]: Lista de nomes de arquivos CSV encontrados.
    
    Exceções:
        FileNotFoundError: Se o diretório não existir ou não contiver arquivos CSV.
    """
    if not os.path.exists(directory):
        raise FileNotFoundError(f"O diretório '{directory}' não existe.")
    files = [f for f in os.listdir(directory) if f.endswith('.csv')]
    if not files:
        raise FileNotFoundError(f"Nenhum arquivo CSV encontrado no diretório '{directory}'.")
    return files
