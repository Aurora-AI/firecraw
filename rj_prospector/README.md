# 🔍 RJ Prospector - Sistema Inteligente de Prospecção de Contatos Públicos

**RJ Prospector** é um sistema completo de 6 etapas que descobre, valida e classifica contatos (e-mails, telefones, gestores) de órgãos públicos no Rio de Janeiro usando **Firecrawl**.

## 🏗️ Arquitetura em Pipeline

```
① BÚSCA
   ↓ (40 queries PT-BR)
② MAPEAMENTO (/v1/map Firecrawl)
   ↓ (Descobre todas as URLs do site)
③ SCRAPING (/v1/scrape Firecrawl)
   ↓ (Extrai e-mails, telefones, nomes de gestores)
④ VALIDAÇÃO (3 camadas)
   ↓ (Regex → MX record → Genérico)
⑤ CLASSIFICAÇÃO
   ↓ (14 setores predefinidos)
⑥ EXPORTAÇÃO
   ↓ (JSON, Excel, CSV, HTML)
```

---

## 🚀 Quick Start

### Pré-requisitos

- **Python 3.9+**
- **Firecrawl** rodando localmente ou em nuvem
- **pip** ou **conda**

### 1. Instalar dependências

```bash
cd rj_prospector
pip install -r requirements.txt
```

### 2. Configurar Firecrawl

**Opção A: Localmente** (padrão em `config.py`)
```bash
# Terminal 1: Subir Firecrawl localmente
docker run -p 3000:3000 firecrawldev/firecrawl

# Terminal 2: Executar RJ Prospector
python main.py
```

**Opção B: Cloud**
```bash
export FIRECRAWL_API_KEY="your-api-key"
export FIRECRAWL_API_BASE="https://api.firecrawl.dev"

# Editar config.py para ajustar FIRECRAWL_API_BASE
python main.py
```

### 3. Executar o sistema

**Teste rápido (30 entidades):**
```bash
python main.py --max-entities 30
```

**Execução completa:**
```bash
python main.py
```

**Com API key customizada:**
```bash
python main.py --api-key "abc123xyz" --max-entities 100
```

---

## 📊 Saídas geradas

O sistema cria 4 arquivos na pasta `./output/`:

### 1. **final_[timestamp].json** 
Estrutura para o dashboard
```json
{
  "entities": {
    "Secretaria de Educação RJ": {
      "domain": "https://educacao.rj.gov.br",
      "sector": "Educação",
      "confidence": 0.95,
      "emails": {
        "secretario@educacao.rj.gov.br": "★ Alto",
        "contato@educacao.rj.gov.br": "◆ Médio"
      },
      "phones": ["(21) 2999-9999", "(21) 3999-9999"],
      "gestores": ["João Silva", "Maria Santos"]
    }
  }
}
```

### 2. **rj_prospector_[timestamp].xlsx**
Excel com abas por setor:
- **Resumo**: Contagem por setor
- **Educação**: Todas as entidades de educação
- **Saúde**: Todas as entidades de saúde
- ... etc

### 3. **rj_prospector_[timestamp].csv**
CSV simples (uma linha = um contato)
- Colunas: Entidade, Domínio, Setor, Tipo_Contato, Contato, Score

### 4. **report_[timestamp].html**
Relatório resumido com visualização

---

## 📋 Cobertura de Queries (40 queries PT-BR)

### 🏢 Secretarias Estaduais (10)
- Educação, Saúde, Segurança, Fazenda, Infraestrutura
- Meio Ambiente, Trabalho, Cultura, Social, Turismo

### 📍 Secretarias Municipais (10+)
- Rio de Janeiro, Niterói, Duque de Caxias, São Gonçalo
- Campos dos Goytacazes, Nova Iguaçu, Itaguaí, Macaé, Petrópolis

### ⚖️ Poder Judiciário & MP (5)
- Tribunal de Justiça, Ministério Público, Defensoria
- ALERJ, Câmaras de Vereadores

### 🏭 Estatais Federais no RJ (5)
- Petrobras, Fiocruz, Embrapa, CAPES, CNPq

### 🎓 Autarquias & Fundações (5+)
- IFRJ, UFRJ, UERJ, COPPE-UFRJ, Fundação Cesgranrio
- INMETRO, Museu Nacional, Biblioteca Nacional

---

## 🎯 Classificação em 14 Setores

| Setor | Palavras-chave |
|-------|---|
| 🎓 Educação | educação, escola, universidade, professor, ifrj, ufrj, uerj |
| 🏥 Saúde | saúde, hospital, médico, fiocruz, coordenador sanitário |
| 🚨 Segurança | segurança pública, polícia, bombeiro |
| 💰 Fazenda | fazenda, receita, fiscal, imposto, tributo |
| 🏗️ Infraestrutura | infraestrutura, obras, rodovia, via |
| 🌱 Meio Ambiente | ambiente, verde, parque, sustentabilidade |
| 💼 Trabalho | trabalho, emprego, desemprego |
| 🎨 Cultura | cultura, museu, biblioteca, artista |
| 👥 Social | social, assistência, vulnerável |
| 🏖️ Turismo | turismo, hotel, pousada |
| ⚖️ Justiça | justiça, tribunal, juiz, advogado, defensoria |
| 📋 Regulação | reguladora, agência, inmetro, aneel |
| 🔬 Pesquisa | pesquisa, ciência, cnpq, capes, laboratório |
| 🏛️ Admin | administração, prefeitura, governo, câmara |

---

## ✅ Validação em 3 Camadas

