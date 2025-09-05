#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Cache Inteligente - Boletins_gmail
Salva checkpoints após coleta e segmentação para evitar reprocessamento
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Any

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API_KEY', '')
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.collection_agent import CollectionAgent, CollectionResult
from agents.segmentation_agent import SegmentationAgent, SegmentationResult
from agents.reading_agent import ReadingAgent, ReadingResult
from agents.bulletin_agent import BulletinAgent, BulletinResult
from services.gmail_service import GmailService
from services.ai_service import AIService
from utils.logger import setup_logger

class CacheManager:
    """Gerencia cache de dados do pipeline"""
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.logger = setup_logger("cache_manager")
    
    def save_collection_segmentation_cache(self, collection_result: CollectionResult, 
                                         segmentation_result: Dict[str, List], 
                                         metadata: Dict[str, Any]) -> str:
        """Salva cache após coleta e segmentação"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        cache_file = os.path.join(self.cache_dir, f"collection_segmentation_{timestamp}.json")
        
        # Preparar dados para serialização
        cache_data = {
            'timestamp': timestamp,
            'metadata': metadata,
            'collection_result': {
                'total_newsletters_processed': collection_result.total_newsletters_processed,
                'processing_time': collection_result.processing_time,
                'success': collection_result.success,
                'errors': collection_result.errors,
                'relevant_newsletters': []
            },
            'segmentation_result': {},
            'articles_count': 0
        }
        
        # Serializar newsletters
        for newsletter in collection_result.relevant_newsletters:
            newsletter_data = {
                'subject': newsletter.subject,
                'sender': newsletter.sender,
                'date': newsletter.date.isoformat() if newsletter.date else None,
                'extracted_articles': [
                    {
                        'title': article.get('title', ''),
                        'url': article.get('url', ''),
                        'content': article.get('content', ''),
                        'source': newsletter.sender
                    }
                    for article in newsletter.extracted_articles
                ]
            }
            cache_data['collection_result']['relevant_newsletters'].append(newsletter_data)
        
        # Serializar segmentação
        total_articles = 0
        for category, articles_list in segmentation_result.items():
            articles_data = []
            for article in articles_list:
                if hasattr(article, 'title'):
                    articles_data.append({
                        'title': article.title,
                        'content': getattr(article, 'content', ''),
                        'category': category,
                        'confidence_score': getattr(article, 'confidence_score', 0.0),
                        'keywords': getattr(article, 'keywords', []),
                        'sentiment': getattr(article, 'sentiment', 'neutral'),
                        'relevance_score': getattr(article, 'relevance_score', 0.0)
                    })
                else:
                    articles_data.append({
                        'title': str(article),
                        'content': '',
                        'category': category,
                        'confidence_score': 0.0,
                        'keywords': [],
                        'sentiment': 'neutral',
                        'relevance_score': 0.0
                    })
                total_articles += 1
            
            cache_data['segmentation_result'][category] = articles_data
        
        cache_data['articles_count'] = total_articles
        
        # Salvar cache
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2, default=str)
        
        # Criar arquivo de referência
        reference_file = os.path.join(self.cache_dir, "latest_collection_segmentation.json")
        with open(reference_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2, default=str)
        
        self.logger.info(f"💾 Cache salvo: {cache_file}")
        self.logger.info(f"📄 {total_articles} artigos segmentados em {len(segmentation_result)} categorias")
        
        return cache_file
    
    def load_latest_cache(self) -> Dict[str, Any]:
        """Carrega o cache mais recente"""
        reference_file = os.path.join(self.cache_dir, "latest_collection_segmentation.json")
        
        if not os.path.exists(reference_file):
            raise FileNotFoundError("Nenhum cache encontrado. Execute primeiro a coleta e segmentação.")
        
        with open(reference_file, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
        
        self.logger.info(f"📂 Cache carregado: {cache_data['timestamp']}")
        self.logger.info(f"📄 {cache_data['articles_count']} artigos disponíveis")
        
        return cache_data
    
    def list_available_caches(self) -> List[str]:
        """Lista todos os caches disponíveis"""
        cache_files = []
        for file in os.listdir(self.cache_dir):
            if file.startswith("collection_segmentation_") and file.endswith(".json"):
                cache_files.append(file)
        
        return sorted(cache_files, reverse=True)  # Mais recente primeiro

def run_collection_segmentation_only():
    """Executa apenas coleta e segmentação, salvando cache"""
    print("🚀 Boletins_gmail - Coleta e Segmentação com Cache")
    print("=" * 60)
    
    # Inicializar serviços
    gmail_service = GmailService()
    ai_service = AIService()
    logger = setup_logger("collection_segmentation")
    
    # Inicializar agents
    collection_agent = CollectionAgent(gmail_service, ai_service, logger)
    segmentation_agent = SegmentationAgent(ai_service, logger)
    cache_manager = CacheManager()
    
    print("✅ Serviços inicializados")
    
    # FASE 1: Coleta
    print("\n📧 FASE 1: Coleta de newsletters...")
    start_time = time.time()
    
    collection_result = collection_agent.collect_all_newsletters()
    collection_time = time.time() - start_time
    
    print(f"✅ Coleta concluída em {collection_time:.2f}s")
    print(f"📧 {len(collection_result.relevant_newsletters)} newsletters coletadas")
    
    if not collection_result.relevant_newsletters:
        print("❌ Nenhuma newsletter encontrada!")
        return None
    
    # Extrair todos os artigos
    all_articles = []
    for newsletter in collection_result.relevant_newsletters:
        if newsletter.extracted_articles:
            all_articles.extend(newsletter.extracted_articles)
    
    print(f"📄 {len(all_articles)} artigos extraídos")
    
    # FASE 2: Segmentação
    print(f"\n🧠 FASE 2: Segmentação de {len(all_articles)} artigos...")
    segmentation_start = time.time()
    
    segmentation_result = segmentation_agent.segment_content_intelligently(all_articles)
    segmentation_time = time.time() - segmentation_start
    
    print(f"✅ Segmentação concluída em {segmentation_time:.2f}s")
    
    # Contar total segmentado
    total_segmented = sum(len(articles_list) for articles_list in segmentation_result.values())
    print(f"📊 {total_segmented} artigos segmentados")
    
    for category, articles_list in segmentation_result.items():
        print(f"  📂 {category}: {len(articles_list)} artigos")
    
    # SALVAR CACHE
    print(f"\n💾 Salvando cache...")
    metadata = {
        'collection_time': collection_time,
        'segmentation_time': segmentation_time,
        'total_newsletters': len(collection_result.relevant_newsletters),
        'total_articles_extracted': len(all_articles),
        'total_articles_segmented': total_segmented,
        'categories': list(segmentation_result.keys())
    }
    
    cache_file = cache_manager.save_collection_segmentation_cache(
        collection_result, segmentation_result, metadata
    )
    
    print(f"\n🎉 Cache criado com sucesso!")
    print(f"📁 Arquivo: {cache_file}")
    print(f"⏱️ Tempo total: {time.time() - start_time:.2f}s")
    print(f"\n🚀 Agora você pode executar: python pipeline_boletins_from_cache.py")

def run_boletins_from_cache():
    """Executa apenas leitura e geração de boletins usando cache"""
    print("🚀 Boletins_gmail - Boletins a partir do Cache")
    print("=" * 60)
    
    # Inicializar serviços
    ai_service = AIService()
    logger = setup_logger("boletins_from_cache")
    cache_manager = CacheManager()
    
    # Carregar cache
    print("📂 Carregando cache...")
    try:
        cache_data = cache_manager.load_latest_cache()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        print("Execute primeiro: python pipeline_cache.py")
        return
    
    # Inicializar agents
    reading_agent = ReadingAgent(ai_service, logger)
    bulletin_agent = BulletinAgent(ai_service, logger)
    
    print("✅ Serviços inicializados")
    
    # Preparar dados para leitura
    print(f"\n📖 FASE 1: Leitura de artigos segmentados...")
    start_time = time.time()
    
    # Converter cache para formato esperado pelo reading_agent
    segmentation_dict = {}
    for category, articles_data in cache_data['segmentation_result'].items():
        articles_list = []
        for article_data in articles_data:
            # Criar objeto simples para o reading_agent
            article_obj = type('Article', (), {
                'title': article_data['title'],
                'url': '',  # Não temos URL no cache
                'content': article_data['content']
            })()
            articles_list.append(article_obj)
        segmentation_dict[category] = articles_list
    
    # FASE 2: Leitura
    # Preparar links para leitura (apenas URLs válidas)
    articles_for_reading = []
    for category, articles_data in cache_data['segmentation_result'].items():
        for article_data in articles_data:
            # Extrair URL do conteúdo se disponível
            content = article_data.get('content', '')
            url = ''
            if 'http' in content:
                import re
                url_match = re.search(r'https?://[^\s]+', content)
                if url_match:
                    url = url_match.group(0)
            
            if url:
                articles_for_reading.append({
                    'url': url,
                    'title': article_data['title'],
                    'category': category,
                    'source': 'cache'
                })
    
    print(f"📄 {len(articles_for_reading)} artigos com URLs válidas para leitura")
    
    reading_result = None
    if articles_for_reading:
        reading_result = reading_agent.read_articles_completely(articles_for_reading)
        reading_time = time.time() - start_time
        print(f"✅ Leitura concluída em {reading_time:.2f}s")
        print(f"📖 {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos lidos")
    else:
        reading_time = 0
        print("⚠️ Nenhum artigo com URL válida encontrado para leitura")
    
    # FASE 3: Geração de boletins
    print(f"\n📰 FASE 3: Geração de boletins...")
    bulletin_start = time.time()
    
    # Preparar dados para bulletin_agent
    bulletin_items = []
    for category, articles_data in cache_data['segmentation_result'].items():
        for article_data in articles_data:
            # Extrair URL do conteúdo se disponível
            content = article_data.get('content', '')
            url = ''
            if 'http' in content:
                import re
                url_match = re.search(r'https?://[^\s]+', content)
                if url_match:
                    url = url_match.group(0)
            
            bulletin_items.append({
                'title': article_data['title'],
                'content': content.replace(url, '').strip() if url else content,
                'url': url,
                'category': category,
                'sentiment': article_data.get('sentiment', 'neutral'),
                'keywords': article_data.get('keywords', []),
                'relevance': article_data.get('relevance_score', 0.0),
                'source': 'Cache'
            })
    
    # Preparar dados dos artigos lidos
    read_articles_info = []
    if reading_result and reading_result.articles:
        for article in reading_result.articles:
            # Encontrar categoria do artigo
            article_category = 'outras_categorias'
            for category, articles_data in cache_data['segmentation_result'].items():
                for article_data in articles_data:
                    if article_data['title'] == article.title:
                        article_category = category
                        break
            
            read_articles_info.append({
                'title': article.title,
                'url': article.url,
                'content': article.full_content,
                'summary': article.summary,
                'category': article_category
            })
    
    bulletin_result = bulletin_agent.generate_bulletin(bulletin_items, read_articles_info)
    bulletin_time = time.time() - bulletin_start
    
    print(f"✅ Boletim gerado em {bulletin_time:.2f}s")
    print(f"📰 {len(bulletin_result.bulletin.segments)} segmentos criados")
    
    # Salvar resultado final
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"outputs/pipeline_completo_{timestamp}.json"
    
    # Preparar dados para serialização
    pipeline_data = {
        'timestamp': timestamp,
        'metadata': {
            'cache_timestamp': cache_data['timestamp'],
            'reading_time': reading_time,
            'bulletin_time': bulletin_time,
            'total_time': time.time() - start_time,
            'articles_read': reading_result.successful_reads,
            'segments_created': len(bulletin_result.bulletin.segments)
        },
        'segments': cache_data['segmentation_result'],
        'bulletin': {
            'executive_summary': bulletin_result.bulletin.executive_summary,
            'segments': bulletin_result.bulletin.segments,
            'highlights': bulletin_result.bulletin.highlights,
            'metadata': bulletin_result.bulletin.metadata
        }
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(pipeline_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n🎉 Pipeline de boletins concluído!")
    print(f"📁 Resultado salvo em: {output_file}")
    print(f"⏱️ Tempo total: {time.time() - start_time:.2f}s")
    print(f"📊 Cache usado: {cache_data['timestamp']}")

def main():
    """Função principal"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "cache":
            run_collection_segmentation_only()
        elif sys.argv[1] == "boletins":
            run_boletins_from_cache()
        else:
            print("Uso: python pipeline_cache.py [cache|boletins]")
    else:
        print("🚀 Boletins_gmail - Sistema de Cache")
        print("=" * 40)
        print("1. Criar cache (coleta + segmentação):")
        print("   python pipeline_cache.py cache")
        print()
        print("2. Gerar boletins do cache:")
        print("   python pipeline_cache.py boletins")
        print()
        print("3. Ver caches disponíveis:")
        cache_manager = CacheManager()
        caches = cache_manager.list_available_caches()
        if caches:
            print("   Caches disponíveis:")
            for cache in caches[:5]:  # Mostrar apenas os 5 mais recentes
                print(f"   - {cache}")
        else:
            print("   Nenhum cache encontrado")

if __name__ == "__main__":
    main()
