"""
Módulo 2: Mapper - Mapeia todas URLs do site usando /v1/map do Firecrawl
Descobre páginas de contato, institucional, ouvidoria, etc
"""
import logging
import requests
from typing import List, Dict, Set
from urllib.parse import urljoin, urlparse
from config import FIRECRAWL_API_BASE, FIRECRAWL_API_KEY, MAX_PAGES_PER_DOMAIN, TIMEOUT_SECONDS

logger = logging.getLogger(__name__)

class Mapper:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or FIRECRAWL_API_KEY
        self.api_base = FIRECRAWL_API_BASE
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})
    
    def map_domain(self, domain_url: str) -> List[str]:
        """
        Mapeia todas as URLs de um domínio usando /v1/map
        
        Args:
            domain_url: URL base como "https://rj.gov.br"
        
        Returns:
            Lista de URLs descobertas (até MAX_PAGES_PER_DOMAIN)
        """
        logger.info(f"🗺️  Mapeando {domain_url}...")
        
        payload = {
            "url": domain_url,
            "limit": MAX_PAGES_PER_DOMAIN,
            "includeSubdomains": False,
        }
        
        try:
            endpoint = f"{self.api_base}/v1/map"
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            
            data = response.json()
            urls = data.get("links", [])
            
            # Prioriza URLs de interesse
            urls = self._prioritize_urls(urls)
            
            logger.info(f"  ✓ Encontradas {len(urls)} URLs (top {MAX_PAGES_PER_DOMAIN})")
            return urls[:MAX_PAGES_PER_DOMAIN]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"  ✗ Erro ao mapear {domain_url}: {e}")
            return []
    
    def _prioritize_urls(self, urls: List[str]) -> List[str]:
        """
        Prioriza URLs mais relevantes:
        - contato, contact
        - institucional, quem-somos, sobre
        - ouvidoria, fale-conosco
        - endereço, sede
        """
        priority_keywords = [
            "contato", "contact",
            "institucional", "quem-somos", "sobre",
            "ouvidoria", "fale-conosco", "fale-com-a-gente",
            "endereço", "sede", "locais",
            "telefone", "email",
            "secretária", "secretário", "diretor",
        ]
        
        def priority_score(url: str) -> int:
            url_lower = url.lower()
            score = 0
            for keyword in priority_keywords:
                if keyword in url_lower:
                    score += 10
            # URLs mais curtas tendem a ser mais importantes
            score += max(0, 100 - len(url))
            return score
        
        return sorted(urls, key=priority_score, reverse=True)
    
    def map_multiple_domains(self, domain_urls: List[str]) -> Dict[str, List[str]]:
        """
        Mapeia múltiplos domínios.
        
        Returns:
            Dict com {url_dominio: [urls_mapped]}
        """
        results = {}
        
        logger.info(f"🗺️  Mapeando {len(domain_urls)} domínios...")
        
        for domain_url in domain_urls:
            urls = self.map_domain(domain_url)
            results[domain_url] = urls
        
        return results
    
    def get_all_urls(self, mapping_results: Dict[str, List[str]]) -> Set[str]:
        """Retorna todas as URLs únicas do mapeamento."""
        all_urls = set()
        for url_list in mapping_results.values():
            all_urls.update(url_list)
        return all_urls


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    mapper = Mapper()
    
    # Teste com domínio exemplo
    test_urls = [
        "https://rj.gov.br",
        "https://niteroi.rj.gov.br",
    ]
    
    results = mapper.map_multiple_domains(test_urls)
    
    for domain, urls in results.items():
        print(f"\n{domain}:")
        for url in urls[:5]:
            print(f"  - {url}")
