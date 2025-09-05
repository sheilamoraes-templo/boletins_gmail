#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste do Modo Fallback de Segmentação
====================================

Testa o SegmentationAgentFallback com dados reais coletados.
"""

import os
import sys
import json
import logging
from datetime import datetime

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.segmentation_agent_fallback import SegmentationAgentFallback
from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent
from utils.logger import setup_logger

def test_fallback_with_real_data():
    """Testa o fallback com dados reais do Gmail."""
    print("🧪 Testando Modo Fallback de Segmentação")
    print("=" * 50)
    
    # Configurar logging
    logger = setup_logger("test_fallback")
    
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
        
        # 2. Preparar dados para segmentação
        articles_for_segmentation = []
        for newsletter in collection_result.relevant_newsletters:
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles:
                    articles_for_segmentation.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender,
                        "date": newsletter.date.isoformat()
                    })
        
        print(f"📄 {len(articles_for_segmentation)} artigos preparados para segmentação")
        
        # 3. Testar segmentação fallback
        print("🧠 Testando segmentação fallback...")
        fallback_agent = SegmentationAgentFallback(logger)
        
        start_time = datetime.now()
        segmentation_result = fallback_agent.segment_content_intelligently(articles_for_segmentation)
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # 4. Analisar resultados
        print("\n📊 RESULTADOS DA SEGMENTAÇÃO FALLBACK:")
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
        
        # 5. Salvar resultados
        print("\n💾 Salvando resultados...")
        
        # Preparar dados para JSON
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "processing_time": processing_time,
            "total_items": total_items,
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
                        "subcategories": item.subcategories
                    }
                    for item in items
                ]
            }
        
        # Salvar JSON
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = f"outputs/segmentacao_fallback_{timestamp}.json"
        os.makedirs("outputs", exist_ok=True)
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Resultados salvos em: {json_file}")
        
        # 6. Gerar relatório HTML simples
        html_file = f"outputs/relatorio_fallback_{timestamp}.html"
        create_fallback_report(results_data, html_file)
        print(f"🌐 Relatório HTML: {html_file}")
        
        print("\n🎉 Teste do modo fallback concluído com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        logger.exception("Erro no teste de fallback")
        return False

def create_fallback_report(data: dict, output_file: str):
    """Cria relatório HTML simples para os resultados do fallback."""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Relatório Fallback</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        .category-section {{
            padding: 30px;
            border-bottom: 1px solid #eee;
        }}
        .category-title {{
            color: #333;
            font-size: 1.5em;
            margin-bottom: 20px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }}
        .item {{
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 15px;
            margin: 10px 0;
        }}
        .item-title {{
            font-weight: bold;
            margin-bottom: 8px;
        }}
        .item-meta {{
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 Boletins_gmail - Modo Fallback</h1>
            <p>Relatório de Segmentação Offline</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{data['total_items']}</div>
                <div>Itens Processados</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['processing_time']:.2f}s</div>
                <div>Tempo de Processamento</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(data['categories'])}</div>
                <div>Categorias Encontradas</div>
            </div>
        </div>
        
        {generate_category_html(data['categories'])}
        
        <div style="text-align: center; padding: 20px; color: #666;">
            Relatório gerado em: {data['timestamp']}
        </div>
    </div>
</body>
</html>
    """
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

def generate_category_html(categories: dict) -> str:
    """Gera HTML para as categorias."""
    html = ""
    
    for category, data in categories.items():
        html += f"""
        <div class="category-section">
            <h2 class="category-title">{category.replace('_', ' ').title()}</h2>
            <p><strong>Itens:</strong> {data['count']} | <strong>Confiança média:</strong> {data['avg_confidence']:.2f}</p>
        """
        
        for item in data['items'][:10]:  # Mostrar apenas os primeiros 10
            html += f"""
            <div class="item">
                <div class="item-title">{item['title'][:80]}{'...' if len(item['title']) > 80 else ''}</div>
                <div class="item-meta">
                    Confiança: {item['confidence']:.2f} | 
                    Sentimento: {item['sentiment']} | 
                    Keywords: {', '.join(item['keywords'][:3])}
                </div>
            </div>
            """
        
        html += "</div>"
    
    return html

def main():
    """Função principal."""
    success = test_fallback_with_real_data()
    
    if success:
        print("\n✅ Teste concluído com sucesso!")
        print("💡 O modo fallback está funcionando corretamente")
    else:
        print("\n❌ Teste falhou")
        print("💡 Verifique as configurações e tente novamente")
    
    return success

if __name__ == "__main__":
    main()
