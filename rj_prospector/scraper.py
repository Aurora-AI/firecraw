"""
Módulo 3: Scraper - Scraping com /v1/scrape do Firecrawl
Extrai e-mails, telefones, nomes de gestores
"""
import logging
import requests
import re
from typing import List, Dict, Set, Tuple
from config import (
    FIRECRAWL_API_BASE, FIRECRAWL_API_KEY, 
    EMAIL_REGEX, PHONE_REGEX, GESTORES_PATTERNS,
    MAX_URLS_TO_SCRAPE, TIMEOUT_SECONDS, RETRY_ATTEMPTS
)

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or FIRECRAWL_API_KEY
        self.api_base = FIRECRAWL_API_BASE
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})
    
    def scrape_url(self, url: str, retry: int = 0) -> Dict:
        """
        Faz scrape de uma URL específica
        
        Returns:
            {
                "url": url,
                "emails": set(),
                "phones": set(),
                "gestores": set(),
                "text": "conteúdo extraído",
                "success": bool,
            }
        """
        logger.debug(f"  🕷️  Scrapeando {url}...")
        
        result = {
            "url": url,
            "emails": set(),
            "phones": set(),
            "gestores": set(),
            "text": "",
            "success": False,
        }
        
        payload = {
            "url": url,
        }
        
        try:
            endpoint = f"{self.api_base}/v1/scrape"
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            
            data = response.json()
            # Firecrawl pode retornar: data.data.markdown ou data.markdown
            markdown = data.get("data", {}).get("markdown", "") or data.get("markdown", "") or ""
            
            # Se não houver markdown, tenta HTML
            if not markdown:
                markdown = data.get("data", {}).get("html", "") or data.get("html", "") or ""
            
            # Extrai dados
            result["text"] = markdown
            result["emails"] = self._extract_emails(markdown)
            result["phones"] = self._extract_phones(markdown)
            result["gestores"] = self._extract_gestores(markdown)
            result["success"] = True
            
            logger.debug(f"    ✓ {len(result['emails'])} emails, {len(result['phones'])} phones")
            
        except requests.exceptions.RequestException as e:
            if retry < RETRY_ATTEMPTS:
                logger.warning(f"    ⚠️  Retry {retry+1}/{RETRY_ATTEMPTS} para {url}: {e}")
                return self.scrape_url(url, retry=retry+1)
            else:
                logger.error(f"    ✗ Erro ao scrape {url}: {e}")
        
        return result
    
    def scrape_multiple_urls(self, urls: List[str]) -> List[Dict]:
        """Scrape múltiplas URLs."""
        results = []
        
        logger.info(f"🕷️  Scrapeando {len(urls)} URLs...")
        
        for i, url in enumerate(urls[:MAX_URLS_TO_SCRAPE], 1):
            result = self.scrape_url(url)
            results.append(result)
            
            if result["success"]:
                logger.info(f"  [{i}/{min(len(urls), MAX_URLS_TO_SCRAPE)}] ✓ {url[:60]}")
            else:
                logger.info(f"  [{i}/{min(len(urls), MAX_URLS_TO_SCRAPE)}] ✗ {url[:60]}")
        
        return results
    
    def _extract_emails(self, text: str) -> Set[str]:
        """Extrai e-mails usando regex."""
        matches = re.findall(EMAIL_REGEX, text, re.IGNORECASE)
        return set(m.lower() for m in matches)
    
    def _extract_phones(self, text: str) -> Set[str]:
        """Extrai telefones (formato brasileiro)."""
        # Formato: (XX) XXXX-XXXX ou similar
        matches = re.findall(PHONE_REGEX, text)
        phones = set()
        
        for match in matches:
            # Limpa e normaliza
            phone = re.sub(r"[^\d\-()]", "", str(match))
            if len(phone.replace("(", "").replace(")", "").replace("-", "")) >= 10:
                phones.add(phone)
        
        return phones
    
    def _extract_gestores(self, text: str) -> Set[str]:
        """
        Extrai nomes de gestores.
        Procura por padrões como "Secretário João Silva" ou "Diretor Maria Santos"
        """
        gestores = set()
        text_lower = text.lower()
        
        # Procura padrões: "Cargo Nome Sobrenome"
        for pattern in GESTORES_PATTERNS:
            # Procura o padrão seguido por um nome (2+ palavras capitalizadas)
            regex = rf"{pattern}\s+([A-Za-z\s]+(?:\s+[A-Za-z]+)*)"
            matches = re.finditer(regex, text, re.IGNORECASE)
            
            for match in matches:
                nome = match.group(1).strip()
                # Filtra nomes muito curtos ou muito longos
                if 3 < len(nome) < 100 and nome.count(" ") <= 4:
                    gestores.add(nome)
        
        return gestores


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = Scraper()
    
    # Teste
    test_urls = [
        "https://rj.gov.br",
    ]
    
    results = scraper.scrape_multiple_urls(test_urls)
    
    for result in results:
        print(f"\n{result['url']}:")
        print(f"  Emails: {result['emails']}")
        print(f"  Phones: {result['phones']}")
        print(f"  Gestores: {result['gestores']}")
