"""
Módulo 5: Classifier - Classifica entidades em 14 setores por palavras-chave
"""
import logging
from typing import Set, Dict, Tuple
from config import SECTOR_KEYWORDS

logger = logging.getLogger(__name__)

class Classifier:
    def __init__(self, keywords: Dict[str, Set[str]] = None):
        """Initialize com dicionário de setores e palavras-chave."""
        self.keywords = keywords or SECTOR_KEYWORDS
    
    def classify_entity(self, text: str, entity_name: str = "") -> Tuple[str, float]:
        """
        Classifica uma entidade em um setor.
        
        Combina:
        - Nome da entidade (e.g., "Secretaria de Educação")
        - Texto do conteúdo scrapeado
        
        Returns:
            (setor, confidence_score)
        """
        full_text = f"{entity_name} {text}".lower()
        
        sector_scores = {}
        
        for sector, keywords in self.keywords.items():
            score = 0
            
            for keyword in keywords:
                keyword_lower = keyword.lower()
                # Conta ocorrências
                count = full_text.count(keyword_lower)
                score += count
            
            if score > 0:
                sector_scores[sector] = score
        
        if not sector_scores:
            return "Órgão Administrativo", 0.0  # Default
        
        # Setor com maior score
        best_sector = max(sector_scores.items(), key=lambda x: x[1])
        sector_name = best_sector[0]
        
        # Confidence é normalizada (0 a 1)
        total_keywords = sum(len(kw) for kw in self.keywords.values())
        confidence = min(1.0, best_sector[1] / (total_keywords * 0.5))
        
        return sector_name, confidence
    
    def classify_multiple(self, entities: Dict[str, str]) -> Dict[str, Tuple[str, float]]:
        """
        Classifica múltiplas entidades.
        
        Args:
            entities: {entity_name: content_text}
        
        Returns:
            {entity_name: (sector, confidence)}
        """
        results = {}
        
        logger.info(f"🏢 Classificando {len(entities)} entidades em 14 setores...")
        
        for entity_name, content in entities.items():
            sector, confidence = self.classify_entity(content, entity_name)
            results[entity_name] = (sector, confidence)
            
            conf_bar = "█" * int(confidence * 10) + "░" * (10 - int(confidence * 10))
            logger.debug(f"  {entity_name[:40]:<40} → {sector:<25} [{conf_bar}] {confidence:.2%}")
        
        return results
    
    def get_sector_distribution(self, classification_results: Dict[str, Tuple[str, float]]) -> Dict[str, int]:
        """
        Retorna distribuição de entidades por setor.
        """
        distribution = {}
        
        for entity, (sector, confidence) in classification_results.items():
            if sector not in distribution:
                distribution[sector] = 0
            distribution[sector] += 1
        
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    classifier = Classifier()
    
    # Teste
    test_entities = {
        "Secretaria de Educação RJ": "Secretaria responsável por educação. Prof, escola, universidade.",
        "Secretaria de Saúde RJ": "Órgão de saúde pública. Hospital, médico, fiocruz.",
        "Tribunal de Justiça RJ": "Tribunal superior. Juiz, advogado, processo.",
        "UFRJ": "Universidade federal. Pesquisa, laboratório, professor.",
    }
    
    results = classifier.classify_multiple(test_entities)
    
    print("\n🏢 Classificação:")
    for entity, (sector, conf) in results.items():
        print(f"  {entity:<40} → {sector:<25} ({conf:.0%})")
    
    distribution = classifier.get_sector_distribution(results)
    print(f"\n📊 Distribuição por setor:")
    for sector, count in distribution.items():
        print(f"  {sector:<25} {count}")
