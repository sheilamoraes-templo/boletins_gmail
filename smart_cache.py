#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Cache Otimizado - Boletins_gmail
==========================================

Sistema inteligente de cache que permite:
1. Criar cache uma vez (coleta + segmentação)
2. Gerar boletins rapidamente do cache
3. Evitar reprocessamento desnecessário
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Any

# Carregar variáveis de ambiente do arquivo .env
try:
    with open('.env', 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()
except (FileNotFoundError, UnicodeDecodeError):
    # Se não conseguir carregar o .env, usar valores padrão
    pass

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API_KEY', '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')
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['OPENROUTER_REFERER'] = 'https://templo.cc'
os.environ['OPENROUTER_APP_TITLE'] = 'Boletins_gmail'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'
os.environ['GMAIL_TOKEN_PICKLE'] = './token.pickle'

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.collection_agent import CollectionAgent
from agents.segmentation_agent import SegmentationAgent
from agents.selection_agent import SelectionAgent
from agents.reading_agent import ReadingAgent
from agents.bulletin_agent import BulletinAgent
from services.gmail_service import GmailService
from services.ai_service import AIService
from utils.logger import setup_logger

class SmartCacheManager:
    """Gerenciador inteligente de cache"""
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.logger = setup_logger("smart_cache")
    
    def create_cache(self) -> str:
        """Cria cache completo (coleta + segmentação)"""
        print("🚀 Criando cache completo...")
        print("=" * 50)
        
        # Inicializar serviços
        gmail_service = GmailService()
        ai_service = AIService()
        logger = setup_logger("cache_creation")
        
        # Inicializar agents
        collection_agent = CollectionAgent(gmail_service, ai_service, logger)
        segmentation_agent = SegmentationAgent(ai_service, logger)
        
        start_time = time.time()
        
        # FASE 1: Coleta
        print("📧 Coletando newsletters...")
        collection_result = collection_agent.collect_all_newsletters()
        collection_time = time.time() - start_time
        
        print(f"✅ {len(collection_result.relevant_newsletters)} newsletters coletadas em {collection_time:.2f}s")
        
        if not collection_result.relevant_newsletters:
            print("❌ Nenhuma newsletter encontrada!")
            return None
        
        # Extrair artigos
        all_articles = []
        for newsletter in collection_result.relevant_newsletters:
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles:
                    all_articles.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender,
                        "date": newsletter.date.isoformat() if newsletter.date else None
                    })
        
        print(f"📄 {len(all_articles)} artigos extraídos")
        
        # FASE 2: Segmentação
        print("🧠 Segmentando artigos...")
        segmentation_start = time.time()
        
        # Processar em lotes menores para evitar timeout
        batch_size = 8
        segmented_buckets = {}
        
        for i in range(0, len(all_articles), batch_size):
            batch = all_articles[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (len(all_articles) + batch_size - 1) // batch_size
            
            print(f"📦 Processando lote {batch_num}/{total_batches} ({len(batch)} artigos)...")
            
            try:
                batch_result = segmentation_agent.segment_content_intelligently(batch)
                
                # Consolidar resultados
                for category, items in batch_result.items():
                    if category not in segmented_buckets:
                        segmented_buckets[category] = []
                    segmented_buckets[category].extend(items)
                
            except Exception as e:
                print(f"❌ Erro no lote {batch_num}: {e}")
                continue
        
        segmentation_time = time.time() - segmentation_start
        total_segmented = sum(len(items) for items in segmented_buckets.values())
        
        print(f"✅ {total_segmented} artigos segmentados em {segmentation_time:.2f}s")
        
        # Salvar cache
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        cache_file = os.path.join(self.cache_dir, f"smart_cache_{timestamp}.json")
        
        cache_data = {
            'timestamp': timestamp,
            'metadata': {
                'collection_time': collection_time,
                'segmentation_time': segmentation_time,
                'total_newsletters': len(collection_result.relevant_newsletters),
                'total_articles': len(all_articles),
                'total_segmented': total_segmented,
                'categories': list(segmented_buckets.keys())
            },
            'segmented_data': {}
        }
        
        # Converter dados de segmentação para formato serializável
        for category, items in segmented_buckets.items():
            cache_data['segmented_data'][category] = []
            for item in items:
                cache_data['segmented_data'][category].append({
                    'id': item.id,
                    'title': item.title,
                    'content': item.content,
                    'category': item.category.value,
                    'confidence_score': item.confidence_score,
                    'subcategories': item.subcategories,
                    'keywords': item.keywords,
                    'sentiment': item.sentiment,
                    'relevance_score': item.relevance_score,
                    'reasoning': getattr(item, 'reasoning', '')
                })
        
        # Salvar cache
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        
        # Criar referência para o cache mais recente
        latest_file = os.path.join(self.cache_dir, "latest_smart_cache.json")
        with open(latest_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        
        total_time = time.time() - start_time
        print(f"\n🎉 Cache criado com sucesso!")
        print(f"📁 Arquivo: {cache_file}")
        print(f"⏱️ Tempo total: {total_time:.2f}s")
        print(f"📊 {total_segmented} artigos em {len(segmented_buckets)} categorias")
        
        return cache_file
    
    def generate_boletins_from_cache(self) -> str:
        """Gera boletins a partir do cache"""
        print("🚀 Gerando boletins do cache...")
        print("=" * 50)
        
        # Carregar cache
        latest_file = os.path.join(self.cache_dir, "latest_smart_cache.json")
        
        if not os.path.exists(latest_file):
            print("❌ Nenhum cache encontrado!")
            print("Execute primeiro: python smart_cache.py cache")
            return None
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
        
        print(f"📂 Cache carregado: {cache_data['timestamp']}")
        print(f"📄 {cache_data['metadata']['total_segmented']} artigos disponíveis")
        
        # Inicializar serviços
        ai_service = AIService()
        logger = setup_logger("boletins_from_cache")
        
        # Inicializar agents
        selection_agent = SelectionAgent()
        reading_agent = ReadingAgent(ai_service, logger)
        bulletin_agent = BulletinAgent(ai_service, logger)
        
        start_time = time.time()
        
        # FASE 1: Seleção inteligente de artigos (SEM leitura ainda)
        print("\n🎯 Selecionando artigos mais relevantes...")
        selection_results = selection_agent.select_top_articles(cache_data['segmented_data'])
        
        # Mostrar resumo da seleção
        print(selection_agent.get_selection_summary(selection_results))
        
        # FASE 2: Leitura completa APENAS dos artigos selecionados
        print("\n📖 Lendo conteúdo completo dos artigos selecionados...")
        
        # Preparar artigos selecionados para leitura completa
        articles_for_reading = []
        for category, selection_result in selection_results.items():
            for article in selection_result.selected_articles:
                if article.url:  # Só incluir se tiver URL válida
                    articles_for_reading.append({
                        'url': article.url,
                        'title': article.title,
                        'category': category,
                        'source': 'cache'
                    })
        
        print(f"📄 {len(articles_for_reading)} artigos com URLs válidas")
        
        reading_result = None
        if articles_for_reading:
            reading_result = reading_agent.read_articles_completely(articles_for_reading)
            print(f"✅ {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos lidos")
        else:
            print("⚠️ Nenhum artigo com URL válida encontrado")
        
        # FASE 3: Geração de boletins
        print("\n📋 Gerando boletins...")
        
        # Preparar dados para boletim (usar artigos selecionados)
        bulletin_items = []
        for category, selection_result in selection_results.items():
            for article in selection_result.selected_articles:
                
                bulletin_items.append({
                    'title': article.title,
                    'content': article.content_preview,
                    'url': article.url,
                    'category': category,
                    'sentiment': 'neutral',
                    'keywords': [],
                    'relevance': article.relevance_score,
                    'source': 'Cache'
                })
        
        # Preparar dados dos artigos lidos
        read_articles_info = []
        if reading_result and reading_result.articles:
            for article in reading_result.articles:
                # Encontrar categoria do artigo
                article_category = 'outras_categorias'
                for category, selection_result in selection_results.items():
                    for selected_article in selection_result.selected_articles:
                        if selected_article.title == article.title:
                            article_category = category
                            break
                
                read_articles_info.append({
                    'title': article.title,
                    'url': article.url,
                    'content': article.full_content,
                    'summary': article.summary,
                    'category': article_category
                })
        
        # Gerar boletim
        bulletin_result = bulletin_agent.generate_bulletin(bulletin_items, read_articles_info)
        
        print(f"✅ Boletim gerado com sucesso!")
        print(f"📊 {bulletin_result.segments_processed} segmentos processados")
        
        # Salvar resultado
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"outputs/boletins_cache_{timestamp}.json"
        os.makedirs("outputs", exist_ok=True)
        
        result_data = {
            'timestamp': timestamp,
            'cache_timestamp': cache_data['timestamp'],
            'metadata': {
                'total_time': time.time() - start_time,
                'articles_read': reading_result.successful_reads if reading_result else 0,
                'segments_created': bulletin_result.segments_processed,
                'items_processed': bulletin_result.items_processed
            },
            'bulletin': {
                'executive_summary': bulletin_result.bulletin.executive_summary,
                'segments': bulletin_result.bulletin.segments,
                'highlights': bulletin_result.bulletin.highlights
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
        total_time = time.time() - start_time
        print(f"\n🎉 Boletins gerados com sucesso!")
        print(f"📁 Resultado salvo em: {output_file}")
        print(f"⏱️ Tempo total: {total_time:.2f}s")
        print(f"📊 Cache usado: {cache_data['timestamp']}")
        
        return output_file
    
    def list_caches(self):
        """Lista caches disponíveis"""
        cache_files = []
        for file in os.listdir(self.cache_dir):
            if file.startswith("smart_cache_") and file.endswith(".json"):
                cache_files.append(file)
        
        cache_files.sort(reverse=True)
        
        print("📂 Caches disponíveis:")
        if cache_files:
            for i, cache_file in enumerate(cache_files[:5]):
                print(f"  {i+1}. {cache_file}")
        else:
            print("  Nenhum cache encontrado")

def main():
    """Função principal"""
    cache_manager = SmartCacheManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "cache":
            cache_manager.create_cache()
        elif command == "boletins":
            cache_manager.generate_boletins_from_cache()
        elif command == "list":
            cache_manager.list_caches()
        else:
            print("❌ Comando inválido!")
            print_help()
    else:
        print_help()

def print_help():
    """Mostra ajuda"""
    print("🚀 Sistema de Cache Inteligente - Boletins_gmail")
    print("=" * 60)
    print()
    print("Comandos disponíveis:")
    print()
    print("1. Criar cache (coleta + segmentação):")
    print("   python smart_cache.py cache")
    print()
    print("2. Gerar boletins do cache:")
    print("   python smart_cache.py boletins")
    print()
    print("3. Listar caches disponíveis:")
    print("   python smart_cache.py list")
    print()
    print("💡 Dica: Crie o cache uma vez e gere quantos boletins quiser!")

if __name__ == "__main__":
    main()
