"""
Módulo de mapeamento — descobre todas as URLs de um site
usando /v1/map do Firecrawl.
"""
import requests
from rich.console import Console

from config import (
    FIRECRAWL_BASE_URL, FIRECRAWL_API_KEY,
    MAX_MAP_URLS, SCRAPE_TIMEOUT,
    CONTACT_PAGE_PATTERNS,
)

console = Console()


def map_site(base_url: str) -> list[str]:
    """
    Retorna lista de URLs do site usando Firecrawl /v1/map.
    Prioriza páginas de contato/institucional.
    """
    url = f"{FIRECRAWL_BASE_URL}/v1/map"
    payload = {
        "url": base_url,
        "limit": MAX_MAP_URLS,
        "includeSubdomains": False,
    }
    headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}"}

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=SCRAPE_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        all_urls: list[str] = data.get("links", [])
    except Exception as e:
        console.print(f"[yellow]  ⚠ map falhou {base_url}: {e}[/yellow]")
        return [base_url]

    # Separar páginas de contato das demais
    contact_urls: list[str] = []
    other_urls: list[str] = []

    for u in all_urls:
        lower = u.lower()
        if any(pattern in lower for pattern in CONTACT_PAGE_PATTERNS):
            contact_urls.append(u)
        else:
            other_urls.append(u)

    # Priorizar contato, depois home
    prioritized = contact_urls + [base_url] + other_urls
    # Remover duplicatas mantendo ordem
    seen: set[str] = set()
    result: list[str] = []
    for u in prioritized:
        if u not in seen:
            seen.add(u)
            result.append(u)

    return result
