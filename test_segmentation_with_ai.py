#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste de Segmentação com IA - Boletins_gmail
===========================================

Testa o SegmentationAgent com IA usando dados reais coletados.
"""

import os
import sys
import json
import logging
from datetime import datetime

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.segmentation_agent import SegmentationAgent
from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent
from utils.logger import setup_logger

def test_segmentation_with_ai():
    """Testa a segmentação com IA usando dados reais."""
    print("🧠 Testando Segmentação com IA")
    print("=" * 40)
    
    # Configurar logging
    logger = setup_logger("test_segmentation_ai")
    
    try:
        # 1. Coletar dados reais
        print("📧 Coletando dados do Gmail...")
        gmail_service = GmailService()
        ai_service = AIService()
        collection_agent = CollectionAgent(gmail_service, ai_service, logger)
        
        collection_result = collection_agent.collect_all_newsletters()
        
        if not collection_result.relevant_newsletters:
            print("❌ Nenhuma newsletter coletada")
            return False
        
        print(f"✅ {len(collection_result.relevant_newsletters)} newsletters coletadas")
        
        # 2. Preparar dados para segmentação (pegar apenas alguns para teste)
        articles_for_segmentation = []
        for newsletter in collection_result.relevant_newsletters[:10]:  # Apenas 10 newsletters
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles[:3]:  # Apenas 3 artigos por newsletter
                    articles_for_segmentation.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender,
                        "date": newsletter.date.isoformat()
                    })
        
        print(f"📄 {len(articles_for_segmentation)} artigos preparados para segmentação")
        
        # 3. Testar segmentação com IA
        print("🧠 Testando segmentação com IA...")
        segmentation_agent = SegmentationAgent(ai_service, logger)
        
        start_time = datetime.now()
        segmentation_result = segmentation_agent.segment_content_intelligently(articles_for_segmentation)
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # 4. Analisar resultados
        print("\n📊 RESULTADOS DA SEGMENTAÇÃO COM IA:")
        print("=" * 40)
        
        total_items = sum(len(items) for items in segmentation_result.values())
        print(f"📈 Total de itens processados: {total_items}")
        print(f"⏱️ Tempo de processamento: {processing_time:.2f}s")
        print(f"🚀 Velocidade: {total_items/processing_time:.1f} itens/segundo")
        
        # Estatísticas por categoria
        for category, items in segmentation_result.items():
            print(f"\n📂 {category.upper()}:")
            print(f"   📄 Itens: {len(items)}")
            
            if items:
                avg_confidence = sum(item.confidence_score for item in items) / len(items)
                print(f"   🎯 Confiança média: {avg_confidence:.2f}")
                
                # Mostrar alguns exemplos
                print(f"   📝 Exemplos:")
                for item in items[:3]:
                    print(f"      - {item.title[:60]}... (conf: {item.confidence_score:.2f})")
                    print(f"        Keywords: {', '.join(item.keywords[:3])}")
                    print(f"        Sentimento: {item.sentiment}")
        
        # 5. Salvar resultados
        print("\n💾 Salvando resultados...")
        
        # Preparar dados para JSON
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "processing_time": processing_time,
            "total_items": total_items,
            "method": "ai_segmentation",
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
        
        # Salvar JSON
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = f"outputs/segmentacao_ai_{timestamp}.json"
        os.makedirs("outputs", exist_ok=True)
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Resultados salvos em: {json_file}")
        
        print("\n🎉 Teste de segmentação com IA concluído com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        logger.exception("Erro no teste de segmentação com IA")
        return False

def main():
    """Função principal."""
    success = test_segmentation_with_ai()
    
    if success:
        print("\n✅ Teste concluído com sucesso!")
        print("💡 A segmentação com IA está funcionando corretamente")
    else:
        print("\n❌ Teste falhou")
        print("💡 Verifique as configurações e tente novamente")
    
    return success

if __name__ == "__main__":
    main()
