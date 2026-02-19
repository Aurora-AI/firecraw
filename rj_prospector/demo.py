#!/usr/bin/env python3
"""
demo_rj_prospector.py - Demonstração com dados mockados
Gera output de exemplo sem precisar chamar Firecrawl
"""
import json
import sys
from pathlib import Path
from datetime import datetime
from exporter import Exporter

def generate_demo_data():
    """Gera dados de demonstração realistas."""
    
    demo_data = {
        "entities": {
            "Secretaria de Educação RJ": {
                "domain": "https://educacao.rj.gov.br",
                "sector": "Educação",
                "confidence": 0.95,
                "emails": {
                    "secretario@educacao.rj.gov.br": "★ Alto",
                    "diretora.ana@educacao.rj.gov.br": "★ Alto",
                    "contato@educacao.rj.gov.br": "◆ Médio",
                    "suporte@educacao.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2199-9999", "(21) 2199-8888"],
                "gestores": ["Dr. Carlos Eduardo", "Drª Ana Silva"],
            },
            "Secretaria de Saúde RJ": {
                "domain": "https://adm.saude.rj.gov.br",
                "sector": "Saúde",
                "confidence": 0.92,
                "emails": {
                    "secretario@saude.rj.gov.br": "★ Alto",
                    "contato@saude.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2333-4444"],
                "gestores": ["Dr. Roberto Costa"],
            },
            "Tribunal de Justiça do RJ": {
                "domain": "https://www.tjrj.jus.br",
                "sector": "Justiça",
                "confidence": 0.88,
                "emails": {
                    "protocolo@tjrj.jus.br": "◆ Médio",
                    "ouvidoria@tjrj.jus.br": "◆ Médio",
                },
                "phones": ["(21) 2131-7555"],
                "gestores": ["Des. Fernando Martins"],
            },
            "UFRJ - Universidade Federal": {
                "domain": "https://www.ufrj.br",
                "sector": "Educação",
                "confidence": 0.90,
                "emails": {
                    "reitoria@ufrj.br": "★ Alto",
                    "pesquisa@ufrj.br": "★ Alto",
                    "contato@ufrj.br": "◆ Médio",
                },
                "phones": ["(21) 3938-9090"],
                "gestores": ["Prof. Dr. Carlos Lapa"],
            },
            "Fiocruz - Fundação Oswaldo Cruz": {
                "domain": "https://www.fiocruz.br",
                "sector": "Pesquisa",
                "confidence": 0.93,
                "emails": {
                    "presidencia@fiocruz.br": "★ Alto",
                    "pesquisa@fiocruz.br": "★ Alto",
                    "comunicacao@fiocruz.br": "◆ Médio",
                },
                "phones": ["(21) 3865-8000"],
                "gestores": ["Drª Maria de Lourdes"],
            },
            "Petrobras - Sede RJ": {
                "domain": "https://www.petrobras.com.br",
                "sector": "Órgão Administrativo",
                "confidence": 0.85,
                "emails": {
                    "contato@petrobras.com.br": "◆ Médio",
                    "investidor@petrobras.com.br": "◆ Médio",
                },
                "phones": ["(21) 3224-1000"],
                "gestores": ["CEO João Carlos"],
            },
            "Prefeitura Rio de Janeiro": {
                "domain": "https://www.rio.rj.gov.br",
                "sector": "Órgão Administrativo",
                "confidence": 0.91,
                "emails": {
                    "prefeito@rio.rj.gov.br": "★ Alto",
                    "secretariaexecutiva@rio.rj.gov.br": "★ Alto",
                    "contato@rio.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2976-1234"],
                "gestores": ["Prefeito Eduardo Paes"],
            },
            "Secretaria de Meio Ambiente RJ": {
                "domain": "https://www.inea.rj.gov.br",
                "sector": "Meio Ambiente",
                "confidence": 0.87,
                "emails": {
                    "secretario@inea.rj.gov.br": "★ Alto",
                    "denuncias@inea.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2131-7555"],
                "gestores": ["Eng. Fernando Silva"],
            },
            "Defensoria Pública RJ": {
                "domain": "https://www.defensoria.rj.gov.br",
                "sector": "Justiça",
                "confidence": 0.89,
                "emails": {
                    "defensoria@defensoria.rj.gov.br": "★ Alto",
                    "protocolo@defensoria.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2299-0999"],
                "gestores": ["Defensor Público Chefe"],
            },
            "ALERJ - Assembleia Legislativa": {
                "domain": "https://www.alerj.rj.gov.br",
                "sector": "Órgão Administrativo",
                "confidence": 0.86,
                "emails": {
                    "presidencia@alerj.rj.gov.br": "★ Alto",
                    "protocolo@alerj.rj.gov.br": "◆ Médio",
                    "contato@alerj.rj.gov.br": "◆ Médio",
                },
                "phones": ["(21) 2299-5000"],
                "gestores": ["Presidente Deputado"],
            },
        }
    }
    
    return demo_data

def main():
    print("=" * 70)
    print("🎬 RJ PROSPECTOR - DEMONSTRAÇÃO COM DADOS MOCKADOS")
    print("=" * 70)
    print()
    
    # Gera dados
    print("📊 Gerando dados de demonstração...")
    demo_data = generate_demo_data()
    
    # Printa resumo
    print(f"\n✓ Criados {len(demo_data['entities'])} órgãos públicos fictícios")
    
    # Conta estatísticas
    total_emails_alto = sum(
        len([v for v in e.get('emails', {}).values() if v == '★ Alto'])
        for e in demo_data['entities'].values()
    )
    total_emails_medio = sum(
        len([v for v in e.get('emails', {}).values() if v == '◆ Médio'])
        for e in demo_data['entities'].values()
    )
    total_phones = sum(len(e.get('phones', [])) for e in demo_data['entities'].values())
    
    sectors = set(e['sector'] for e in demo_data['entities'].values())
    
    print(f"  - E-mails (★ Alto): {total_emails_alto}")
    print(f"  - E-mails (◆ Médio): {total_emails_medio}")
    print(f"  - Telefones: {total_phones}")
    print(f"  - Setores: {len(sectors)}")
    
    # Exporta
    print("\n📤 Exportando em 4 formatos...")
    exporter = Exporter()
    files = exporter.export_all(demo_data)
    
    # Printa resultado
    print("\n✨ Demonstração concluída!")
    print("\n📁 Arquivos gerados:")
    for fmt, path in files.items():
        size = path.stat().st_size / 1024
        print(f"  {fmt:<6} → {path.name:<40} ({size:.1f} KB)")
    
    print("\n📊 Próximas etapas:")
    print("  1. Abrir o dashboard: open dashboard/index.html")
    print("  2. Carregar o arquivo: output/final_*.json")
    print("  3. Explorar os dados!")
    
    print("\n💡 Dica: Para dados reais, execute:")
    print("  python main.py --max-entities 30")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️  Demonstração interrompida")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
