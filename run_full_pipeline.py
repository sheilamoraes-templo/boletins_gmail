#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline Completo - Boletins_gmail
=================================

Executa o pipeline completo sem limitações para coletar muitas notícias.
"""

import os
import sys
import json
import time
from datetime import datetime

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['OPENROUTER_REFERER'] = 'https://templo.cc'
os.environ['OPENROUTER_APP_TITLE'] = 'Boletins_gmail'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'
os.environ['GMAIL_TOKEN_PICKLE'] = './token.pickle'
os.environ['GMAIL_SCOPES'] = 'modify'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent
from agents.segmentation_agent import SegmentationAgent
from agents.reading_agent import ReadingAgent
from agents.bulletin_agent import BulletinAgent
from utils.logger import setup_logger

def main():
    """Executa o pipeline completo."""
    print("🚀 Boletins_gmail - Pipeline Completo")
    print("=" * 50)
    
    # Configurar logger
    logger = setup_logger("pipeline_completo")
    
    try:
        # Inicializar serviços
        print("🔧 Inicializando serviços...")
        gmail_service = GmailService()
        ai_service = AIService()
        print("✅ Serviços inicializados")
        
        # Inicializar agents
        print("🤖 Inicializando agents...")
        collection_agent = CollectionAgent(gmail_service, ai_service, logger)
        segmentation_agent = SegmentationAgent(ai_service, logger)
        reading_agent = ReadingAgent(ai_service, logger)
        bulletin_agent = BulletinAgent(ai_service, logger)
        print("✅ Agents inicializados")
        
        start_time = time.time()
        
        # FASE 1: COLETA COMPLETA
        print("\n📧 FASE 1: Coleta completa de newsletters...")
        collection_result = collection_agent.collect_all_newsletters()
        collection_time = time.time() - start_time
        
        print(f"✅ Coleta: {len(collection_result.relevant_newsletters)} newsletters em {collection_time:.2f}s")
        
        if not collection_result.relevant_newsletters:
            print("⚠️ Nenhuma newsletter coletada. Encerrando pipeline.")
            return
        
        # Extrair TODOS os artigos para segmentação (sem limitação)
        all_articles = []
        for newsletter in collection_result.relevant_newsletters:
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles:
                    all_articles.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender,
                        "date": newsletter.date.isoformat() if hasattr(newsletter, 'date') and newsletter.date else None
                    })
        
        print(f"📄 Total de artigos extraídos: {len(all_articles)}")
        
        if not all_articles:
            print("⚠️ Nenhum artigo extraído. Encerrando pipeline.")
            return
        
        # FASE 2: SEGMENTAÇÃO COMPLETA (com lotes menores)
        print(f"\n🧠 FASE 2: Segmentação de {len(all_articles)} artigos...")
        print("⚠️ Usando lotes menores para evitar timeout...")
        
        # Processar em lotes menores para evitar timeout
        batch_size = 5  # Reduzir de 12 para 5
        segmented_buckets = {}
        total_batches = (len(all_articles) + batch_size - 1) // batch_size
        
        segmentation_start = time.time()
        
        for i in range(0, len(all_articles), batch_size):
            batch_num = (i // batch_size) + 1
            batch = all_articles[i:i + batch_size]
            
            print(f"📦 Processando lote {batch_num}/{total_batches} ({len(batch)} artigos)...")
            batch_start = time.time()
            
            try:
                batch_result = segmentation_agent.segment_content_intelligently(batch)
                batch_time = time.time() - batch_start
                
                # Consolidar resultados
                for category, items in batch_result.items():
                    if category not in segmented_buckets:
                        segmented_buckets[category] = []
                    segmented_buckets[category].extend(items)
                
                print(f"✅ Lote {batch_num} concluído em {batch_time:.2f}s")
                
            except Exception as e:
                print(f"❌ Erro no lote {batch_num}: {e}")
                continue
        
        segmentation_time = time.time() - segmentation_start
        
        total_segmented_items = sum(len(items) for items in segmented_buckets.values())
        print(f"✅ Segmentação: {total_segmented_items} itens em {segmentation_time:.2f}s")
        
        for cat, items in segmented_buckets.items():
            avg_conf = sum(item.confidence_score for item in items) / len(items) if items else 0
            print(f"  📂 {cat}: {len(items)} itens (confiança média: {avg_conf:.2f})")
        
        if not segmented_buckets:
            print("⚠️ Nenhuma categoria segmentada. Encerrando pipeline.")
            return
        
        # FASE 3: LEITURA DE ARTIGOS (mais artigos)
        print(f"\n📖 FASE 3: Leitura de artigos...")
        reading_start = time.time()
        
        # Selecionar mais artigos para leitura (até 10 por categoria)
        articles_for_reading = []
        for category, items in segmented_buckets.items():
            for i, item in enumerate(items[:10]):  # Até 10 artigos por categoria
                content = item.content or ''
                url = ''
                if 'http' in content:
                    import re
                    url_match = re.search(r'https?://[^\s]+', content)
                    if url_match:
                        url = url_match.group(0)
                
                if url:
                    articles_for_reading.append({
                        'url': url,
                        'title': item.title,
                        'category': category,
                        'source': item.source if hasattr(item, 'source') else 'unknown'
                    })
        
        print(f"📄 {len(articles_for_reading)} artigos selecionados para leitura")
        
        reading_result = None
        if articles_for_reading:
            reading_result = reading_agent.read_articles_completely(articles_for_reading)
            print(f"✅ Leitura: {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos em {reading_result.processing_time:.2f}s")
        
        reading_time = time.time() - reading_start
        
        # FASE 4: GERAÇÃO DE BOLETIM COMPLETO
        print(f"\n📋 FASE 4: Geração de boletim completo...")
        bulletin_start = time.time()
        
        bulletin_items = []
        for category, items in segmented_buckets.items():
            for item in items:
                content = item.content or ''
                url = ''
                if 'http' in content:
                    import re
                    url_match = re.search(r'https?://[^\s]+', content)
                    if url_match:
                        url = url_match.group(0)
                
                bulletin_items.append({
                    'title': item.title,
                    'content': content.replace(url, '').strip() if url else content,
                    'url': url,
                    'category': category,
                    'sentiment': item.sentiment,
                    'keywords': item.keywords,
                    'relevance': item.relevance_score,
                    'source': item.source if hasattr(item, 'source') else 'unknown'
                })
        
        print(f"📄 {len(bulletin_items)} itens preparados para boletim")
        
        bulletin_result = None
        if bulletin_items:
            # Adicionar informações sobre notícias lidas
            read_articles_info = []
            if reading_result and reading_result.articles:
                for article in reading_result.articles:
                    read_articles_info.append({
                        'title': article.title,
                        'url': article.url,
                        'content': article.content,
                        'category': article.category,
                        'summary': article.summary
                    })
            
            bulletin_result = bulletin_agent.generate_bulletin(bulletin_items, read_articles_info)
            print(f"✅ Boletim gerado com sucesso em {bulletin_result.processing_time:.2f}s")
            print(f"📊 Segmentos: {bulletin_result.segments_processed}")
            print(f"📝 Itens: {bulletin_result.items_processed}")
        
        bulletin_time = time.time() - bulletin_start
        total_time = time.time() - start_time
        
        # Preparar resultado completo
        result = {
            "success": True,
            "total_time": total_time,
            "newsletters": len(collection_result.relevant_newsletters),
            "articles": len(all_articles),
            "segments": len(segmented_buckets),
            "articles_read": len(articles_for_reading),
            "reading_success_rate": f"{reading_result.successful_reads}/{reading_result.total_articles_processed}" if reading_result else "N/A",
            "segmented_data": {},  # Adicionar dados de segmentação
            "phases": {
                "collection": {"time": collection_time, "items": len(collection_result.relevant_newsletters)},
                "segmentation": {"time": segmentation_time, "items": total_segmented_items},
                "reading": {"time": reading_time, "items": len(articles_for_reading)},
                "bulletin": {"time": bulletin_time, "items": len(bulletin_items)}
            }
        }
        
        # Converter dados de segmentação para formato serializável
        for category, items in segmented_buckets.items():
            result["segmented_data"][category] = []
            for item in items:
                result["segmented_data"][category].append({
                    "id": item.id,
                    "title": item.title,
                    "content": item.content,
                    "category": item.category.value,
                    "confidence_score": item.confidence_score,
                    "subcategories": item.subcategories,
                    "keywords": item.keywords,
                    "sentiment": item.sentiment,
                    "relevance_score": item.relevance_score,
                    "reasoning": getattr(item, 'reasoning', '')
                })
        
        if bulletin_result and bulletin_result.success:
            result["bulletin"] = {
                "executive_summary": bulletin_result.bulletin.executive_summary,
                "segments": bulletin_result.bulletin.segments,
                "highlights": bulletin_result.bulletin.highlights,
                "total_items": bulletin_result.bulletin.total_items
            }
        
        # Salvar resultado completo
        os.makedirs("outputs", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = f"outputs/pipeline_completo_{timestamp}.json"
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Resultado salvo em: {json_file}")
        
        # Resumo final
        print(f"\n🎉 Pipeline completo concluído!")
        print(f"⏱️ Tempo total: {total_time:.2f}s")
        print(f"📧 Newsletters: {len(collection_result.relevant_newsletters)}")
        print(f"📄 Artigos: {len(all_articles)}")
        print(f"📂 Segmentos: {len(segmented_buckets)}")
        print(f"📖 Lidos: {len(articles_for_reading)}")
        
        if bulletin_result and bulletin_result.success:
            print(f"\n📋 RESUMO EXECUTIVO:")
            print(bulletin_result.bulletin.executive_summary[:200] + "...")
        
        print(f"\n🌐 Agora você pode visualizar os resultados em:")
        print(f"   http://localhost:8080")
        
    except Exception as e:
        print(f"❌ Erro no pipeline: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
