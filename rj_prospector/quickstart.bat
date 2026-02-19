@echo off
REM RJ Prospector - Quick Start Script para Windows
REM Uso: quickstart.bat

setlocal enabledelayedexpansion

echo ======================================================================
echo 🚀 RJ PROSPECTOR - QUICK START
echo ======================================================================
echo.

REM Verificar Python
echo Checando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python nao encontrado. Instale Python 3.9+
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PY_VERSION=%%i
echo ✓ Python %PY_VERSION%
echo.

REM Instalar dependências
echo Instalando dependencias...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ✗ Erro ao instalar dependencias
    exit /b 1
)
echo ✓ Concluido
echo.

REM Menu
echo Escolha uma opcao:
echo.
echo 1) Teste rapido (30 entidades com dados mockados)
echo 2) Teste rapido (30 entidades com Firecrawl)
echo 3) Execucao completa (todas as entidades)
echo 4) Abrir dashboard com dados demo
echo.

set /p option="Digite a opcao (1-4): "

if "%option%"=="1" (
    echo.
    echo Gerando dados de demonstracao...
    python demo.py
    echo.
    echo Proximo: Abrir dashboard
    echo   start dashboard\index.html
) else if "%option%"=="2" (
    echo.
    echo Validando instalacao...
    python test_install.py
    echo.
    echo Iniciando pipeline com 30 entidades...
    python main.py --max-entities 30
    echo.
    echo Abrir dashboard:
    echo   start dashboard\index.html
) else if "%option%"=="3" (
    echo.
    echo Validando instalacao...
    python test_install.py
    echo.
    echo Iniciando pipeline completo...
    python main.py
    echo.
    echo Abrir dashboard:
    echo   start dashboard\index.html
) else if "%option%"=="4" (
    echo.
    echo Gerando dados de demonstracao primeiro...
    python demo.py
    echo.
    echo Abrindo dashboard...
    start dashboard\index.html
) else (
    echo Opcao invalida
    exit /b 1
)

echo.
echo ======================================================================
echo ✨ Done!
echo ======================================================================
