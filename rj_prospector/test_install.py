#!/usr/bin/env python3
"""
teste_rj_prospector.py - Validar instalação e dependências
"""
import sys
import subprocess
from pathlib import Path

def test_imports():
    """Testa se todos os módulos podem ser importados."""
    print("🔍 Testando imports...")
    
    modules_to_test = [
        ("requests", "requests"),
        ("dnspython", "dns"),
        ("pandas", "pandas"),
        ("openpyxl", "openpyxl"),
        ("click", "click"),
    ]
    
    all_ok = True
    for package_name, import_name in modules_to_test:
        try:
            __import__(import_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} NÃO INSTALADO")
            all_ok = False
    
    return all_ok

def test_firecrawl_connection():
    """Testa conexão com Firecrawl."""
    print("\n🔌 Testando conexão com Firecrawl (localhost:3000)...")
    
    try:
        import requests
        response = requests.get("http://localhost:3000/health", timeout=5)
        if response.status_code == 200:
            print("  ✓ Firecrawl está rodando em localhost:3000")
            return True
    except:
        print("  ⚠️  Firecrawl NÃO está acessível em localhost:3000")
        print("     Execute: docker run -p 3000:3000 firecrawldev/firecrawl")
        return False

def test_modules():
    """Testa se módulos do projeto podem ser importados."""
    print("\n📦 Testando módulos do projeto...")
    
    modules = [
        "config",
        "searcher",
        "mapper",
        "scraper",
        "validator",
        "classifier",
        "exporter",
        "main",
    ]
    
    all_ok = True
    for mod in modules:
        try:
            __import__(mod)
            print(f"  ✓ {mod}.py")
        except Exception as e:
            print(f"  ✗ {mod}.py: {e}")
            all_ok = False
    
    return all_ok

def main():
    print("=" * 60)
    print("🚀 RJ PROSPECTOR - TESTE DE INSTALAÇÃO")
    print("=" * 60 + "\n")
    
    # Testa imports
    imports_ok = test_imports()
    
    # Testa Firecrawl
    firecrawl_ok = test_firecrawl_connection()
    
    # Testa módulos do projeto
    modules_ok = test_modules()
    
    print("\n" + "=" * 60)
    print("📊 RESUMO")
    print("=" * 60)
    print(f"  Dependências:  {'✓ OK' if imports_ok else '✗ FALTA INSTALAR'}")
    print(f"  Firecrawl:     {'✓ OK' if firecrawl_ok else '⚠️  Não disponível'}")
    print(f"  Módulos:       {'✓ OK' if modules_ok else '✗ ERRO'}")
    
    if imports_ok and modules_ok:
        print("\n✨ Sistema pronto! Execute:")
        print("   python main.py --max-entities 30")
        return 0
    else:
        print("\n❌ Problemas encontrados. Veja acima.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
