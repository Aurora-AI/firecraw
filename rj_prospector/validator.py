"""
Módulo 4: Validator - Valida e-mails em 3 camadas
1. Regex format
2. MX record (DNS)
3. Detecção de genéricos
"""
import logging
import re
import dns.resolver
import dns.exception
from typing import Set, Dict, Tuple
from config import EMAIL_REGEX, GENERIC_EMAILS

logger = logging.getLogger(__name__)

class EmailValidator:
    def __init__(self):
        self.dns_cache = {}  # Cache de MX lookups
    
    def validate_emails(self, emails: Set[str]) -> Dict[str, str]:
        """
        Valida conjunto de e-mails.
        
        Returns:
            {
                "email": "★ Alto" | "◆ Médio" | "✗ Inválido"
            }
        """
        results = {}
        
        for email in emails:
            score = self._validate_email_3layers(email)
            results[email] = score
        
        return results
    
    def _validate_email_3layers(self, email: str) -> str:
        """
        Valida em 3 camadas:
        
        Layer 1: Formato regex
        Layer 2: MX record
        Layer 3: Detecção genérico
        
        Retorna: "★ Alto" (Score ≥7) | "◆ Médio" (Score 4-6) | "✗ Inválido" (Score <4)
        """
        score = 0
        
        # Layer 1: Validação de formato
        if re.match(EMAIL_REGEX, email):
            score += 3
        else:
            return "✗ Inválido"  # Fail rápido
        
        # Layer 2: Validação de MX record
        domain = email.split("@")[-1].lower()
        if self._has_valid_mx(domain):
            score += 3
        else:
            logger.debug(f"⚠️  Nenhum MX record para {domain}")
        
        # Layer 3: Detecção de genérico
        if not self._is_generic(email):
            score += 2  # +2 para não-genérico (nome específico)
        else:
            score -= 1  # -1 para genérico
            logger.debug(f"⚠️  E-mail genérico: {email}")
        
        # Retorna rótulo baseado em score
        if score >= 7:
            return "★ Alto"
        elif score >= 4:
            return "◆ Médio"
        else:
            return "✗ Inválido"
    
    def _has_valid_mx(self, domain: str) -> bool:
        """
        Verifica se domínio tem MX record válido.
        Usa cache para evitar lookups repetidos.
        """
        if domain in self.dns_cache:
            return self.dns_cache[domain]
        
        try:
            mx_records = dns.resolver.resolve(domain, "MX")
            has_mx = len(mx_records) > 0
            self.dns_cache[domain] = has_mx
            return has_mx
        except (dns.exception.DNSException, Exception) as e:
            logger.debug(f"  MX lookup falhou para {domain}: {e}")
            self.dns_cache[domain] = False
            return False
    
    def _is_generic(self, email: str) -> bool:
        """
        Detecta e-mails genéricos (contato@, suporte@, etc)
        """
        email_lower = email.lower()
        
        for generic in GENERIC_EMAILS:
            if email_lower.startswith(generic):
                return True
        
        return False
    
    def get_score_summary(self, validation_results: Dict[str, str]) -> Dict[str, int]:
        """
        Retorna resumo de scores.
        """
        summary = {
            "★ Alto": 0,
            "◆ Médio": 0,
            "✗ Inválido": 0,
        }
        
        for score in validation_results.values():
            if score in summary:
                summary[score] += 1
        
        return summary


class PhoneValidator:
    """Valida telefones brasileiros."""
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Valida telefone brasileiro.
        Formatos aceitos: (11) 99999-9999, 11 99999-9999, 11999999999
        """
        # Remove caracteres não-digit
        digits = re.sub(r"\D", "", phone)
        
        # Deve ter 10 dígitos (fixo) ou 11+ (celular com DDD)
        # Padrão BR: (XX) XXXX-XXXX ou (XX) XXXXX-XXXX
        return len(digits) >= 10 and len(digits) <= 12


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Teste
    test_emails = {
        "secretario@rj.gov.br",
        "contato@rj.gov.br",
        "joão.silva@educacao.rj.gov.br",
        "invalido@",
        "support@example.com",
    }
    
    validator = EmailValidator()
    results = validator.validate_emails(test_emails)
    
    print("\n📧 Validação de E-mails:")
    for email, score in sorted(results.items()):
        print(f"  {email:<40} → {score}")
    
    summary = validator.get_score_summary(results)
    print(f"\n📊 Resumo:")
    for score, count in summary.items():
        print(f"  {score}: {count}")
