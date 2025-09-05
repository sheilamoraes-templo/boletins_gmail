#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Teste de Boletim a partir de dados existentes
=============================================================

Script para testar melhorias no Bulletin Agent usando dados já segmentados
de execuções anteriores do pipeline completo.
"""

import os
import json
import glob
from datetime import datetime

from agents.bulletin_agent import BulletinAgent
from services.ai_service import AIService
from utils.logger import setup_logger

def setup_environment():
    """Configura variáveis de ambiente necessárias."""
    os.environ['OPENROUTER_API_KEY'] = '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'
    os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
    os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

def find_latest_pipeline_data():
    """Encontra o arquivo de dados do pipeline mais recente."""
    pattern = "outputs/pipeline_completo_*.json"
    files = glob.glob(pattern)
    
    if not files:
        print("❌ Nenhum arquivo de dados do pipeline encontrado!")
        return None
    
    # Ordenar por data de modificação (mais recente primeiro)
    latest_file = max(files, key=os.path.getmtime)
    print(f"📁 Usando dados de: {latest_file}")
    return latest_file

def load_pipeline_data(file_path):
    """Carrega dados do pipeline."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"📊 Dados carregados:")
        print(f"   • Total de artigos: {data.get('articles', 0)}")
        print(f"   • Segmentos: {len(data.get('segmented_data', {}))}")
        
        # Mostrar distribuição por segmento
        for category, items in data.get('segmented_data', {}).items():
            print(f"   • {category}: {len(items)} artigos")
        
        return data
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        return None

def prepare_bulletin_data(pipeline_data):
    """Prepara dados para o Bulletin Agent."""
    bulletin_items = []
    
    for category, items in pipeline_data.get('segmented_data', {}).items():
        for item in items:
            bulletin_items.append({
                'title': item.get('title', ''),
                'content': item.get('content', ''),
                'category': item.get('category', category),
                'url': '',
                'sentiment': item.get('sentiment', 'neutral'),
                'keywords': item.get('keywords', []),
                'relevance': item.get('relevance_score', 0.5)
            })
    
    print(f"📄 {len(bulletin_items)} itens preparados para boletim")
    return bulletin_items

def test_bulletin_generation(bulletin_items):
    """Testa a geração do boletim."""
    print("\n🤖 Inicializando Bulletin Agent...")
    
    # Inicializar serviços
    logger = setup_logger('test_bulletin')
    ai_service = AIService()  # Usa configurações padrão do ambiente
    bulletin_agent = BulletinAgent(ai_service, logger)
    
    print("📋 Gerando boletim...")
    start_time = datetime.now()
    
    # Gerar boletim
    result = bulletin_agent.generate_bulletin(bulletin_items)
    
    end_time = datetime.now()
    processing_time = (end_time - start_time).total_seconds()
    
    print(f"\n✅ Boletim gerado em {processing_time:.2f}s")
    print(f"📊 Sucesso: {result.success}")
    print(f"📊 Segmentos processados: {result.segments_processed}")
    print(f"📊 Itens processados: {result.items_processed}")
    
    if result.success:
        display_bulletin_preview(result.bulletin)
        save_bulletin_result(result)
    else:
        print(f"❌ Erros: {result.errors}")
    
    return result

def display_bulletin_preview(bulletin):
    """Exibe uma prévia do boletim gerado."""
    print("\n" + "="*60)
    print("📋 PRÉVIA DO BOLETIM GERADO")
    print("="*60)
    
    print("\n📌 RESUMO EXECUTIVO:")
    print("-" * 40)
    print(bulletin.executive_summary[:500])
    if len(bulletin.executive_summary) > 500:
        print("...")
    
    print(f"\n📊 SEGMENTOS DISPONÍVEIS: {len(bulletin.segments)}")
    for segment_name in bulletin.segments.keys():
        print(f"   • {segment_name}")
    
    # Mostrar exemplo de um segmento
    if bulletin.segments:
        first_segment = list(bulletin.segments.keys())[0]
        segment_data = bulletin.segments[first_segment]
        
        print(f"\n📰 EXEMPLO - SEGMENTO: {first_segment}")
        print("-" * 40)
        print("Resumo Executivo:")
        print(segment_data.get('executive_summary', 'N/A')[:200])
        print("\nResumo Semanal:")
        print(segment_data.get('weekly_summary', 'N/A')[:300])
        print("\nDestaques:")
        items = segment_data.get('items', [])
        for i, item in enumerate(items[:3], 1):
            print(f"  {i}. {item.get('title', 'N/A')}")
    
    print(f"\n🎯 DESTAQUES GERAIS: {len(bulletin.highlights)}")
    for i, highlight in enumerate(bulletin.highlights[:3], 1):
        print(f"  {i}. {highlight}")

def save_bulletin_result(result):
    """Salva o resultado do boletim para análise."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"outputs/test_bulletin_{timestamp}.json"
    
    # Converter para formato serializável
    bulletin_data = {
        "success": result.success,
        "processing_time": result.processing_time,
        "segments_processed": result.segments_processed,
        "items_processed": result.items_processed,
        "errors": result.errors,
        "bulletin": {
            "executive_summary": result.bulletin.executive_summary,
            "segments": result.bulletin.segments,
            "highlights": result.bulletin.highlights,
            "generated_date": result.bulletin.generated_date.isoformat(),
            "total_items": result.bulletin.total_items
        }
    }
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(bulletin_data, f, ensure_ascii=False, indent=2)
        print(f"\n💾 Resultado salvo em: {filename}")
    except Exception as e:
        print(f"❌ Erro ao salvar resultado: {e}")

def main():
    """Função principal."""
    print("🚀 Boletins_gmail - Teste de Boletim")
    print("="*50)
    
    # Configurar ambiente
    setup_environment()
    
    # Encontrar dados mais recentes
    data_file = find_latest_pipeline_data()
    if not data_file:
        return
    
    # Carregar dados
    pipeline_data = load_pipeline_data(data_file)
    if not pipeline_data:
        return
    
    # Preparar dados para boletim
    bulletin_items = prepare_bulletin_data(pipeline_data)
    if not bulletin_items:
        print("❌ Nenhum item preparado para boletim")
        return
    
    # Testar geração do boletim
    result = test_bulletin_generation(bulletin_items)
    
    print(f"\n🎉 Teste concluído!")
    print(f"📊 Status: {'✅ Sucesso' if result.success else '❌ Falhou'}")

if __name__ == "__main__":
    main()
