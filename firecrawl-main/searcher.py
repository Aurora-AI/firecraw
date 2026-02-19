"""
Módulo de busca — encontra empresas e órgãos públicos do RJ
usando a API de search do Firecrawl local.
"""
import requests
import time
from urllib.parse import urlparse
from rich.console import Console

from config import (
    FIRECRAWL_BASE_URL, FIRECRAWL_API_KEY,
    MAX_SEARCH_RESULTS, SEARCH_TIMEOUT,
    SEARCH_QUERIES,
)

console = Console()


def _firecrawl_search(query: str) -> list[dict]:
    """Chama /v1/search do Firecrawl e retorna lista de resultados."""
    url = f"{FIRECRAWL_BASE_URL}/v1/search"
    payload = {
        "query": query,
        "limit": MAX_SEARCH_RESULTS,
    }
    headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}"}

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=SEARCH_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", [])
    except requests.exceptions.ConnectionError:
        console.print(f"[red]⚠  Firecrawl offline em {FIRECRAWL_BASE_URL}[/red]")
        return []
    except Exception as e:
        console.print(f"[red]⚠  Erro na busca '{query[:40]}': {e}[/red]")
        return []


def deduplicate_by_domain(entities: list[dict]) -> list[dict]:
    """Remove entidades com o mesmo domínio raiz."""
    seen_domains: set[str] = set()
    unique: list[dict] = []

    for ent in entities:
        url = ent.get("url", "")
        try:
            domain = urlparse(url).netloc.replace("www.", "")
        except Exception:
            domain = url

        if domain and domain not in seen_domains:
            seen_domains.add(domain)
            unique.append(ent)

    return unique


def search_all_entities(
    custom_queries: list[str] | None = None,
    progress_callback=None,
) -> list[dict]:
    """
    Executa todas as queries de busca e retorna lista deduplicada
    de entidades encontradas.

    Cada entidade:
    {
        "url": str,
        "title": str,
        "description": str,
        "query_origin": str,
    }
    """
    queries = custom_queries or SEARCH_QUERIES
    all_entities: list[dict] = []
    seen_urls: set[str] = set()

    total = len(queries)
    for idx, query in enumerate(queries, 1):
        if progress_callback:
            progress_callback(idx, total, query)
        else:
            console.print(f"  [dim]{idx}/{total}[/dim] 🔍 {query[:70]}")

        results = _firecrawl_search(query)

        for item in results:
            url = item.get("url", "").strip()
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            all_entities.append({
                "url": url,
                "title": item.get("title", ""),
                "description": item.get("description", ""),
                "query_origin": query,
            })

        time.sleep(0.5)  # delay gentil para não sobrecarregar

    # Deduplicar por domínio
    all_entities = deduplicate_by_domain(all_entities)

    console.print(f"\n[green]✓ {len(all_entities)} entidades únicas encontradas.[/green]")
    return all_entities
