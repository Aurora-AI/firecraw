"""
Módulo de scraping — extrai contatos (e-mail, telefone, nome)
das páginas usando /v1/scrape do Firecrawl.
"""
import requests
import re
import time
from rich.console import Console

from config import (
    FIRECRAWL_BASE_URL, FIRECRAWL_API_KEY,
    MAX_SCRAPE_PAGES, SCRAPE_TIMEOUT,
    EMAIL_REGEX, PHONE_REGEX, NAME_PATTERNS,
    SECTORS,
)

console = Console()


def _scrape_page(page_url: str) -> str:
    """Scrapa uma página e retorna o markdown."""
    endpoint = f"{FIRECRAWL_BASE_URL}/v1/scrape"
    payload = {
        "url": page_url,
        "formats": ["markdown"],
        "onlyMainContent": False,
    }
    headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}"}

    try:
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=SCRAPE_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", {}).get("markdown", "") or ""
    except Exception:
        return ""


def _extract_emails(text: str) -> list[str]:
    return list(set(EMAIL_REGEX.findall(text)))


def _extract_phones(text: str) -> list[str]:
    raw = PHONE_REGEX.findall(text)
    cleaned: list[str] = []
    for p in raw:
        digits = re.sub(r"\D", "", p)
        if 8 <= len(digits) <= 13:
            cleaned.append(p.strip())
    return list(set(cleaned))


def _extract_names(text: str) -> list[str]:
    names: list[str] = []
    for pattern in NAME_PATTERNS:
        matches = pattern.findall(text)
        names.extend(matches)
    return list(set(names))[:10]  # limitar a 10 nomes


def classify_sector(title: str, description: str, content: str) -> str:
    """Classifica o setor com base no conteúdo da página."""
    combined = f"{title} {description} {content}".lower()

    best_sector = "Administração Pública Geral"
    best_score = 0

    for sector, keywords in SECTORS.items():
        score = sum(1 for kw in keywords if kw.lower() in combined)
        if score > best_score:
            best_score = score
            best_sector = sector

    return best_sector


def scrape_entity_contacts(
    entity: dict,
    urls_to_scrape: list[str],
) -> dict:
    """
    Scrapa até MAX_SCRAPE_PAGES páginas de uma entidade
    e retorna contatos consolidados.
    """
    all_emails: set[str] = set()
    all_phones: set[str] = set()
    all_names: list[str] = []
    combined_content = ""

    pages_scraped = 0
    for page_url in urls_to_scrape[:MAX_SCRAPE_PAGES]:
        content = _scrape_page(page_url)
        if not content:
            continue

        combined_content += content + "\n"
        all_emails.update(_extract_emails(content))
        all_phones.update(_extract_phones(content))
        all_names.extend(_extract_names(content))
        pages_scraped += 1
        time.sleep(0.3)

    # Deduplicar nomes
    unique_names = list(dict.fromkeys(all_names))[:10]

    sector = classify_sector(
        entity.get("title", ""),
        entity.get("description", ""),
        combined_content[:3000],
    )

    return {
        "url": entity["url"],
        "title": entity.get("title", ""),
        "description": entity.get("description", ""),
        "sector": sector,
        "emails": sorted(all_emails),
        "phones": sorted(all_phones),
        "names": unique_names,
        "pages_scraped": pages_scraped,
        "query_origin": entity.get("query_origin", ""),
    }
