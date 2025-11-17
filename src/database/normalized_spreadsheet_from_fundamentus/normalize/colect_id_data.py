import pandas as pd

def _get_balance_sheet_ids(file_path: str) -> pd.Series:
    """
    Lê o arquivo Excel informado e retorna a lista de identificadores
    (nomes das linhas) presentes na aba 'Bal. Patrim.' a partir da segunda linha.

    Args:
        file_path (str): Caminho do arquivo Excel da empresa.

    Returns:
        pd.Series: Série contendo os identificadores extraídos.

    Raises:
        FileNotFoundError: Se o arquivo não for encontrado.
        Exception: Para erros durante a leitura ou processamento.
    """
    try:
        df = pd.read_excel(file_path, sheet_name='Bal. Patrim.')
        return df.iloc[1:, 0]
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
    except Exception as e:
        raise Exception(f"Erro ao extrair identificadores do arquivo {file_path}: {e}")


def get_balance_sheet_ids_overall() -> pd.Series:
    """
    Retorna os identificadores (nomes das contas) para empresas não financeiras.

    Fonte:
        - Arquivo exemplo: AZUL.xlsx
        - Localização: files_database/backup/files_companies_from_fundamentus_originais/

    Returns:
        pd.Series: Identificadores de linhas do balanço patrimonial.
    """
    path = "files_database/backup/files_companies_from_fundamentus_originais/AZUL.xlsx"
    return _get_balance_sheet_ids(path)


def get_balance_sheet_ids_banks() -> pd.Series:
    """
    Retorna os identificadores (nomes das contas) para empresas do setor bancário.

    Fonte:
        - Arquivo exemplo: BANCO_BMG.xlsx
        - Localização: files_database/backup/files_companies_from_fundamentus_originais/

    Returns:
        pd.Series: Identificadores de linhas do balanço patrimonial.
    """
    path = "files_database/backup/files_companies_from_fundamentus_originais/BANCO_BMG.xlsx"
    return _get_balance_sheet_ids(path)

