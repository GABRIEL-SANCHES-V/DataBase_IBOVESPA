import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.database.normalized_spreadsheet_from_fundamentus.normalize.normalize import normalized_id_of_tables

def run_normalized() -> None:
    """
    Executa o processo de normalização das tabelas financeiras.

    Fluxo:
        - Chama a função `normalized_id_of_tables`, responsável por
          ajustar os identificadores das planilhas originais do Fundamentus
          e salvar versões corrigidas no diretório de saída.

    Entradas:
        - Nenhuma entrada direta. Utiliza os arquivos Excel disponíveis em:
          `files_database/backup/files_companies_from_fundamentus_originais/`.

    Saídas:
        - Arquivos Excel normalizados em:
          `files_database/backup/files_companies_from_fundamentus_norm/`.

    Exceções:
        - Lança Exception caso ocorra falha em qualquer etapa do processo.
    """
    try:
        normalized_id_of_tables()

    except Exception as e:
        raise Exception(f"[ERRO] Falha durante a execução de run_normalized: {e}")

if __name__ == "__main__":
    try:
        run_normalized()
    except Exception as e:
        print(f"[ERRO] Falha na execução do script: {e}")
