#!/bin/bash
# RJ Prospector - Quick Start Script
# Uso: bash quickstart.sh

set -e

echo "======================================================================"
echo "🚀 RJ PROSPECTOR - QUICK START"
echo "======================================================================"
echo ""

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar Python
echo -n "📌 Verificando Python... "
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 não encontrado${NC}"
    exit 1
fi
PY_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $PY_VERSION${NC}"

# Instalar dependências
echo -n "📦 Instalando dependências... "
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Concluído${NC}"

# Opções
echo ""
echo "Escolha uma opção:"
echo ""
echo "1) ${YELLOW}Teste rápido${NC} (30 entidades com dados mockados)"
echo "2) ${YELLOW}Teste rápido${NC} (30 entidades com Firecrawl)"
echo "3) ${YELLOW}Execução completa${NC} (todas as entidades)"
echo "4) ${YELLOW}Abrir dashboard${NC} com dados demo"
echo ""

read -p "Digite a opção (1-4): " option

case $option in
    1)
        echo ""
        echo "🎬 Gerando dados de demonstração..."
        python3 demo.py
        echo ""
        echo "💡 Próximo: Abrir dashboard"
        echo "   open dashboard/index.html"
        ;;
    2)
        echo ""
        echo "🔍 Validando instalação..."
        python3 test_install.py
        echo ""
        echo "🚀 Iniciando pipeline com 30 entidades..."
        python3 main.py --max-entities 30
        echo ""
        echo "💡 Abrir dashboard:"
        echo "   open dashboard/index.html"
        ;;
    3)
        echo ""
        echo "🔍 Validando instalação..."
        python3 test_install.py
        echo ""
        echo "🚀 Iniciando pipeline completo..."
        python3 main.py
        echo ""
        echo "💡 Abrir dashboard:"
        echo "   open dashboard/index.html"
        ;;
    4)
        echo ""
        echo "🎬 Gerando dados de demonstração primeiro..."
        python3 demo.py
        echo ""
        echo "🌐 Abrindo dashboard..."
        if [[ "$OSTYPE" == "darwin"* ]]; then
            open dashboard/index.html
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            xdg-open dashboard/index.html
        else
            echo "   Dashboard disponível em: dashboard/index.html"
        fi
        ;;
    *)
        echo -e "${RED}Opção inválida${NC}"
        exit 1
        ;;
esac

echo ""
echo "======================================================================"
echo "✨ Done!"
echo "======================================================================"
