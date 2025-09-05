#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline Simples - Boletins_gmail
=================================

Executa o pipeline completo com configuração automática.
"""

import os
import sys
import json
import logging
import time
from datetime import datetime

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent
from agents.segmentation_agent import SegmentationAgent
from agents.reading_agent import ReadingAgent
from agents.bulletin_agent import BulletinAgent
from utils.logger import setup_logger

def run_simple_pipeline():
    """Executa pipeline simples."""
    print("🚀 Boletins_gmail - Pipeline Simples")
    print("=" * 45)
    
    # Configurar logging
    logger = setup_logger("simple_pipeline")
    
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
        
        # FASE 1: COLETA
        print("\n📧 FASE 1: Coleta de newsletters...")
        start_time = time.time()
        
        collection_result = collection_agent.collect_all_newsletters()
        collection_time = time.time() - start_time
        
        print(f"✅ Coleta: {len(collection_result.relevant_newsletters)} newsletters em {collection_time:.2f}s")
        
        if not collection_result.relevant_newsletters:
            print("❌ Nenhuma newsletter coletada")
            return False
        
        # FASE 2: SEGMENTAÇÃO
        print("\n🧠 FASE 2: Segmentação...")
        start_time = time.time()
        
        # Preparar artigos (limitar para teste)
        articles = []
        for newsletter in collection_result.relevant_newsletters[:5]:  # Apenas 5 newsletters
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles[:2]:  # Apenas 2 artigos por newsletter
                    articles.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender
                    })
        
        print(f"📄 {len(articles)} artigos preparados para segmentação")
        
        if not articles:
            print("❌ Nenhum artigo preparado")
            return False
        
        # Segmentar
        segmentation_result = segmentation_agent.segment_content_intelligently(articles)
        segmentation_time = time.time() - start_time
        
        print(f"✅ Segmentação: {sum(len(items) for items in segmentation_result.values())} itens em {segmentation_time:.2f}s")
        
        # Mostrar resultados da segmentação
        for category, items in segmentation_result.items():
            print(f"  📂 {category}: {len(items)} itens")
            if items:
                avg_conf = sum(item.confidence_score for item in items) / len(items)
                print(f"     Confiança média: {avg_conf:.2f}")
        
        # FASE 3: LEITURA (opcional - apenas alguns artigos)
        print("\n📖 FASE 3: Leitura de artigos...")
        start_time = time.time()
        
        # Selecionar alguns artigos para leitura
        articles_for_reading = []
        for category, items in segmentation_result.items():
            if items:
                # Pegar o primeiro item de cada categoria
                item = items[0]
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
                        'category': category
                    })
        
        print(f"📄 {len(articles_for_reading)} artigos selecionados para leitura")
        
        reading_result = None
        if articles_for_reading:
            reading_result = reading_agent.read_articles_completely(articles_for_reading)
            reading_time = time.time() - start_time
            print(f"✅ Leitura: {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos em {reading_time:.2f}s")
        else:
            print("⚠️ Nenhum artigo válido para leitura")
        
        # FASE 4: BOLETIM
        print("\n📋 FASE 4: Geração de boletim...")
        start_time = time.time()
        
        # Preparar dados para boletim
        bulletin_items = []
        for category, items in segmentation_result.items():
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
                    'relevance': item.relevance_score
                })
        
        print(f"📄 {len(bulletin_items)} itens preparados para boletim")
        
        if bulletin_items:
            bulletin_result = bulletin_agent.generate_bulletin(bulletin_items)
            bulletin_time = time.time() - start_time
            
            if bulletin_result.success:
                print(f"✅ Boletim gerado com sucesso em {bulletin_time:.2f}s")
                print(f"📊 Segmentos: {bulletin_result.segments_processed}")
                print(f"📝 Itens: {bulletin_result.items_processed}")
                
                # Mostrar resumo executivo
                if bulletin_result.bulletin.executive_summary:
                    print(f"\n📋 RESUMO EXECUTIVO:")
                    print(f"{bulletin_result.bulletin.executive_summary[:200]}...")
                
                # Salvar boletim
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                os.makedirs("outputs", exist_ok=True)
                
                # Salvar JSON
                json_file = f"outputs/boletim_simples_{timestamp}.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "executive_summary": bulletin_result.bulletin.executive_summary,
                        "segments": bulletin_result.bulletin.segments,
                        "highlights": bulletin_result.bulletin.highlights,
                        "total_items": bulletin_result.bulletin.total_items,
                        "timestamp": datetime.now().isoformat()
                    }, f, indent=2, ensure_ascii=False)
                
                print(f"💾 Boletim salvo em: {json_file}")
                
            else:
                print("❌ Erro na geração do boletim")
                for error in bulletin_result.errors:
                    print(f"  - {error}")
        else:
            print("❌ Nenhum item para boletim")
        
        print("\n🎉 Pipeline simples concluído!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no pipeline: {e}")
        logger.exception("Erro no pipeline simples")
        return False

if __name__ == "__main__":
    success = run_simple_pipeline()
    sys.exit(0 if success else 1)
