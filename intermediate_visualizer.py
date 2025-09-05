#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizador Intermediário - Boletins_gmail
==========================================

Visualizador que mostra os dados coletados ANTES da geração dos boletins.
Permite visualizar newsletters, artigos, links e estatísticas de coleta.
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import asdict

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent, NewsletterItem
from agents.segmentation_agent import SegmentationAgent
from utils.logger import setup_logger

class IntermediateVisualizer:
    """Visualizador intermediário para dados coletados."""
    
    def __init__(self):
        self.logger = setup_logger("intermediate_visualizer")
        self.output_dir = "outputs"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def collect_data_only(self) -> Dict[str, Any]:
        """Coleta apenas os dados sem processamento de IA."""
        self.logger.info("🔄 Iniciando coleta de dados...")
        
        try:
            # Configurar serviços
            gmail_service = GmailService()
            ai_service = AIService()
            
            # Criar Collection Agent
            collection_agent = CollectionAgent(gmail_service, ai_service, self.logger)
            
            # Coletar newsletters
            collection_result = collection_agent.collect_all_newsletters()
            
            # Preparar dados para visualização
            visualization_data = {
                "collection_stats": {
                    "total_emails_processed": collection_result.total_emails_processed,
                    "newsletters_collected": len(collection_result.relevant_newsletters),
                    "processing_time": collection_result.processing_time,
                    "success_rate": collection_result.success_rate,
                    "errors": collection_result.errors
                },
                "newsletters": [],
                "articles_summary": {
                    "total_articles": 0,
                    "articles_by_source": {},
                    "articles_by_date": {},
                    "domains": {},
                    "date_range": {}
                },
                "collection_timestamp": datetime.now().isoformat()
            }
            
            # Processar newsletters
            all_articles = []
            for newsletter in collection_result.relevant_newsletters:
                newsletter_data = {
                    "id": newsletter.id,
                    "subject": newsletter.subject,
                    "sender": newsletter.sender,
                    "date": newsletter.date.isoformat(),
                    "source": newsletter.source,
                    "relevance_score": newsletter.relevance_score,
                    "articles_count": len(newsletter.extracted_articles or []),
                    "articles": newsletter.extracted_articles or []
                }
                visualization_data["newsletters"].append(newsletter_data)
                
                # Coletar artigos para estatísticas
                if newsletter.extracted_articles:
                    all_articles.extend(newsletter.extracted_articles)
            
            # Calcular estatísticas de artigos
            if all_articles:
                visualization_data["articles_summary"]["total_articles"] = len(all_articles)
                
                # Estatísticas por fonte
                for newsletter in collection_result.relevant_newsletters:
                    if newsletter.extracted_articles:
                        source = newsletter.sender
                        count = len(newsletter.extracted_articles)
                        visualization_data["articles_summary"]["articles_by_source"][source] = \
                            visualization_data["articles_summary"]["articles_by_source"].get(source, 0) + count
                
                # Estatísticas por domínio
                for article in all_articles:
                    domain = article.get('domain', 'unknown')
                    visualization_data["articles_summary"]["domains"][domain] = \
                        visualization_data["articles_summary"]["domains"].get(domain, 0) + 1
                
                # Range de datas
                dates = [newsletter.date for newsletter in collection_result.relevant_newsletters if newsletter.date]
                if dates:
                    visualization_data["articles_summary"]["date_range"] = {
                        "earliest": min(dates).isoformat(),
                        "latest": max(dates).isoformat()
                    }
            
            self.logger.info(f"✅ Dados coletados: {len(visualization_data['newsletters'])} newsletters, {visualization_data['articles_summary']['total_articles']} artigos")
            return visualization_data
            
        except Exception as e:
            self.logger.error(f"❌ Erro na coleta de dados: {e}")
            return {
                "collection_stats": {"error": str(e)},
                "newsletters": [],
                "articles_summary": {"total_articles": 0},
                "collection_timestamp": datetime.now().isoformat()
            }
    
    def create_html_report(self, data: Dict[str, Any]) -> str:
        """Cria relatório HTML dos dados coletados."""
        
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Relatório Intermediário</title>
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
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin: 0;
        }}
        .stat-label {{
            color: #666;
            margin: 5px 0 0 0;
            font-size: 0.9em;
        }}
        .section {{
            padding: 30px;
            border-bottom: 1px solid #eee;
        }}
        .section:last-child {{
            border-bottom: none;
        }}
        .section h2 {{
            color: #333;
            margin: 0 0 20px 0;
            font-size: 1.8em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }}
        .newsletter-item {{
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            margin: 15px 0;
            transition: transform 0.2s;
        }}
        .newsletter-item:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        .newsletter-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 15px;
        }}
        .newsletter-title {{
            font-weight: bold;
            color: #333;
            font-size: 1.1em;
            margin: 0;
            flex: 1;
        }}
        .newsletter-meta {{
            text-align: right;
            color: #666;
            font-size: 0.9em;
        }}
        .newsletter-sender {{
            color: #667eea;
            font-weight: 500;
        }}
        .newsletter-date {{
            margin-top: 5px;
        }}
        .articles-list {{
            margin-top: 15px;
        }}
        .article-item {{
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 15px;
            margin: 10px 0;
        }}
        .article-title {{
            font-weight: bold;
            color: #333;
            margin: 0 0 8px 0;
        }}
        .article-url {{
            color: #667eea;
            text-decoration: none;
            font-size: 0.9em;
            word-break: break-all;
        }}
        .article-url:hover {{
            text-decoration: underline;
        }}
        .article-domain {{
            color: #666;
            font-size: 0.8em;
            margin-top: 5px;
        }}
        .error-message {{
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 6px;
            border: 1px solid #f5c6cb;
            margin: 10px 0;
        }}
        .timestamp {{
            text-align: center;
            color: #666;
            font-size: 0.9em;
            padding: 20px;
            background: #f8f9fa;
        }}
        .no-data {{
            text-align: center;
            color: #666;
            padding: 40px;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Relatório Intermediário de Coleta de Dados</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{data['collection_stats'].get('newsletters_collected', 0)}</div>
                <div class="stat-label">Newsletters Coletadas</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['articles_summary'].get('total_articles', 0)}</div>
                <div class="stat-label">Artigos Extraídos</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['collection_stats'].get('total_emails_processed', 0)}</div>
                <div class="stat-label">Emails Processados</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['collection_stats'].get('success_rate', 0):.1%}</div>
                <div class="stat-label">Taxa de Sucesso</div>
            </div>
        </div>
        
        <div class="section">
            <h2>📧 Newsletters Coletadas</h2>
            {self._generate_newsletters_html(data['newsletters'])}
        </div>
        
        <div class="section">
            <h2>📊 Estatísticas Detalhadas</h2>
            {self._generate_statistics_html(data)}
        </div>
        
        {self._generate_errors_html(data['collection_stats'].get('errors', []))}
        
        <div class="timestamp">
            Relatório gerado em: {data['collection_timestamp']}
        </div>
    </div>