### Layer 1: Formato Regex
```
✓ email@rj.gov.br
✓ nome.sobrenome@educacao.rj.gov.br
✗ invalido@
✗ teste@@gov.br
```

### Layer 2: MX Record (DNS)
Verifica se o domínio tem registros de troca de e-mail válidos.

### Layer 3: Detecção de Genérico
```
❌ Genéricos (score -1):
  - suporte@, support@
  - contato@, contact@
  - info@, help@
  - noreply@, admin@

✅ Específicos (score +2):
  - secretario@, diretor@
  - nome.sobrenome@
```

### Scoring Final
- **★ Alto** (Score ≥7): Formato OK + MX válido + Não genérico
- **◆ Médio** (Score 4-6): Formato OK + MX válido OU Email específico
- **✗ Inválido** (Score <4): Formato inválido ou domínio sem MX

---

## 🎨 Dashboard Interativo

### Abrir o Dashboard
```bash
# Após executar main.py:
open dashboard/index.html  # macOS
xdg-open dashboard/index.html  # Linux
start dashboard/index.html  # Windows
```

### Funcionalidades
✅ Carregar arquivo `final_*.json`
✅ Filtrar por Setor
✅ Filtrar por Score de E-mail (★ Alto, ◆ Médio)
✅ Buscar por Entidade/Domínio
✅ Visualizar distribuição em gráficos
✅ Tabela interativa com dados completos
✅ Links diretos para domínios

---

## ⚙️ Customizações Rápidas

### Modificar Queries de Busca
Edite `config.py`:
```python
SEARCH_QUERIES = [
    "minha query customizada rio de janeiro",
    ...
]
```

### Adicionar Setor Customizado
```python
SECTOR_KEYWORDS = {
    "Meu Setor": ["palavra1", "palavra2", "palavra3"],
    ...
}
```

### Alterar Limite de URLs/Páginas
```python
MAX_PAGES_PER_DOMAIN = 50      # Aumentar ou diminuir
MAX_URLS_TO_SCRAPE = 20        # Mais URLs = mais tempo
```

### Ajustar E-mails Genéricos
```python
GENERIC_EMAILS = {
    "meu-email-generico@",
    ...
}
```

### Timeout e Retries
```python
TIMEOUT_SECONDS = 30   # Aumentar se conexão lenta
RETRY_ATTEMPTS = 2     # Tentar novamente em caso de erro
```

---

## 📁 Estrutura do Projeto

```
rj_prospector/
├── config.py              # Configurações centralizadas
├── searcher.py            # Módulo 1: Busca
├── mapper.py              # Módulo 2: Mapeamento
├── scraper.py             # Módulo 3: Scraping
├── validator.py           # Módulo 4: Validação
├── classifier.py          # Módulo 5: Classificação
├── exporter.py            # Módulo 6: Exportação
├── main.py                # Orquestrador principal
├── requirements.txt       # Dependências
├── README.md              # Este arquivo
├── dashboard/
│   └── index.html         # Dashboard interativo
└── output/                # Saídas (criada automaticamente)
    ├── final_[ts].json
    ├── rj_prospector_[ts].xlsx
    ├── rj_prospector_[ts].csv
    └── report_[ts].html
```

---

## 🔧 Logging e Debug

### Ver logs detalhados
Edite `config.py`:
```python
LOG_LEVEL = "DEBUG"  # Mais detalhado
LOG_LEVEL = "INFO"   # Normal
LOG_LEVEL = "WARNING" # Apenas warnings
```

---

## 🛠️ Troubleshooting

### ❌ Erro: "Connection refused" ao Firecrawl
**Solução**: Garantir que Firecrawl está rodando
```bash
docker ps | grep firecrawl
```

### ❌ Erro: "No MX record found"
**Normal**: Domínios em teste podem não ter MX. O email ainda pode ser válido.

### ❌ Timeout em sites grandes
**Solução**: Aumentar timeout em `config.py`
```python
TIMEOUT_SECONDS = 60  # De 30 para 60
```

### ❌ Muitos e-mails "genéricos"
**Solução**: Ajustar filtro em `config.py`:
```python
GENERIC_EMAILS = {
    # Remover se falso positivo
    "suporte@",  # Comentar se necessário
}
```

---

## 📈 Performance

| Operação | Tempo esperado |
|----------|---|
| Busca (40 queries) | < 1 min |
| Mapeamento (100 domínios) | 5-10 min |
| Scraping (1000 URLs) | 15-30 min |
| Validação | < 1 min |
| Classificação | < 1 min |
| Exportação | < 1 min |
| **Total (100 entidades)** | **~30 min** |

💡 **Dica**: Use `--max-entities 30` para teste rápido

---

## 🔐 Segurança & Privacidade

- ✅ DNS lookups são cacheados (sem requisições repetidas)
- ✅ E-mails genéricos são filtrados
- ✅ Nenhum dado é enviado a terceiros
- ✅ Dados locais em `./output/`

---

## 📞 Suporte

Para dúvidas ou issues:
1. Verificar logs: `LOG_LEVEL = "DEBUG"`
2. Testar com `--max-entities 5` primeiro
3. Validar `config.py`

---

## 📄 Licença

MIT License - ContaGov © 2026

---

## 🎯 Roadmap Futuro

- [ ] Integração com APIs reais de busca (Google, Bing)
- [ ] Extração de redes sociais (LinkedIn, Instagram)
- [ ] Análise de redes entre órgãos
- [ ] Alertas automáticos em atualizações
- [ ] Integração com CRM (Salesforce, HubSpot)
- [ ] OCR para documentos escaneados

---

**Desenvolvido com ❤️ para transparência pública**
