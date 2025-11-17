
def normalize_company_name(name: str) -> str:
    """
    Normaliza o nome da empresa para ser usado como chave no JSON final.
    - Substitui espaços, hífens e pontos por "_".
    - Remove "_" final, caso exista.

    Args:
        name (str): Nome da empresa original.

    Returns:
        str: Nome normalizado.
    """
    normalized = name.replace(" ", "_").replace("-", "_").replace(".", "_").replace("/", "_").replace("-", "_")
    return normalized[:-1] if normalized.endswith("_") else normalized
