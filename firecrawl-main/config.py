"""
Configuração central do RJ Prospector
"""

# ── Firecrawl ──────────────────────────────────────────────────────────────────
FIRECRAWL_BASE_URL = "http://localhost:3002"
FIRECRAWL_API_KEY  = "self-hosted"        # não obrigatório em self-hosted

# ── Limites ────────────────────────────────────────────────────────────────────
MAX_SEARCH_RESULTS  = 10   # resultados por query de busca
MAX_MAP_URLS        = 50   # URLs mapeadas por domínio
MAX_SCRAPE_PAGES    = 5    # páginas de contato por site
SEARCH_TIMEOUT      = 30   # segundos
SCRAPE_TIMEOUT      = 30

# ── E-mails genéricos a ignorar ────────────────────────────────────────────────
GENERIC_EMAIL_PREFIXES = {
    "contato", "contact", "info", "informacao", "informacoes",
    "atendimento", "sac", "suporte", "support", "noreply",
    "no-reply", "donotreply", "newsletter", "news", "admin",
    "webmaster", "postmaster", "abuse", "spam", "mail",
    "ouvidoria_geral", "faleconosco_geral", "imprensa_geral",
}

# ── Domínios de e-mail públicos a ignorar ─────────────────────────────────────
GENERIC_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "bol.com.br", "uol.com.br", "terra.com.br",
}

# ── Setores & palavras-chave de classificação ──────────────────────────────────
SECTORS = {
    "Saúde": [
        "saúde", "hospital", "upa", "sus", "secretaria de saude",
        "vigilância sanitária", "hemocentro", "oncologia", "clínica",
        "unidade de saúde", "aps", "atenção primária",
    ],
    "Educação": [
        "educação", "escola", "colégio", "universidade", "instituto federal",
        "faculdade", "secretaria de educação", "ciência e tecnologia",
        "ensino", "pedagogia", "cefet",
    ],
    "Segurança Pública": [
        "segurança pública", "polícia", "bombeiro", "defesa civil",
        "sesp", "secretaria de segurança", "guarda municipal",
        "presídio", "penitenciária", "degase",
    ],
    "Infraestrutura & Obras": [
        "infraestrutura", "obras", "saneamento", "cedae", "light",
        "metrô", "supervia", "rodovias", "engenharia",
        "habitação", "urbanismo", "arquitetura", "ports",
    ],
    "Assistência Social": [
        "assistência social", "cras", "creas", "família",
        "criança e adolescente", "idoso", "inclusão",
        "vulnerabilidade", "benefício", "trabalho e renda",
    ],
    "Meio Ambiente": [
        "meio ambiente", "inea", "ambiental", "ecologia",
        "floresta", "água", "resíduos", "reciclagem",
        "parque", "reserva", "fauna", "flora",
    ],
    "Finanças & Economia": [
        "fazenda", "finanças", "economia", "tributação",
        "receita", "erário", "fiscal", "orçamento",
        "controladoria", "tcerj", "tribunal de contas",
    ],
    "Cultura & Turismo": [
        "cultura", "turismo", "patrimônio", "museu",
        "biblioteca", "teatro", "arte", "festival",
        "carnaval", "entretenimento",
    ],
    "Transporte": [
        "transporte", "detran", "trânsito", "mobilidade",
        "ônibus", "barca", "aeroporto", "porto",
        "logística", "trem", "metrô",
    ],
    "Tecnologia & Inovação": [
        "tecnologia", "inovação", "digital", "ti", "software",
        "dados", "conectividade", "startups", "ciência",
    ],
    "Jurídico & Legislativo": [
        "tribunal", "judiciário", "legislativo", "assembleia",
        "câmara", "promotoria", "defensoria", "procuradoria",
        "advocacia", "trt", "tst", "stj",
    ],
    "Administração Pública Geral": [
        "governo", "prefeitura", "município", "estado",
        "secretaria", "autarquia", "fundação", "instituto",
    ],
    "Energia & Mineração": [
        "energia", "petróleo", "petrobras", "eletrobras",
        "mineral", "gás", "combustível", "renováveis",
    ],
    "Agropecuária": [
        "agricultura", "pecuária", "emater", "seapec",
        "rural", "agro", "pesca", "aquicultura",
    ],
}

