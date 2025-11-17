import pandas as pd
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database.normalized_spreadsheet_from_fundamentus.normalize.colect_id_data import (
    get_balance_sheet_ids_overall,
    get_balance_sheet_ids_banks
)


def _save_normalized_file(file_path: str, df_bal: pd.DataFrame, df_res: pd.DataFrame, new_directory: str) -> None:
    """
    Salva os DataFrames normalizados no novo diretório.

    Args:
        file_path (str): Caminho original do arquivo (usado para nome).
        df_bal (pd.DataFrame): DataFrame do Balanço Patrimonial.
        df_res (pd.DataFrame): DataFrame da Demonstração de Resultados.
        new_directory (str): Diretório de saída.
    """
    new_path = os.path.join(new_directory, os.path.basename(file_path))
    with pd.ExcelWriter(new_path, engine="openpyxl", mode="w") as writer:
        df_bal.to_excel(writer, sheet_name="Bal. Patrim.", index=False)
        df_res.to_excel(writer, sheet_name="Dem. Result.", index=False)


def normalized_id_of_tables() -> None:
    """
    Normaliza os identificadores das tabelas financeiras das empresas.

    Regras aplicadas:
        - Para empresas bancárias (arquivos com 57 linhas no balanço):
            * Verifica se o identificador já está consistente.
            * Caso contrário, insere coluna 'Datas' baseada no padrão de bancos.
        - Para empresas não financeiras (arquivos com 56 linhas):
            * Verifica se o identificador já está consistente.
            * Caso contrário, insere coluna 'Datas' baseada no padrão geral.

    Entradas:
        - Arquivos Excel em `files_database/backup/files_companies_from_fundamentus_originais/`
          contendo duas abas: "Bal. Patrim." e "Dem. Result.".

    Saídas:
        - Arquivos Excel normalizados no diretório
          `files_database/backup/files_companies_from_fundamentus_norm/`.

    Raises:
        Exception: Caso ocorra erro durante leitura, normalização ou escrita dos arquivos.
    """
    try:
        id_overall = get_balance_sheet_ids_overall()
        id_banks = get_balance_sheet_ids_banks()

        directory = "files_database/backup/files_companies_from_fundamentus_originais"
        new_directory = "files_database/backup/files_companies_from_fundamentus_norm"
        os.makedirs(new_directory, exist_ok=True)

        for file in os.listdir(directory):
            if not file.endswith(".xlsx"):
                continue

            file_path = os.path.join(directory, file)
            try:
                df_bal = pd.read_excel(file_path, sheet_name="Bal. Patrim.")
                df_res = pd.read_excel(file_path, sheet_name="Dem. Result.")

                if df_bal.shape[0] == 57:
                    if df_bal.iloc[1, 0] not in id_banks.tolist():
                        df_bal.insert(0, "Datas", id_banks)

                elif df_bal.shape[0] == 56:
                    if df_bal.iloc[1, 0] not in id_overall.tolist():
                        df_bal.insert(0, "Datas", id_overall)

                else:
                    raise ValueError(f"[AVISO] Estrutura inesperada no arquivo {file}.")

                _save_normalized_file(file_path, df_bal, df_res, new_directory)

            except Exception as file_error:
                raise Exception(f"[ERRO] Falha ao processar {file}: {file_error}")

    except Exception as e:
        raise Exception(f"Erro na normalização das tabelas: {e}")
