#!/usr/bin/env python3
"""
demo_simple.py - Demonstração minimalista sem dependências de pandas
Gera dados JSON apenas (sem Excel/CSV)
"""
import json
import sys
from pathlib import Path
from datetime import datetime

def generate_demo_json():
    """Gera dados JSON de demonstração."""
    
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
            "Fiocruz": {
                "domain": "https://www.fiocruz.br",
                "sector": "Pesquisa",
                "confidence": 0.93,
                "emails": {
                    "presidencia@fiocruz.br": "★ Alto",
                    "pesquisa@fiocruz.br": "★ Alto",
                },
                "phones": ["(21) 3865-8000"],
                "gestores": ["Drª Maria de Lourdes"],
            },
        }
    }
    
    return demo_data

def main():
    print("=" * 70)
    print("🎬 RJ PROSPECTOR - DEMONSTRAÇÃO (versão simples)")
    print("=" * 70)
    print()
    
    # Gera dados
    print("📊 Gerando dados de demonstração...")
    demo_data = generate_demo_json()
    
    # Printa resumo
    print(f"✓ Criados {len(demo_data['entities'])} órgãos públicos")
    
    # Cria output dir
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Salva JSON
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_file = output_dir / f"final_{timestamp}.json"
    
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(demo_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n📤 Arquivo gerado:")
    print(f"   📊 {json_file}")
    file_size = json_file.stat().st_size / 1024
    print(f"   Tamanho: {file_size:.1f} KB")
    
    # Info
    total_emails = sum(len(e.get('emails', {})) for e in demo_data['entities'].values())
    total_phones = sum(len(e.get('phones', [])) for e in demo_data['entities'].values())
    sectors = set(e['sector'] for e in demo_data['entities'].values())
    
    print(f"\n📊 Dados:")
    print(f"   • Entidades: {len(demo_data['entities'])}")
    print(f"   • E-mails: {total_emails}")
    print(f"   • Telefones: {total_phones}")
    print(f"   • Setores: {len(sectors)}")
    
    print("\n💡 Próximo passo:")
    print("   1. Abra: dashboard/index.html")
    print(f"   2. Carregue: {json_file.name}")
    print("   3. Explore os dados!")
    
    print("\n✨ Pronto!")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