</body>
</html>
        """
        
        return html_content
    
    def _generate_newsletters_html(self, newsletters: List[Dict]) -> str:
        """Gera HTML das newsletters."""
        if not newsletters:
            return '<div class="no-data">Nenhuma newsletter coletada</div>'
        
        html = ""
        for newsletter in newsletters:
            html += f"""
            <div class="newsletter-item">
                <div class="newsletter-header">
                    <div class="newsletter-title">{newsletter['subject']}</div>
                    <div class="newsletter-meta">
                        <div class="newsletter-sender">{newsletter['sender']}</div>
                        <div class="newsletter-date">{newsletter['date']}</div>
                    </div>
                </div>
                <div class="articles-list">
                    <strong>Artigos encontrados: {newsletter['articles_count']}</strong>
                    {self._generate_articles_html(newsletter['articles'])}
                </div>
            </div>
            """
        
        return html
    
    def _generate_articles_html(self, articles: List[Dict]) -> str:
        """Gera HTML dos artigos."""
        if not articles:
            return '<div class="no-data">Nenhum artigo encontrado</div>'
        
        html = ""
        for article in articles:
            title = article.get('title', 'Sem título')
            url = article.get('url', '#')
            domain = article.get('domain', 'unknown')
            
            html += f"""
            <div class="article-item">
                <div class="article-title">{title}</div>
                <a href="{url}" target="_blank" class="article-url">{url}</a>
                <div class="article-domain">Domínio: {domain}</div>
            </div>
            """
        
        return html
    
    def _generate_statistics_html(self, data: Dict[str, Any]) -> str:
        """Gera HTML das estatísticas."""
        stats = data['articles_summary']
        
        html = f"""
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px;">
            <div class="stat-card">
                <h3>📈 Artigos por Fonte</h3>
                {self._generate_source_stats_html(stats.get('articles_by_source', {}))}
            </div>
            <div class="stat-card">
                <h3>🌐 Domínios Mais Frequentes</h3>
                {self._generate_domain_stats_html(stats.get('domains', {}))}
            </div>
        </div>
        """
        
        return html
    
    def _generate_source_stats_html(self, sources: Dict[str, int]) -> str:
        """Gera HTML das estatísticas por fonte."""
        if not sources:
            return '<p>Nenhum dado disponível</p>'
        
        html = ""
        sorted_sources = sorted(sources.items(), key=lambda x: x[1], reverse=True)
        for source, count in sorted_sources[:10]:  # Top 10
            html += f"<p><strong>{source}:</strong> {count} artigos</p>"
        
        return html
    
    def _generate_domain_stats_html(self, domains: Dict[str, int]) -> str:
        """Gera HTML das estatísticas por domínio."""
        if not domains:
            return '<p>Nenhum dado disponível</p>'
        
        html = ""
        sorted_domains = sorted(domains.items(), key=lambda x: x[1], reverse=True)
        for domain, count in sorted_domains[:10]:  # Top 10
            html += f"<p><strong>{domain}:</strong> {count} artigos</p>"
        
        return html
    
    def _generate_errors_html(self, errors: List[str]) -> str:
        """Gera HTML dos erros."""
        if not errors:
            return ""
        
        html = '<div class="section"><h2>⚠️ Erros Encontrados</h2>'
        for error in errors:
            html += f'<div class="error-message">{error}</div>'
        html += '</div>'
        
        return html
    
    def save_report(self, data: Dict[str, Any]) -> str:
        """Salva o relatório em arquivo HTML."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_intermediario_{timestamp}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        html_content = self.create_html_report(data)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"✅ Relatório salvo: {filepath}")
        return filepath
    
    def save_json_data(self, data: Dict[str, Any]) -> str:
        """Salva os dados em formato JSON."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"dados_coleta_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"✅ Dados JSON salvos: {filepath}")
        return filepath

def main():
    """Função principal."""
    print("🚀 Boletins_gmail - Visualizador Intermediário")
    print("=" * 60)
    
    try:
        # Criar visualizador
        visualizer = IntermediateVisualizer()
        
        # Coletar dados
        print("📊 Coletando dados...")
        data = visualizer.collect_data_only()
        
        # Salvar relatório HTML
        print("📄 Gerando relatório HTML...")
        html_file = visualizer.save_report(data)
        
        # Salvar dados JSON
        print("💾 Salvando dados JSON...")
        json_file = visualizer.save_json_data(data)
        
        # Mostrar resumo
        print("\n📈 RESUMO:")
        print(f"  📧 Newsletters: {data['collection_stats'].get('newsletters_collected', 0)}")
        print(f"  📄 Artigos: {data['articles_summary'].get('total_articles', 0)}")
        print(f"  ⏱️ Tempo: {data['collection_stats'].get('processing_time', 0):.2f}s")
        print(f"  ✅ Taxa de sucesso: {data['collection_stats'].get('success_rate', 0):.1%}")
        
        print(f"\n📂 Arquivos gerados:")
        print(f"  🌐 Relatório HTML: {html_file}")
        print(f"  📊 Dados JSON: {json_file}")
        
        print(f"\n🎉 Visualizador intermediário concluído!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