# ── Queries de busca (PT-BR) ───────────────────────────────────────────────────
SEARCH_QUERIES = [
    # Governo Estadual RJ
    "secretarias estado Rio de Janeiro governo estadual site oficial",
    "autarquias fundações governo estado Rio de Janeiro",
    "empresas estatais Rio de Janeiro site",
    "CEDAE INEA FAPERJ DETRAN-RJ site oficial",
    "UERJ FAETEC CEFET-RJ site",
    "RIOTUR INVESTE RIO CODIN site",
    "Tribunal de Justiça Rio de Janeiro TJ-RJ",
    "Assembleia Legislativa Rio de Janeiro ALERJ",
    "Ministério Público Rio de Janeiro MPRJ",
    "Defensoria Pública Rio de Janeiro DPGE",
    "TCE-RJ Tribunal Contas Estado Rio de Janeiro",
    # Governo Federal RJ
    "órgãos federais Rio de Janeiro escritórios regionais site",
    "superintendências federais Rio de Janeiro",
    "autarquias federais sediadas Rio de Janeiro",
    "Receita Federal Rio de Janeiro",
    "IBGE Rio de Janeiro",
    "ANVISA Rio de Janeiro",
    "ANATEL Rio de Janeiro",
    "Polícia Federal Rio de Janeiro",
    "Marinha Exército Aeronáutica Rio de Janeiro site",
    # Municípios RJ
    "prefeituras municípios Rio de Janeiro site oficial",
    "prefeitura capital Rio de Janeiro contato",
    "prefeitura Niterói site oficial",
    "prefeitura Duque de Caxias site",
    "prefeitura Nova Iguaçu site",
    "prefeitura São Gonçalo site",
    "prefeitura Belford Roxo site",
    "prefeitura Campos dos Goytacazes site",
    "prefeitura Petrópolis site",
    "prefeitura Volta Redonda site",
    "prefeitura Macaé site",
    "câmaras municipais Rio de Janeiro site",
    # Hospitais & Saúde
    "hospitais públicos estaduais Rio de Janeiro site",
    "UPA Rio de Janeiro unidades",
    "secretaria municipal saúde Rio de Janeiro",
    # Educação
    "universidades federais Rio de Janeiro UFRJ UFRRJ UFF",
    "institutos federais Rio de Janeiro IFF IFRJ CEFET",
    # Empresas Estatais Federais RJ
    "Petrobras Eletrobras Furnas sede Rio de Janeiro",
    "Porto do Rio de Janeiro Infraero Rio",
    "Embrapa Fiocruz site",
]

# ── Padrões para páginas de contato ───────────────────────────────────────────
CONTACT_PAGE_PATTERNS = [
    "contato", "contact", "fale-conosco", "faleconosco",
    "equipe", "team", "sobre", "about", "quem-somos",
    "institucional", "diretoria", "assessoria", "secretaria",
    "imprensa", "ouvidoria", "atendimento",
]

# ── Regex de extração ──────────────────────────────────────────────────────────
import re

EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

PHONE_REGEX = re.compile(
    r"(?:\+55\s?)?(?:\(?\d{2}\)?\s?)?(?:9\s?)?\d{4}[\s\-]?\d{4}"
)

NAME_PATTERNS = [
    re.compile(r"(?:Dr\.?|Dra\.?|Prof\.?|Profa\.?|Eng\.?|Adv\.?)\s+([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
    re.compile(r"Secretário[a]?\s+([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
    re.compile(r"Diretor[a]?\s+(?:Geral\s+)?([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
    re.compile(r"Presidente\s+([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
    re.compile(r"Prefeito[a]?\s+([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
    re.compile(r"Governador[a]?\s+([A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÀÂÊÔÃÕÇ][a-záéíóúàâêôãõç]+){1,3})"),
]
