#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Cache Otimizado - Boletins_gmail
===========================================

ARQUITETURA OTIMIZADA:
1. Coleta + Primeira Segmentação (rápida)
2. Seleção Inteligente (IA + filtros) - SEM leitura
3. Leitura Completa (apenas dos selecionados)
4. Geração de Boletins

BENEFÍCIOS:
- 10x mais rápido
- Lê apenas artigos relevantes
- Economiza recursos e tempo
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
from utils.link_filter import LinkFilter
from utils.pipeline_reporter import PipelineReporter

class OptimizedCacheManager:
    """Gerenciador de cache otimizado com arquitetura eficiente"""
    
    def __init__(self):
        """Inicializa o gerenciador otimizado"""
        self.cache_dir = "cache"
        self.output_dir = "outputs"
        
        # Criar diretórios se não existirem
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Inicializar serviços
        self.gmail_service = GmailService()
        self.ai_service = AIService()
        self.logger = setup_logger("optimized_cache")
        
        # Inicializar agents e filtros
        self.collection_agent = CollectionAgent(self.gmail_service, self.ai_service, self.logger)
        self.segmentation_agent = SegmentationAgent(self.ai_service, self.logger)
        self.selection_agent = SelectionAgent()
        self.link_filter = LinkFilter()
        self.pipeline_reporter = PipelineReporter()
        self.reading_agent = None  # Será inicializado quando necessário
        self.bulletin_agent = None  # Será inicializado quando necessário
    
    def create_optimized_cache(self):
        """
        FASE 1: Criar cache otimizado (coleta + segmentação + seleção)
        SEM leitura completa dos artigos
        """
        print("🚀 Criando cache otimizado...")
        print("=" * 50)
        
        start_time = time.time()
        
        # Iniciar rastreamento do pipeline
        self.pipeline_reporter.start_pipeline_tracking()
        
        # FASE 1: Coleta de emails
        print("\n📧 Coletando emails do Gmail...")
        collection_result = self.collection_agent.collect_all_newsletters()
        
        if collection_result.errors:
            print(f"❌ Erros na coleta: {collection_result.errors}")
            return False
        
        print(f"✅ {collection_result.total_emails_processed} emails coletados")
        print(f"📄 {len(collection_result.relevant_newsletters)} newsletters relevantes")
        
        # Extrair artigos das newsletters
        all_articles = []
        for newsletter in collection_result.relevant_newsletters:
            if newsletter.extracted_articles:
                all_articles.extend(newsletter.extracted_articles)
        
        print(f"📄 {len(all_articles)} artigos extraídos")
        
        # Rastrear etapa de coleta
        self.pipeline_reporter.track_stage('coleta', {
            'total_emails': collection_result.total_emails_processed,
            'newsletters_relevantes': len(collection_result.relevant_newsletters),
            'artigos_extraidos': len(all_articles)
        })
        
        # FASE 1.5: Filtrar links não legíveis
        print("\n🔍 Filtrando links não legíveis...")
        filtered_articles = self.link_filter.filter_links(all_articles)
        
        # Mostrar estatísticas do filtro
        filter_stats = self.link_filter.get_filter_stats(len(all_articles), len(filtered_articles))
        print(f"✅ {filter_stats['filtered_count']} artigos legíveis ({filter_stats['efficiency']})")
        
        # Rastrear etapa de filtro
        self.pipeline_reporter.track_stage('filtro', {
            'artigos_originais': len(all_articles),
            'artigos_filtrados': len(filtered_articles),
            'links_removidos': len(all_articles) - len(filtered_articles),
            'taxa_filtro': filter_stats['filter_rate']
        })
        
        # FASE 2: Segmentação por categoria
        print("\n🧠 Segmentando artigos por categoria...")
        segmentation_result = self.segmentation_agent.segment_content_intelligently(filtered_articles)
        
        if 'error' in segmentation_result:
            print(f"❌ Erro na segmentação: {segmentation_result['error']}")
            return False
        
        print(f"✅ {len(segmentation_result)} categorias criadas")
        
        # Calcular total de artigos segmentados
        total_segmented = sum(len(articles) for articles in segmentation_result.values())
        print(f"📊 {total_segmented} artigos segmentados")
        
        # Rastrear etapa de segmentação
        self.pipeline_reporter.track_stage('segmentacao', {
            'artigos_segmentados': total_segmented,
            'categorias_criadas': len(segmentation_result),
            'dados_segmentados': segmentation_result
        })
        
        # FASE 3: Seleção inteligente (SEM leitura)
        print("\n🎯 Selecionando artigos mais relevantes...")
        selection_results = self.selection_agent.select_top_articles(segmentation_result)
        
        # Mostrar resumo da seleção
        print(self.selection_agent.get_selection_summary(selection_results))
        
        # Rastrear etapa de seleção
        self.pipeline_reporter.track_stage('selecao', {
            'artigos_selecionados': sum(len(result.selected_articles) for result in selection_results.values()),
            'categorias_com_selecao': len(selection_results),
            'resultados_selecao': selection_results
        })
        
        # Preparar dados para cache otimizado
        cache_data = {
            'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
            'metadata': {
                'total_emails': collection_result.total_emails_processed,
                'total_articles': len(all_articles),
                'filtered_articles': len(filtered_articles),
                'total_segmented': total_segmented,
                'total_selected': sum(len(result.selected_articles) for result in selection_results.values()),
                'architecture': 'optimized_with_filter',
                'filter_stats': filter_stats
            },
            'collection_result': {
                'total_emails': collection_result.total_emails_processed,
                'total_articles': len(all_articles),
                'processing_time': collection_result.processing_time
            },
            'segmented_data': {
                category: [
                    {
                        'id': article.id,
                        'title': article.title,
                        'content': article.content,
                        'category': article.category.value,
                        'confidence_score': article.confidence_score,
                        'subcategories': article.subcategories,
                        'keywords': article.keywords
                    }
                    for article in articles
                ]
                for category, articles in segmentation_result.items()
            },
            'selected_articles': {
                category: [
                    {
                        'title': article.title,
                        'url': article.url,
                        'content_preview': article.content_preview,
                        'relevance_score': article.relevance_score,
                        'content_score': article.content_score,
                        'category': article.category
                    }
                    for article in result.selected_articles
                ]
                for category, result in selection_results.items()
            }
        }
        
        # Salvar cache otimizado
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        cache_file = f"{self.cache_dir}/optimized_cache_{timestamp}.json"
        
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        
        total_time = time.time() - start_time
        
        # Finalizar rastreamento do pipeline
        self.pipeline_reporter.end_pipeline_tracking()
        
        # Gerar relatório visual
        print("\n📊 Gerando relatório visual...")
        report_file = self.pipeline_reporter.generate_visual_report(cache_file)
        
        print(f"\n🎉 Cache otimizado criado com sucesso!")
        print(f"📁 Arquivo: {cache_file}")
        print(f"📊 Relatório: {report_file}")
        print(f"⏱️ Tempo total: {total_time:.2f}s")
        print(f"📊 {cache_data['metadata']['total_selected']} artigos selecionados para leitura")
        print(f"🌐 Abra {report_file} no navegador para ver o relatório completo")
        
        return True
    
    def generate_boletins_from_optimized_cache(self, cache_file: str = None):
        """
        FASE 2: Gerar boletins do cache otimizado
        Lê conteúdo completo apenas dos artigos selecionados
        """
        if not cache_file:
            # Encontrar o cache mais recente
            cache_files = [f for f in os.listdir(self.cache_dir) if f.startswith('optimized_cache_')]
            if not cache_files:
                print("❌ Nenhum cache otimizado encontrado!")
                return False
            
            cache_file = f"{self.cache_dir}/{max(cache_files)}"
        
        print(f"🚀 Gerando boletins do cache otimizado...")
        print("=" * 50)
        print(f"📂 Cache: {cache_file}")
        
        # Carregar cache
        with open(cache_file, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
        
        print(f"📂 Cache carregado: {cache_data['timestamp']}")
        print(f"📄 {cache_data['metadata']['total_selected']} artigos selecionados")
        
        # Inicializar serviços
        ai_service = AIService()
        logger = setup_logger("boletins_from_optimized_cache")
        
        # Inicializar agents
        self.reading_agent = ReadingAgent(ai_service, logger)
        self.bulletin_agent = BulletinAgent(ai_service, logger)
        
        start_time = time.time()
        
        # FASE 1: Leitura completa APENAS dos artigos selecionados
        print("\n📖 Lendo conteúdo completo dos artigos selecionados...")
        
        # Preparar artigos para leitura completa
        articles_for_reading = []
        for category, articles in cache_data['selected_articles'].items():
            for article in articles:
                if article['url']:
                    articles_for_reading.append({
                        'url': article['url'],
                        'title': article['title'],
                        'category': category,
                        'source': 'optimized_cache'
                    })
        
        print(f"📄 {len(articles_for_reading)} artigos para leitura completa")
        
        reading_result = None
        if articles_for_reading:
            reading_result = self.reading_agent.read_articles_completely(articles_for_reading)
            print(f"✅ {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos lidos")
        else:
            print("⚠️ Nenhum artigo com URL válida encontrado")
        
        # FASE 2: Geração de boletins
        print("\n📋 Gerando boletins...")
        
        # Preparar dados para boletim
        bulletin_items = []
        for category, articles in cache_data['selected_articles'].items():
            for article in articles:
                bulletin_items.append({
                    'title': article['title'],
                    'content': article['content_preview'],
                    'url': article['url'],
                    'category': category,
                    'sentiment': 'neutral',
                    'keywords': [],
                    'relevance': article['relevance_score'],
                    'source': 'Optimized Cache'
                })
        
        # Preparar dados dos artigos lidos
        read_articles_info = []
        if reading_result and reading_result.articles:
            for article in reading_result.articles:
                # Encontrar categoria do artigo
                article_category = 'outras_categorias'
                for category, articles in cache_data['selected_articles'].items():
                    for selected_article in articles:
                        if selected_article['title'] == article.title:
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
        bulletin_result = self.bulletin_agent.generate_bulletin(bulletin_items, read_articles_info)
        
        print(f"✅ Boletim gerado com sucesso!")
        print(f"📊 {bulletin_result.segments_processed} segmentos processados")
        
        # Salvar resultado
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{self.output_dir}/boletins_optimized_{timestamp}.json"
        
        result_data = {
            'timestamp': timestamp,
            'cache_used': cache_data['timestamp'],
            'metadata': cache_data['metadata'],
            'reading_result': {
                'total_processed': reading_result.total_articles_processed if reading_result else 0,
                'successful_reads': reading_result.successful_reads if reading_result else 0,
                'processing_time': reading_result.processing_time if reading_result else 0
            },
            'bulletin_result': {
                'segments_processed': bulletin_result.segments_processed,
                'processing_time': bulletin_result.processing_time,
                'items_processed': bulletin_result.items_processed,
                'success': bulletin_result.success,
                'errors': bulletin_result.errors,
                'bulletin': {
                    'executive_summary': bulletin_result.bulletin.executive_summary if bulletin_result.bulletin else '',
                    'segments': bulletin_result.bulletin.segments if bulletin_result.bulletin else {},
                    'highlights': bulletin_result.bulletin.highlights if bulletin_result.bulletin else [],
                    'generated_date': bulletin_result.bulletin.generated_date.isoformat() if bulletin_result.bulletin and bulletin_result.bulletin.generated_date else '',
                    'total_items': bulletin_result.bulletin.total_items if bulletin_result.bulletin else 0
                }
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
        total_time = time.time() - start_time
        
        print(f"\n🎉 Boletins gerados com sucesso!")
        print(f"📁 Resultado salvo em: {output_file}")
        print(f"⏱️ Tempo total: {total_time:.2f}s")
        print(f"📊 Cache usado: {cache_data['timestamp']}")
        
        return True


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Sistema de Cache Otimizado - Boletins_gmail')
    parser.add_argument('command', choices=['cache', 'boletins'], 
                       help='Comando a executar: cache (criar) ou boletins (gerar)')
    parser.add_argument('--file', help='Arquivo de cache específico para boletins')
    
    args = parser.parse_args()
    
    cache_manager = OptimizedCacheManager()
    
    if args.command == 'cache':
        success = cache_manager.create_optimized_cache()
        if not success:
            sys.exit(1)
    
    elif args.command == 'boletins':
        success = cache_manager.generate_boletins_from_optimized_cache(args.file)
        if not success:
            sys.exit(1)


if __name__ == "__main__":
    main()
