# RJ Prospector - Configuração Centralizada

# ===== LOAD ENVIRONMENT VARIABLES =====
import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar .env do diretório do script
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# ===== QUERIES DE BUSCA =====
# 40 queries em PT-BR cobrindo Estado, Municipios, Autarquias, Estatais

SEARCH_QUERIES = [
    # ===== SECRETARIAS ESTADUAIS (RJ) =====
    "secretaria de educação rio de janeiro rj site",
    "secretaria de saúde rio de janeiro rj site",
    "secretaria de segurança pública rio de janeiro site",
    "secretaria de fazenda rio de janeiro site",
    "secretaria de infraestrutura rio de janeiro site",
    "secretaria de meio ambiente rio de janeiro site",
    "secretaria de trabalho rio de janeiro site",
    "secretaria de cultura rio de janeiro site",
    "secretaria de desenvolvimento social rio de janeiro site",
    "secretaria de turismo rio de janeiro site",
    
    # ===== SECRETARIAS MUNICIPAIS (amostra 10 maiores cidades RJ) =====
    "prefeitura rio de janeiro secretaria educação site",
    "prefeitura rio de janeiro secretaria saúde site",
    "prefeitura niterói rio de janeiro site",
    "prefeitura duque de caxias rio de janeiro site",
    "prefeitura são gonçalo rio de janeiro site",
    "prefeitura campos dos goytacazes rio de janeiro site",
    "prefeitura nova iguaçu rio de janeiro site",
    "prefeitura itaguaí rio de paulo site",
    "prefeitura macaé rio de janeiro site",
    "prefeitura petrópolis rio de janeiro site",
    
    # ===== TRIBUTOS, DEFENSORIA, MP =====
    "tribunal de justiça rio de janeiro site",
    "ministério público rio de janeiro contato site",
    "defensoria pública rio de janeiro site",
    "assembleia legislativa rio de janeiro site",
    "câmara de vereadores rio de janeiro site",
    
    # ===== ESTATAIS FEDERAIS COM SEDE NO RJ =====
    "petrobras rio de janeiro contato site",
    "fiocruz rio de janeiro contato site",
    "embrapa rio de janeiro site",
    "capes rio de janeiro site",
    "cnpq rio de janeiro site",
    
    # ===== AUTARQUIAS, FUNDAÇÕES =====
    "fundação cesgranrio rio de janeiro site",
    "inmetro rio de janeiro contato site",
    "ifrj instituto federal rio de janeiro site",
    "ufrj universidade federal rio de janeiro site",
    "uerj universidade estado rio de janeiro site",
    "coppe ufrj rio de janeiro site",
    "museu nacional rio de janeiro site",
    "biblioteca nacional brasil rio de janeiro site",
]

# ===== CLASSIFICAÇÃO DE SETORES =====
SECTOR_KEYWORDS = {
    "Educação": ["educação", "escola", "universidade", "professor", "ifrj", "ufrj", "uerj", "seeduc"],
    "Saúde": ["saúde", "secretaria saúde", "hospital", "médico", "fiocruz", "coordenador sanitário"],
    "Segurança": ["segurança pública", "polícia", "bombeiro", "secretário segurança"],
    "Fazenda": ["fazenda", "receita", "fiscal", "imposto", "tributo", "secretário fazenda"],
    "Infraestrutura": ["infraestrutura", "obras", "rodovia", "via", "secretário infraestrutura"],
    "Meio Ambiente": ["ambiente", "ambiental", "verde", "parque", "secretário ambiente"],
    "Trabalho": ["trabalho", "emprego", "desemprego", "secretário trabalho"],
    "Cultura": ["cultura", "museu", "biblioteca", "artista", "secretário cultura"],
    "Social": ["social", "assistência", "pobreza", "vulnerável", "secretário social"],
    "Turismo": ["turismo", "turist", "hotel", "pousada", "secretário turismo"],
    "Justiça": ["justiça", "tribunal", "juiz", "advogado", "defensoria", "ministério público"],
    "Regulação": ["reguladora", "inmetro", "aneel", "anvisa", "agência", "regulação"],
    "Pesquisa": ["pesquisa", "ciência", "cnpq", "capes", "laboratório", "pesquisador"],
    "Órgão Administrativo": ["administração", "prefeitura", "governo", "câmara", "assembleia"],
}

# ===== E-MAILS GENÉRICOS (filtro) =====
GENERIC_EMAILS = {
    "suporte@", "support@", "info@", "contact@", "contato@",
    "webmaster@", "noreply@", "no-reply@", "help@", "ajuda@",
    "atendimento@", "vendas@", "comercial@", "operacional@",
    "administrativo@", "rh@", "resources@", "recursos@",
    "marketing@", "prensa@", "imprensa@", "comunicação@",
    "exemplo@", "test@", "teste@", "admin@", "root@",
}

# ===== VALIDAÇÃO DE E-MAIL =====
EMAIL_REGEX = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

# ===== VALIDAÇÃO TELEFONE (padrão Brasil) =====
PHONE_REGEX = r"(?:\+55|55|\+5)?\s*\(?(\d{2})\)?\s*\d{4,5}[-.\s]?\d{4,5}"
PHONE_REGEX_SIMPLE = r"\d{2}\s*\d{4,5}[-.\s]?\d{4,5}"

# ===== NOMES DE GESTORES =====
GESTORES_PATTERNS = [
    "secretário", "secretária", "secretário-chefe",
    "diretor", "diretora", "diretor-geral",
    "prefeito", "prefeita", "vice-prefeito",
    "assessor", "assessora", "chefe de gabinete",
    "coordenador", "coordenadora", "superintendente",
    "delegado", "delegada", "juiz", "juíza",
    "procurador", "procuradora", "defensor", "defensora",
    "presidente", "vice-presidente", "reitor", "reitora",
]

# ===== CONFIGURAÇÕES DE SCRAPING =====
# Usar Firecrawl Cloud API por padrão
# Para usar localhost: FIRECRAWL_API_BASE=http://localhost:3000 no .env
FIRECRAWL_API_BASE = os.getenv("FIRECRAWL_API_BASE", "https://api.firecrawl.dev")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")  # Definido via .env ou env var

MAX_PAGES_PER_DOMAIN = int(os.getenv("MAX_PAGES_PER_DOMAIN", "50"))
MAX_URLS_TO_SCRAPE = int(os.getenv("MAX_URLS_TO_SCRAPE", "20"))
TIMEOUT_SECONDS = int(os.getenv("TIMEOUT_SECONDS", "30"))
RETRY_ATTEMPTS = 2          # Tentativas de retry

# ===== LIMITES DE EXECUÇÃO =====
_max_entities_env = os.getenv("MAX_ENTITIES", "").strip()
MAX_ENTITIES_DEFAULT = int(_max_entities_env) if _max_entities_env else None
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5"))

# ===== PATHS DE SAÍDA =====
OUTPUT_DIR = "output"
DASHBOARD_PATH = "dashboard/index.html"

# ===== LOGGING =====
LOG_LEVEL = "INFO"
