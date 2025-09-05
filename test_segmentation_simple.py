#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste Simples de Segmentação com IA
==================================
"""

import os
import sys
import json
import logging
from datetime import datetime

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.segmentation_agent import SegmentationAgent
from services.ai_service import AIService
from utils.logger import setup_logger

def test_simple_segmentation():
    """Testa segmentação com dados simples."""
    print("🧠 Teste Simples de Segmentação com IA")
    print("=" * 45)
    
    # Configurar logging
    logger = setup_logger("test_simple_segmentation")
    
    try:
        # Criar serviços
        print("🔧 Criando serviços...")
        ai_service = AIService()
        segmentation_agent = SegmentationAgent(ai_service, logger)
        
        print("✅ Serviços criados com sucesso")
        
        # Dados de teste
        test_items = [
            {
                "id": "1",
                "title": "Nova política de trabalho remoto da empresa",
                "content": "A empresa anunciou uma nova política de trabalho remoto que permite aos funcionários trabalhar de casa três dias por semana. Esta mudança visa melhorar o equilíbrio entre vida pessoal e profissional."
            },
            {
                "id": "2", 
                "title": "Mudanças na legislação trabalhista brasileira",
                "content": "O governo anunciou novas mudanças na CLT que afetarão as empresas e trabalhadores. As alterações incluem novas regras para contratação e demissão."
            },
            {
                "id": "3",
                "title": "Campanha de marketing digital aumenta vendas em 30%",
                "content": "A nova campanha de marketing digital resultou em um aumento de 30% nas vendas online. A estratégia focou em redes sociais e SEO."
            },
            {
                "id": "4",
                "title": "Compliance e regulamentação de dados pessoais",
                "content": "As empresas precisam se adequar às novas regulamentações de proteção de dados pessoais. A LGPD estabelece novas obrigações para o tratamento de informações."
            },
            {
                "id": "5",
                "title": "Tendências em recursos humanos para 2024",
                "content": "As principais tendências em RH incluem inteligência artificial na contratação, diversidade e inclusão, e programas de bem-estar dos funcionários."
            }
        ]
        
        print(f"📄 Testando com {len(test_items)} itens...")
        
        # Testar segmentação
        start_time = datetime.now()
        segmentation_result = segmentation_agent.segment_content_intelligently(test_items)
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # Analisar resultados
        print("\n📊 RESULTADOS:")
        print("=" * 20)
        
        total_items = sum(len(items) for items in segmentation_result.values())
        print(f"📈 Total processado: {total_items}")
        print(f"⏱️ Tempo: {processing_time:.2f}s")
        print(f"🚀 Velocidade: {total_items/processing_time:.1f} itens/segundo")
        
        # Mostrar resultados por categoria
        for category, items in segmentation_result.items():
            print(f"\n📂 {category.upper()}:")
            print(f"   📄 Itens: {len(items)}")
            
            if items:
                avg_confidence = sum(item.confidence_score for item in items) / len(items)
                print(f"   🎯 Confiança média: {avg_confidence:.2f}")
                
                print(f"   📝 Itens:")
                for item in items:
                    print(f"      - {item.title}")
                    print(f"        Confiança: {item.confidence_score:.2f}")
                    print(f"        Keywords: {', '.join(item.keywords[:3])}")
                    print(f"        Sentimento: {item.sentiment}")
                    if item.reasoning:
                        print(f"        Razão: {item.reasoning[:100]}...")
                    print()
        
        # Salvar resultados
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = f"outputs/teste_segmentation_simple_{timestamp}.json"
        
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "processing_time": processing_time,
            "total_items": total_items,
            "method": "ai_segmentation_simple",
            "categories": {}
        }
        
        for category, items in segmentation_result.items():
            results_data["categories"][category] = {
                "count": len(items),
                "avg_confidence": sum(item.confidence_score for item in items) / max(len(items), 1),
                "items": [
                    {
                        "id": item.id,
                        "title": item.title,
                        "confidence": item.confidence_score,
                        "keywords": item.keywords,
                        "sentiment": item.sentiment,
                        "subcategories": item.subcategories,
                        "reasoning": item.reasoning
                    }
                    for item in items
                ]
            }
        
        os.makedirs("outputs", exist_ok=True)
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Resultados salvos em: {json_file}")
        print("\n🎉 Teste concluído com sucesso!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        logger.exception("Erro no teste simples")
        return False

if __name__ == "__main__":
    success = test_simple_segmentation()
    if not success:
        sys.exit(1)
