#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Gerador de Credenciais OAuth
===========================================

Script para criar credenciais OAuth básicas para teste.
"""

import json
import os

def create_oauth_credentials():
    """Cria arquivo de credenciais OAuth básico."""
    
    credentials = {
        "installed": {
            "client_id": "test-client-id.apps.googleusercontent.com",
            "project_id": "boletins-gmail-test",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": "test-client-secret",
            "redirect_uris": ["http://localhost"]
        }
    }
    
    # Salvar arquivo
    with open("credentials.json", "w", encoding="utf-8") as f:
        json.dump(credentials, f, indent=2)
    
    print("✅ Arquivo credentials.json criado!")
    print("⚠️  ATENÇÃO: Este é um arquivo de teste. Para produção, você precisa:")
    print("   1. Criar projeto no Google Cloud Console")
    print("   2. Habilitar Gmail API")
    print("   3. Criar credenciais OAuth 2.0 reais")
    print("   4. Baixar o arquivo JSON oficial")

if __name__ == "__main__":
    create_oauth_credentials()
