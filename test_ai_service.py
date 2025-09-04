#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste do AIService
==================

Teste específico para o AIService.
"""

import os
import asyncio
from services.ai_service import AIService

def test_ai_service():
    """Testa o AIService."""
    
    # Definir variáveis de ambiente
    os.environ["OPENROUTER_API_KEY"] = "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"
    os.environ["OPENROUTER_MODEL"] = "google/gemini-2.5-flash"
    os.environ["OPENROUTER_REFERER"] = "https://templo.cc"
    os.environ["OPENROUTER_APP_TITLE"] = "Boletins_gmail"
    
    print("🔍 Testando AIService...")
    print(f"   API Key: {os.environ.get('OPENROUTER_API_KEY', '')[:20]}...")
    print(f"   Model: {os.environ.get('OPENROUTER_MODEL', '')}")
    
    try:
        # Criar serviço
        ai_service = AIService()
        print("✅ AIService criado com sucesso")
        
        # Testar chamada simples
        test_prompt = "Responda apenas com um número entre 1 e 10."
        test_schema = {"type": "object", "properties": {"number": {"type": "number"}}, "required": ["number"]}
        
        print("🤖 Testando chamada da API...")
        response = ai_service.analyze_json(test_prompt, test_schema)
        print(f"✅ Resposta recebida: {response}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no AIService: {e}")
        return False

if __name__ == "__main__":
    test_ai_service()
