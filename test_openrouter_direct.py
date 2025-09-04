#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste Simples da OpenRouter API
==============================

Teste direto para debugar o problema de autenticação.
"""

import os
import requests
import json

def test_openrouter_direct():
    """Teste direto da OpenRouter API."""
    
    # Configurar variáveis
    api_key = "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"
    model = "google/gemini-2.5-flash"
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://templo.cc",
        "X-Title": "Boletins_gmail"
    }
    
    data = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": "Responda apenas com 'OK' se esta mensagem foi recebida."
            }
        ],
        "max_tokens": 10,
        "temperature": 0
    }
    
    print(f"🔍 Testando OpenRouter API diretamente...")
    print(f"   URL: {url}")
    print(f"   Model: {model}")
    print(f"   API Key: {api_key[:20]}...")
    print(f"   Headers: {headers}")
    print(f"   Data: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📊 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Key válida!")
            print(f"   Resposta: {result.get('choices', [{}])[0].get('message', {}).get('content', 'N/A')}")
            return True
        else:
            print(f"❌ Erro na API:")
            print(f"   Status: {response.status_code}")
            print(f"   Resposta: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return False

if __name__ == "__main__":
    test_openrouter_direct()
