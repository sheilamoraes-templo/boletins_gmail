#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuração do Ambiente de Teste - Boletins_gmail
=================================================

Script para configurar rapidamente o ambiente de teste
e verificar se todas as dependências estão instaladas.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_python_version():
    """Verifica a versão do Python."""
    print("🐍 Verificando versão do Python...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} não é suportado")
        print("💡 Requer Python 3.8 ou superior")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} OK")
    return True

def check_dependencies():
    """Verifica se as dependências estão instaladas."""
    print("\n📦 Verificando dependências...")
    
    required_packages = [
        'requests',
        'beautifulsoup4',
        'google-api-python-client',
        'google-auth-httplib2',
        'google-auth-oauthlib',
        'aiohttp',
        'lxml',
        'trafilatura',
        'readability-lxml',
        'jsonschema'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ Pacotes faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    
    print("✅ Todas as dependências estão instaladas")
    return True

def create_directories():
    """Cria os diretórios necessários."""
    print("\n📁 Criando diretórios...")
    
    directories = [
        'outputs',
        'logs',
        'data',
        'reports'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ {directory}/")
    
    return True

def create_sample_credentials():
    """Cria arquivo de credenciais de exemplo."""
    print("\n🔑 Verificando credenciais...")
    
    credentials_file = "credentials.json"
    
    if os.path.exists(credentials_file):
        print(f"✅ {credentials_file} já existe")
        return True
    
    # Criar arquivo de exemplo
    sample_credentials = {
        "installed": {
            "client_id": "your-client-id.apps.googleusercontent.com",
            "project_id": "your-project-id",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": "your-client-secret",
            "redirect_uris": ["http://localhost"]
        }
    }
    
    with open(credentials_file, 'w') as f:
        json.dump(sample_credentials, f, indent=2)
    
    print(f"⚠️ {credentials_file} criado com dados de exemplo")
    print("💡 Substitua pelos dados reais do Google Cloud Console")
    return True

def create_env_file():
    """Cria arquivo .env de exemplo."""
    print("\n🌍 Verificando variáveis de ambiente...")
    
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"✅ {env_file} já existe")
        return True
    
    # Criar arquivo .env de exemplo
    env_content = """# Boletins_gmail - Variáveis de Ambiente
# =====================================

# Gmail API
GMAIL_CREDENTIALS_JSON=./credentials.json
GMAIL_TOKEN_PICKLE=./token.pickle
GMAIL_SCOPES=modify

# OpenRouter API
OPENROUTER_API_KEY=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
OPENROUTER_MODEL=google/gemini-2.5-flash
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_REFERER=https://templo.cc
OPENROUTER_APP_TITLE=Boletins_gmail

# Configurações do Sistema
LOG_LEVEL=INFO
MAX_ARTICLES_PER_SEGMENT=50
MAX_LINKS_PER_NEWSLETTER=10
MAX_CONTENT_LENGTH=12000
BATCH_SIZE=12
MIN_CONFIDENCE=0.6
HIGH_CONFIDENCE_THRESHOLD=0.8

# Timeouts
GMAIL_TIMEOUT=30
SCRAPING_TIMEOUT=30
AI_TIMEOUT=60
MAX_RETRIES=3

# Diretórios de Saída
LOGS_DIR=./logs
OUTPUTS_DIR=./outputs
DATA_DIR=./data
REPORTS_DIR=./reports
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f"✅ {env_file} criado")
    return True

def test_imports():
    """Testa se os módulos principais podem ser importados."""
    print("\n🔍 Testando imports...")
    
    try:
        from services.gmail_service import GmailService
        print("✅ GmailService")
    except Exception as e:
        print(f"❌ GmailService: {e}")
        return False
    
    try:
        from services.ai_service import AIService
        print("✅ AIService")
    except Exception as e:
        print(f"❌ AIService: {e}")
        return False
    
    try:
        from agents.collection_agent import CollectionAgent
        print("✅ CollectionAgent")
    except Exception as e:
        print(f"❌ CollectionAgent: {e}")
        return False
    
    try:
        from utils.logger import setup_logger
        print("✅ Logger")
    except Exception as e:
        print(f"❌ Logger: {e}")
        return False
    
    return True

def main():
    """Função principal de configuração."""
    print("🚀 Configuração do Ambiente de Teste - Boletins_gmail")
    print("=" * 60)
    
    # Executar verificações
    checks = [
        ("Versão do Python", check_python_version),
        ("Dependências", check_dependencies),
        ("Diretórios", create_directories),
        ("Credenciais", create_sample_credentials),
        ("Variáveis de Ambiente", create_env_file),
        ("Imports", test_imports)
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n🔍 {check_name}...")
        try:
            success = check_func()
            results.append((check_name, success))
        except Exception as e:
            print(f"❌ Erro em {check_name}: {e}")
            results.append((check_name, False))
    
    # Resumo final
    print("\n📊 RESUMO DA CONFIGURAÇÃO:")
    print("=" * 40)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for check_name, success in results:
        status = "✅ OK" if success else "❌ FALHOU"
        print(f"  {check_name}: {status}")
    
    print(f"\n🎯 Resultado: {passed}/{total} verificações passaram")
    
    if passed == total:
        print("\n🎉 Ambiente configurado com sucesso!")
        print("\n📋 Próximos passos:")
        print("1. Configure suas credenciais reais do Gmail")
        print("2. Execute: python test_intermediate_visualizer.py")
        print("3. Verifique os relatórios gerados na pasta 'outputs/'")
    else:
        print("\n⚠️ Algumas verificações falharam.")
        print("💡 Corrija os problemas acima antes de continuar")
    
    return passed == total

if __name__ == "__main__":
    main()
