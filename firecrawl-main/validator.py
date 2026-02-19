"""
Módulo de validação de e-mails
- Formato válido
- Domínio com MX record (DNS)
- Filtro de e-mails genéricos
- Score de qualidade
"""
import re
import dns.resolver
from functools import lru_cache
from rich.console import Console

from config import GENERIC_EMAIL_PREFIXES, GENERIC_DOMAINS, EMAIL_REGEX

console = Console()

# Domínios com MX já verificados (cache em memória)
_mx_cache: dict[str, bool] = {}


def is_valid_format(email: str) -> bool:
    """Verifica se o formato do e-mail é válido."""
    return bool(EMAIL_REGEX.fullmatch(email.strip()))


def has_mx_record(domain: str) -> bool:
    """Verifica se o domínio tem registro MX no DNS."""
    if domain in _mx_cache:
        return _mx_cache[domain]

    try:
        answers = dns.resolver.resolve(domain, "MX", lifetime=5)
        result = len(answers) > 0
    except Exception:
        result = False

    _mx_cache[domain] = result
    return result


def is_generic(email: str) -> bool:
    """
    Retorna True se o e-mail for genérico demais
    (ex: contato@empresa.gov.br, info@org.br).
    """
    prefix = email.split("@")[0].lower()
    prefix_clean = re.sub(r"[^a-z]", "", prefix)
    return prefix_clean in GENERIC_EMAIL_PREFIXES


def is_public_mailbox(email: str) -> bool:
    """Retorna True se for caixa de e-mail pública (gmail, hotmail...)."""
    domain = email.split("@")[-1].lower()
    return domain in GENERIC_DOMAINS


def score_email(email: str) -> dict:
    """
    Retorna dict com:
    - valid: bool
    - generic: bool
    - has_mx: bool
    - public_mailbox: bool
    - quality: 'alto' | 'médio' | 'baixo' | 'inválido'
    """
    if not is_valid_format(email):
        return {
            "email": email,
            "valid": False,
            "generic": False,
            "has_mx": False,
            "public_mailbox": False,
            "quality": "inválido",
        }

    domain = email.split("@")[-1].lower()
    generic = is_generic(email)
    public = is_public_mailbox(email)
    mx = has_mx_record(domain)

    if not mx:
        quality = "inválido"
    elif public:
        quality = "baixo"
    elif generic:
        quality = "médio"
    else:
        quality = "alto"

    return {
        "email": email,
        "valid": mx,
        "generic": generic,
        "has_mx": mx,
        "public_mailbox": public,
        "quality": quality,
    }


def validate_emails(emails: list[str]) -> list[dict]:
    """
    Valida uma lista de e-mails e retorna apenas os válidos,
    ordenados por qualidade (alto > médio > baixo).
    """
    scored: list[dict] = []
    for email in emails:
        result = score_email(email.strip().lower())
        if result["valid"]:
            scored.append(result)

    order = {"alto": 0, "médio": 1, "baixo": 2, "inválido": 3}
    scored.sort(key=lambda x: order.get(x["quality"], 9))
    return scored


def filter_high_quality(validated: list[dict]) -> list[dict]:
    """Retorna apenas e-mails de qualidade alta e média."""
    return [e for e in validated if e["quality"] in ("alto", "médio")]
