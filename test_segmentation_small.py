#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste de Segmentação Pequeno
============================
Testa a segmentação com apenas alguns artigos para diagnosticar o problema.
"""

import os
import sys
import time

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['OPENROUTER_REFERER'] = 'https://templo.cc'
os.environ['OPENROUTER_APP_TITLE'] = 'Boletins_gmail'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.ai_service import AIService
from agents.segmentation_agent import SegmentationAgent
from utils.logger import setup_logger

def main():
    """Testa segmentação com poucos artigos."""
    print("🧪 Teste de Segmentação Pequeno")
    print("=" * 40)
    
    # Configurar logger
    logger = setup_logger("test_segmentation")
    
    try:
        # Inicializar serviços
        print("🔧 Inicializando serviços...")
        ai_service = AIService()
        segmentation_agent = SegmentationAgent(ai_service, logger)
        print("✅ Serviços inicializados")
        
        # Dados de teste pequenos
        test_articles = [
            {
                "id": "test_1",
                "title": "OpenAI launches new AI model for business applications",
                "content": "OpenAI has released a new AI model specifically designed for enterprise use cases, focusing on productivity and automation.",
                "source": "TechCrunch",
                "date": "2025-01-05"
            },
            {
                "id": "test_2", 
                "title": "New labor law changes affect remote work policies",
                "content": "Recent changes in labor legislation require companies to update their remote work policies and employee contracts.",
                "source": "Legal News",
                "date": "2025-01-05"
            },
            {
                "id": "test_3",
                "title": "Marketing trends for 2025: AI-driven campaigns",
                "content": "Marketing professionals are adopting AI tools to create more personalized and effective advertising campaigns.",
                "source": "Marketing Weekly",
                "date": "2025-01-05"
            }
        ]
        
        print(f"📄 Testando segmentação com {len(test_articles)} artigos...")
        
        start_time = time.time()
        result = segmentation_agent.segment_content_intelligently(test_articles)
        processing_time = time.time() - start_time
        
        print(f"✅ Segmentação concluída em {processing_time:.2f}s")
        
        # Mostrar resultados
        for category, items in result.items():
            print(f"\n📂 {category}: {len(items)} itens")
            for item in items:
                print(f"  • {item.title} (confiança: {item.confidence_score:.2f})")
        
        print(f"\n🎉 Teste concluído com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
