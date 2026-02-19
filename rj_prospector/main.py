"""
RJ Prospector - Main Orchestrator
6-stage pipeline: Search → Map → Scrape → Validate → Classify → Export
"""
import logging
import sys
import os
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import click

# Add current dir to path
sys.path.insert(0, str(Path(__file__).parent))

from config import (
    SEARCH_QUERIES, MAX_ENTITIES_DEFAULT, FIRECRAWL_API_KEY,
    OUTPUT_DIR, LOG_LEVEL
)
from searcher import Searcher
from mapper import Mapper
from scraper import Scraper
from validator import EmailValidator, PhoneValidator
from classifier import Classifier
from exporter import Exporter

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)

class RJProspector:
    """Orquestrador principal do pipeline."""
    
    def __init__(self, api_key: str = None, max_entities: int = None):
        self.api_key = api_key or FIRECRAWL_API_KEY
        self.max_entities = max_entities or MAX_ENTITIES_DEFAULT
        
        # Componentes do pipeline
        self.searcher = Searcher(self.api_key)
        self.mapper = Mapper(self.api_key)
        self.scraper = Scraper(self.api_key)
        self.email_validator = EmailValidator()
        self.phone_validator = PhoneValidator()
        self.classifier = Classifier()
        self.exporter = Exporter()
        
        self.results = {}
    
    def run(self) -> Dict:
        """
        Executa o pipeline completo.
        """
        try:
            logger.info("🚀 Iniciando RJ Prospector Pipeline (6 etapas)...")
            logger.info("=" * 70)
            
            # Etapa 1: Search
            logger.info("\n[1/6] 🔍 BUSCA - Procurando entidades públicas em PT-BR...")
            search_results = self._stage_search()
            all_urls = self.searcher.get_all_urls(search_results)
            logger.info(f"✓ Etapa 1 concluída: {len(all_urls)} URLs descobertas\n")
            
            # Etapa 2: Map
            logger.info("[2/6] 🗺️  MAPEAMENTO - Descobrindo páginas por domínio...")
            mapping_results = self._stage_map(list(all_urls)[:self.max_entities] if self.max_entities else list(all_urls))
            all_mapped_urls = self.mapper.get_all_urls(mapping_results)
            logger.info(f"✓ Etapa 2 concluída: {len(all_mapped_urls)} URLs mapeadas\n")
            
            # Etapa 3: Scrape
            logger.info("[3/6] 🕷️  SCRAPING - Extraindo dados com Firecrawl...")
            scraped_data = self._stage_scrape(list(all_mapped_urls))
            logger.info(f"✓ Etapa 3 concluída: {len(scraped_data)} URLs com scrape\n")
            
            # Etapa 4: Validate
            logger.info("[4/6] ✅ VALIDAÇÃO - Verificando e-mails e telefones...")
            validated_data = self._stage_validate(scraped_data)
            logger.info(f"✓ Etapa 4 concluída: e-mails e telefones validados\n")
            
            # Etapa 5: Classify
            logger.info("[5/6] 🏢 CLASSIFICAÇÃO - Categorizando em 14 setores...")
            classified_data = self._stage_classify(validated_data)
            logger.info(f"✓ Etapa 5 concluída: entidades classificadas\n")
            
            # Etapa 6: Export
            logger.info("[6/6] 📤 EXPORTAÇÃO - Salvando em 4 formatos...")
            exported_files = self._stage_export(classified_data)
            logger.info(f"✓ Etapa 6 concluída\n")
            
            logger.info("=" * 70)
            logger.info("✨ Pipeline completado com sucesso!")
            logger.info(f"\n📁 Arquivos salvos em: {Path(OUTPUT_DIR).resolve()}")
            
            return classified_data
            
        except Exception as e:
            logger.error(f"\n❌ Erro no pipeline: {e}", exc_info=True)
            raise
    
    def _stage_search(self) -> Dict:
        """Etapa 1: Busca de URLs."""
        return self.searcher.search_entities(SEARCH_QUERIES)
    
    def _stage_map(self, domain_urls: List[str]) -> Dict:
        """Etapa 2: Mapeamento de URLs por domínio."""
        return self.mapper.map_multiple_domains(domain_urls)
    
    def _stage_scrape(self, urls: List[str]) -> Dict:
        """Etapa 3: Scraping de conteúdo."""
        scrape_results = self.scraper.scrape_multiple_urls(urls)
        
        # Organiza por domínio para agregação
        results_by_domain = {}
        
        for result in scrape_results:
            if result["success"]:
                domain = result["url"].split("/")[2]  # extrai domain
                
                if domain not in results_by_domain:
                    results_by_domain[domain] = {
                        "urls": [],
                        "emails": set(),
                        "phones": set(),
                        "gestores": set(),
                        "combined_text": "",
                    }
                
                results_by_domain[domain]["urls"].append(result["url"])
                results_by_domain[domain]["emails"].update(result["emails"])
                results_by_domain[domain]["phones"].update(result["phones"])
                results_by_domain[domain]["gestores"].update(result["gestores"])
                results_by_domain[domain]["combined_text"] += f"\n{result['text']}"
        
        return results_by_domain
    
    def _stage_validate(self, scraped_data: Dict) -> Dict:
        """Etapa 4: Validação de contatos."""
        validated_data = {}
        
        for domain, data in scraped_data.items():
            validated_data[domain] = {
                **data,
                "emails": self.email_validator.validate_emails(data["emails"]),
                "phones": data["phones"],  # Phones já validados no extraction
            }
        
        return validated_data
    
    def _stage_classify(self, validated_data: Dict) -> Dict:
        """Etapa 5: Classificação em setores."""
        # Prepara de dados para classificação
        entities = {}
        for domain, data in validated_data.items():
            entities[domain] = data["combined_text"]
        
        classification_results = self.classifier.classify_multiple(entities)
        
        # Monta estrutura final
        final_data = {
            "entities": {}
        }
        
        for domain, (sector, confidence) in classification_results.items():
            if domain in validated_data:
                final_data["entities"][domain] = {
                    "domain": domain,
                    "sector": sector,
                    "confidence": confidence,
                    "emails": validated_data[domain]["emails"],
                    "phones": validated_data[domain]["phones"],
                    "gestores": validated_data[domain]["gestores"],
                }
        
        return final_data
    
    def _stage_export(self, classified_data: Dict) -> Dict:
        """Etapa 6: Exportação em múltiplos formatos."""
        return self.exporter.export_all(classified_data)


@click.command()
@click.option(
    "--max-entities",
    type=int,
    default=None,
    help="Limitar execução a N entidades (padrão: todas)"
)
@click.option(
    "--api-key",
    type=str,
    default=None,
    envvar="FIRECRAWL_API_KEY",
    help="Chave de API do Firecrawl (ou usar env var FIRECRAWL_API_KEY)"
)
def main(max_entities: int, api_key: str):
    """
    RJ Prospector - Pipeline de prospecção de contatos públicos no RJ
    
    Uso:
        python main.py                    # Execução completa
        python main.py --max-entities 30  # Teste rápido com 30 entidades
        python main.py --api-key abc123   # Com API key específica
    """
    try:
        prospector = RJProspector(api_key=api_key, max_entities=max_entities)
        prospector.run()
        
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Pipeline interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
