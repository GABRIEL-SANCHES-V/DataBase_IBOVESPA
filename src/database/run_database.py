
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.database.collecting_metadata_from_companies.run_collecting_metadata_from_companies import run_pipeline_collection_metadata
from src.database.selection_of_companies.run_selection_of_companies import run_collection_companies
from src.database.normalized_spreadsheet_from_fundamentus.run_normalized import run_normalized
from src.database.building_companies_CSVs.run_building_CSVs import run_building_CSVs

console = Console()

def run_database():
    steps = [
        ("Coletar empresas (scraping)", run_collection_companies),
        ("Coletar metadados das empresas (scraping)", run_pipeline_collection_metadata),
        ("Normalizar tabelas financeiras", run_normalized),
        ("Construir arquivos CSV das empresas", run_building_CSVs),
    ]

    results = []

    for step_name, func in steps:
        try:
            console.print(f"[cyan]▶ Executando:[/cyan] {step_name}...")
            func()
            console.print(f"[green]✔ Sucesso:[/green] {step_name}\n")
            results.append((step_name, "✅"))
        except Exception as e:
            console.print(f"[red]✖ Falhou:[/red] {step_name} — erro: {e}")
            results.append((step_name, "❌"))

    table = Table(title="📋 Resultado da execução", box=box.SIMPLE_HEAVY)
    table.add_column("Etapa", style="bold cyan")
    table.add_column("Status", justify="center")

    for name, status in results:
        table.add_row(name, status)

    console.print()
    console.print(Panel(table, title="Checklist Final", subtitle="🏁 Processo concluído", expand=False))

if __name__ == "__main__":
    try:
        run_database()
    except Exception as e:
        console.print(f"[red]✖ Falhou:[/red] Execução do banco de dados — erro: {e}")
