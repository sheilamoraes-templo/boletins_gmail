#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para criar cache completo de 5 dias
Coleta todas as newsletters e segmenta tudo, salvando para uso posterior
"""

import os
import sys
import json
import time
from datetime import datetime

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.collection_agent import CollectionAgent
from agents.segmentation_agent import SegmentationAgent
from services.ai_service import AIService
from services.gmail_service import GmailService
from utils.logger import setup_logger

def main():
    print("🚀 Boletins_gmail - Criação de Cache Completo (5 dias)")
    print("=" * 60)
    
    # Inicializar logger
    logger = setup_logger("cache_completo")
    
    # Inicializar serviços
    ai_service = AIService()
    gmail_service = GmailService(logger)
    collection_agent = CollectionAgent(gmail_service, ai_service, logger)
    segmentation_agent = SegmentationAgent(ai_service, logger)
    
    print("✅ Serviços inicializados")
    
    # FASE 1: Coleta completa de 5 dias
    print("\n📧 FASE 1: Coleta completa de newsletters (5 dias)...")
    collection_start = time.time()
    
    collection_result = collection_agent.collect_all_newsletters(days_back=5, max_emails=200)
    collection_time = time.time() - collection_start
    
    print(f"✅ Coleta concluída em {collection_time:.2f}s")
    print(f"📧 Emails processados: {collection_result.total_emails_processed}")
    print(f"📄 Artigos extraídos: {len(collection_result.articles)}")
    
    if not collection_result.articles:
        print("❌ Nenhum artigo encontrado!")
        return
    
    # FASE 2: Segmentação completa
    print(f"\n🧠 FASE 2: Segmentação completa de {len(collection_result.articles)} artigos...")
    segmentation_start = time.time()
    
    # Usar lotes menores para evitar timeout
    batch_size = 10
    all_segments = {}
    total_processed = 0
    
    articles = collection_result.articles
    num_batches = (len(articles) + batch_size - 1) // batch_size
    
    print(f"📦 Processando em {num_batches} lotes de {batch_size} artigos...")
    
    for i in range(0, len(articles), batch_size):
        batch_num = (i // batch_size) + 1
        batch = articles[i:i + batch_size]
        
        print(f"📦 Processando lote {batch_num}/{num_batches} ({len(batch)} artigos)...")
        
        try:
            batch_result = segmentation_agent.segment_content_intelligently(batch)
            
            # Consolidar resultados
            for category, articles_list in batch_result.items():
                if category not in all_segments:
                    all_segments[category] = []
                all_segments[category].extend(articles_list)
                total_processed += len(articles_list)
            
            print(f"✅ Lote {batch_num} concluído")
            
        except Exception as e:
            print(f"❌ Erro no lote {batch_num}: {e}")
            continue
    
    segmentation_time = time.time() - segmentation_start
    
    print(f"✅ Segmentação concluída em {segmentation_time:.2f}s")
    print(f"📊 Total segmentado: {total_processed}")
    
    for category, articles_list in all_segments.items():
        print(f"  📂 {category}: {len(articles_list)} artigos")
    
    # Salvar cache completo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    cache_file = f"outputs/cache_completo_{timestamp}.json"
    
    cache_data = {
        'timestamp': timestamp,
        'collection_info': {
            'total_emails_processed': collection_result.total_emails_processed,
            'total_articles': len(collection_result.articles),
            'collection_time': collection_time,
            'days_back': 5
        },
        'segmentation_info': {
            'total_processed': total_processed,
            'segmentation_time': segmentation_time,
            'categories': list(all_segments.keys()),
            'articles_per_category': {cat: len(articles) for cat, articles in all_segments.items()}
        },
        'articles': collection_result.articles,
        'segments': all_segments
    }
    
    with open(cache_file, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n💾 Cache completo salvo em: {cache_file}")
    
    # Resumo final
    total_time = time.time() - collection_start
    print(f"\n🎉 Cache criado com sucesso!")
    print(f"⏱️ Tempo total: {total_time:.2f}s")
    print(f"📧 Emails processados: {collection_result.total_emails_processed}")
    print(f"📄 Artigos coletados: {len(collection_result.articles)}")
    print(f"📊 Artigos segmentados: {total_processed}")
    print(f"📂 Categorias criadas: {len(all_segments)}")
    
    # Criar arquivo de referência para uso rápido
    reference_file = "outputs/cache_atual.json"
    with open(reference_file, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"📋 Arquivo de referência criado: {reference_file}")
    print(f"\n🚀 Agora você pode usar o pipeline rápido de boletins!")

if __name__ == "__main__":
    main()
