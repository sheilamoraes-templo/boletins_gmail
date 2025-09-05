#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline Completo - Boletins_gmail
=================================

Executa o pipeline completo: Coleta → Segmentação → Leitura → Boletim
"""

import os
import sys
import json
import logging
import time
from datetime import datetime
from typing import Dict, List, Any

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent, CollectionResult
from agents.segmentation_agent import SegmentationAgent, SegmentationResult
from agents.reading_agent import ReadingAgent, ReadingResult
from agents.bulletin_agent import BulletinAgent, BulletinResult
from utils.logger import setup_logger

class CompletePipeline:
    """Pipeline completo de processamento de newsletters."""
    
    def __init__(self):
        self.logger = setup_logger("complete_pipeline")
        self.output_dir = "outputs"
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Inicializar serviços
        self.gmail_service = GmailService()
        self.ai_service = AIService()
        
        # Inicializar agents
        self.collection_agent = CollectionAgent(self.gmail_service, self.ai_service, self.logger)
        self.segmentation_agent = SegmentationAgent(self.ai_service, self.logger)
        self.reading_agent = ReadingAgent(self.ai_service, self.logger)
        self.bulletin_agent = BulletinAgent(self.ai_service, self.logger)
        
        self.logger.info("🚀 Pipeline completo inicializado")
    
    def run_complete_pipeline(self) -> Dict[str, Any]:
        """Executa o pipeline completo."""
        start_time = time.time()
        self.logger.info("🚀 Iniciando pipeline completo...")
        
        pipeline_results = {
            "start_time": datetime.now().isoformat(),
            "phases": {},
            "errors": [],
            "success": False
        }
        
        try:
            # FASE 1: COLETA
            self.logger.info("📧 FASE 1: Coleta de newsletters...")
            collection_start = time.time()
            
            collection_result = self.collection_agent.collect_all_newsletters()
            collection_time = time.time() - collection_start
            
            pipeline_results["phases"]["collection"] = {
                "success": True,
                "processing_time": collection_time,
                "newsletters_collected": len(collection_result.relevant_newsletters),
                "total_emails_processed": collection_result.total_emails_processed,
                "success_rate": collection_result.success_rate
            }
            
            self.logger.info(f"✅ Coleta concluída: {len(collection_result.relevant_newsletters)} newsletters em {collection_time:.2f}s")
            
            if not collection_result.relevant_newsletters:
                pipeline_results["errors"].append("Nenhuma newsletter coletada")
                return pipeline_results
            
            # FASE 2: SEGMENTAÇÃO
            self.logger.info("🧠 FASE 2: Segmentação de conteúdo...")
            segmentation_start = time.time()
            
            # Preparar artigos para segmentação
            articles_for_segmentation = self._prepare_articles_for_segmentation(collection_result)
            
            if not articles_for_segmentation:
                pipeline_results["errors"].append("Nenhum artigo preparado para segmentação")
                return pipeline_results
            
            # Segmentar com IA
            segmentation_result = self.segmentation_agent.segment_content_intelligently(articles_for_segmentation)
            segmentation_time = time.time() - segmentation_start
            
            pipeline_results["phases"]["segmentation"] = {
                "success": True,
                "processing_time": segmentation_time,
                "articles_processed": len(articles_for_segmentation),
                "categories_found": len(segmentation_result),
                "items_per_category": {cat: len(items) for cat, items in segmentation_result.items()}
            }
            
            self.logger.info(f"✅ Segmentação concluída: {len(articles_for_segmentation)} artigos em {segmentation_time:.2f}s")
            
            # FASE 3: LEITURA
            self.logger.info("📖 FASE 3: Leitura de artigos selecionados...")
            reading_start = time.time()
            
            # Selecionar artigos para leitura (top por categoria)
            articles_for_reading = self._select_articles_for_reading(segmentation_result)
            
            if articles_for_reading:
                reading_result = self.reading_agent.read_articles_completely(articles_for_reading)
                reading_time = time.time() - reading_start
                
                pipeline_results["phases"]["reading"] = {
                    "success": True,
                    "processing_time": reading_time,
                    "articles_attempted": reading_result.total_articles_processed,
                    "articles_successful": reading_result.successful_reads,
                    "success_rate": reading_result.successful_reads / max(reading_result.total_articles_processed, 1)
                }
                
                self.logger.info(f"✅ Leitura concluída: {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos em {reading_time:.2f}s")
            else:
                pipeline_results["phases"]["reading"] = {
                    "success": False,
                    "processing_time": 0,
                    "error": "Nenhum artigo selecionado para leitura"
                }
                self.logger.warning("⚠️ Nenhum artigo selecionado para leitura")
            
            # FASE 4: GERAÇÃO DE BOLETIM
            self.logger.info("📋 FASE 4: Geração de boletim...")
            bulletin_start = time.time()
            
            # Preparar dados para boletim
            bulletin_items = self._prepare_bulletin_items(segmentation_result)
            
            if bulletin_items:
                bulletin_result = self.bulletin_agent.generate_bulletin(bulletin_items)
                bulletin_time = time.time() - bulletin_start
                
                pipeline_results["phases"]["bulletin"] = {
                    "success": bulletin_result.success,
                    "processing_time": bulletin_time,
                    "segments_processed": bulletin_result.segments_processed,
                    "items_processed": bulletin_result.items_processed
                }
                
                if bulletin_result.success:
                    self.logger.info(f"✅ Boletim gerado com sucesso em {bulletin_time:.2f}s")
                    pipeline_results["bulletin"] = {
                        "executive_summary": bulletin_result.bulletin.executive_summary,
                        "segments": bulletin_result.bulletin.segments,
                        "highlights": bulletin_result.bulletin.highlights,
                        "total_items": bulletin_result.bulletin.total_items
                    }
                else:
                    pipeline_results["errors"].extend(bulletin_result.errors)
                    self.logger.error("❌ Erro na geração do boletim")
            else:
                pipeline_results["phases"]["bulletin"] = {
                    "success": False,
                    "processing_time": 0,
                    "error": "Nenhum item preparado para boletim"
                }
                self.logger.warning("⚠️ Nenhum item preparado para boletim")
            
            # Calcular tempo total
            total_time = time.time() - start_time
            pipeline_results["total_processing_time"] = total_time
            pipeline_results["end_time"] = datetime.now().isoformat()
            pipeline_results["success"] = True
            
            self.logger.info(f"🎉 Pipeline completo concluído em {total_time:.2f}s")
            
            # Salvar resultados
            self._save_pipeline_results(pipeline_results)
            
            return pipeline_results
            
        except Exception as e:
            error_msg = f"Erro no pipeline: {str(e)}"
            self.logger.exception(error_msg)
            pipeline_results["errors"].append(error_msg)
            pipeline_results["total_processing_time"] = time.time() - start_time
            pipeline_results["end_time"] = datetime.now().isoformat()
            return pipeline_results
    
    def _prepare_articles_for_segmentation(self, collection_result: CollectionResult) -> List[Dict[str, Any]]:
        """Prepara artigos para segmentação."""
        articles = []
        
        for newsletter in collection_result.relevant_newsletters:
            if newsletter.extracted_articles:
                for article in newsletter.extracted_articles:
                    articles.append({
                        "id": f"{newsletter.id}_{article.get('url', '')}",
                        "title": article.get('title', ''),
                        "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                        "source": newsletter.sender,
                        "date": newsletter.date.isoformat(),
                        "url": article.get('url', ''),
                        "domain": article.get('domain', '')
                    })
        
        return articles
    
    def _select_articles_for_reading(self, segmentation_result: Dict[str, List]) -> List[Dict[str, str]]:
        """Seleciona artigos para leitura (top por categoria)."""
        articles_for_reading = []
        
        for category, items in segmentation_result.items():
            # Pegar top 3 artigos por categoria (maior confiança)
            sorted_items = sorted(items, key=lambda x: x.confidence_score, reverse=True)
            top_items = sorted_items[:3]
            
            for item in top_items:
                # Extrair URL do conteúdo se disponível
                content = item.content or ''
                url = ''
                if 'http' in content:
                    import re
                    url_match = re.search(r'https?://[^\s]+', content)
                    if url_match:
                        url = url_match.group(0)
                
                if url and self._is_valid_reading_url(url):
                    articles_for_reading.append({
                        'url': url,
                        'title': item.title,
                        'category': category,
                        'confidence': item.confidence_score
                    })
        
        return articles_for_reading
    
    def _is_valid_reading_url(self, url: str) -> bool:
        """Verifica se URL é válida para leitura."""
        skip_patterns = [
            'unsubscribe', 'subscribe', 'tracking', 'pixel',
            'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
            'youtube.com', 'tiktok.com', 'snapchat.com',
            'mailto:', 'tel:', 'javascript:', 'data:',
            '.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx',
            '.mp4', '.mp3', '.avi', '.mov', '.wav'
        ]
        
        url_lower = url.lower()
        return not any(pattern in url_lower for pattern in skip_patterns)
    
    def _prepare_bulletin_items(self, segmentation_result: Dict[str, List]) -> List[Dict[str, Any]]:
        """Prepara itens para geração de boletim."""
        bulletin_items = []
        
        for category, items in segmentation_result.items():
            for item in items:
                # Extrair URL do conteúdo se disponível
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
                    'confidence': item.confidence_score
                })
        
        return bulletin_items
    
    def _save_pipeline_results(self, results: Dict[str, Any]):
        """Salva resultados do pipeline."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Salvar JSON completo
        json_file = os.path.join(self.output_dir, f"pipeline_completo_{timestamp}.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"💾 Resultados salvos em: {json_file}")
        
        # Gerar relatório HTML se boletim foi gerado
        if results.get("bulletin"):
            html_file = os.path.join(self.output_dir, f"boletim_{timestamp}.html")
            self._generate_bulletin_html(results["bulletin"], html_file)
            self.logger.info(f"🌐 Boletim HTML: {html_file}")
    
    def _generate_bulletin_html(self, bulletin_data: Dict[str, Any], output_file: str):
        """Gera HTML do boletim."""
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Boletim Inteligente</title>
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
        .executive-summary {{
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 1px solid #eee;
        }}
        .segment {{
            padding: 30px;
            border-bottom: 1px solid #eee;
        }}
        .segment:last-child {{
            border-bottom: none;
        }}
        .segment-title {{
            color: #333;
            font-size: 1.8em;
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
        .item-content {{
            color: #666;
            margin-bottom: 8px;
        }}
        .item-url {{
            color: #667eea;
            text-decoration: none;
            font-size: 0.9em;
        }}
        .highlights {{
            background: #e8f4fd;
            border: 1px solid #bee5eb;
            border-radius: 6px;
            padding: 20px;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Boletim Inteligente Gerado por IA</p>
        </div>
        
        <div class="executive-summary">
            <h2>📊 Resumo Executivo</h2>
            <p>{bulletin_data.get('executive_summary', 'Resumo não disponível')}</p>
        </div>
        
        {self._generate_segments_html(bulletin_data.get('segments', {}))}
        
        {self._generate_highlights_html(bulletin_data.get('highlights', []))}
        
        <div style="text-align: center; padding: 20px; color: #666;">
            Boletim gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}
        </div>
    </div>
</body>
</html>
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _generate_segments_html(self, segments: Dict[str, Any]) -> str:
        """Gera HTML dos segmentos."""
        html = ""
        
        for segment_name, segment_data in segments.items():
            html += f"""
            <div class="segment">
                <h2 class="segment-title">{segment_name.replace('_', ' ').title()}</h2>
                <p><strong>Resumo Executivo:</strong> {segment_data.get('executive_summary', '')}</p>
                <p><strong>Resumo Semanal:</strong> {segment_data.get('weekly_summary', '')}</p>
                
                <h3>📝 Itens Destacados:</h3>
            """
            
            for item in segment_data.get('items', []):
                html += f"""
                <div class="item">
                    <div class="item-title">{item.get('title', '')}</div>
                    <div class="item-content">{item.get('insight', '')}</div>
                    <div class="item-content"><strong>Por que importa:</strong> {item.get('why_it_matters', '')}</div>
                    {f'<a href="{item.get("link", "")}" target="_blank" class="item-url">{item.get("link", "")}</a>' if item.get('link') else ''}
                </div>
                """
            
            html += "</div>"
        
        return html
    
    def _generate_highlights_html(self, highlights: List[str]) -> str:
        """Gera HTML dos highlights."""
        if not highlights:
            return ""
        
        html = '<div class="highlights"><h3>🌟 Destaques</h3><ul>'
        for highlight in highlights:
            html += f'<li>{highlight}</li>'
        html += '</ul></div>'
        
        return html

def main():
    """Função principal."""
    print("🚀 Boletins_gmail - Pipeline Completo")
    print("=" * 50)
    
    try:
        # Criar e executar pipeline
        pipeline = CompletePipeline()
        results = pipeline.run_complete_pipeline()
        
        # Mostrar resumo
        print("\n📊 RESUMO DO PIPELINE:")
        print("=" * 30)
        
        if results["success"]:
            print("✅ Pipeline executado com sucesso!")
            print(f"⏱️ Tempo total: {results['total_processing_time']:.2f}s")
            
            for phase_name, phase_data in results["phases"].items():
                if phase_data.get("success"):
                    print(f"✅ {phase_name.title()}: {phase_data.get('processing_time', 0):.2f}s")
                else:
                    print(f"❌ {phase_name.title()}: {phase_data.get('error', 'Erro desconhecido')}")
            
            if results.get("bulletin"):
                print(f"\n📋 Boletim gerado:")
                print(f"  📄 Segmentos: {len(results['bulletin']['segments'])}")
                print(f"  📝 Total de itens: {results['bulletin']['total_items']}")
                print(f"  🌟 Highlights: {len(results['bulletin']['highlights'])}")
        else:
            print("❌ Pipeline falhou")
            for error in results["errors"]:
                print(f"  - {error}")
        
        return results["success"]
        
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
