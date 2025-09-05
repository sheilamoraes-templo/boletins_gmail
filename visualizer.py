#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizador de Dados do Pipeline
=================================

Visualiza os dados coletados, segmentados e lidos pelo pipeline.
Gera relatórios em HTML para análise.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from dataclasses import asdict

def create_html_report(data: Dict[str, Any], output_file: str = "relatorio_pipeline.html"):
    """Cria um relatório HTML com os dados do pipeline."""
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Relatório do Pipeline - Boletins Gmail</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #2c3e50;
                text-align: center;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #34495e;
                border-left: 4px solid #3498db;
                padding-left: 15px;
                margin-top: 30px;
            }}
            h3 {{
                color: #2c3e50;
                margin-top: 25px;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin: 20px 0;
            }}
            .stat-card {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
            }}
            .stat-number {{
                font-size: 2.5em;
                font-weight: bold;
                margin-bottom: 5px;
            }}
            .stat-label {{
                font-size: 1.1em;
                opacity: 0.9;
            }}
            .newsletter-item {{
                background: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 15px;
                margin: 10px 0;
            }}
            .newsletter-title {{
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 5px;
            }}
            .newsletter-meta {{
                font-size: 0.9em;
                color: #6c757d;
                margin-bottom: 10px;
            }}
            .articles-list {{
                margin-left: 20px;
            }}
            .article-item {{
                background: white;
                border-left: 3px solid #28a745;
                padding: 10px;
                margin: 5px 0;
            }}
            .article-title {{
                font-weight: bold;
                color: #155724;
            }}
            .article-url {{
                color: #007bff;
                text-decoration: none;
                font-size: 0.9em;
            }}
            .article-url:hover {{
                text-decoration: underline;
            }}
            .segment-section {{
                background: #e9ecef;
                border-radius: 8px;
                padding: 20px;
                margin: 20px 0;
            }}
            .segment-title {{
                background: #6c757d;
                color: white;
                padding: 10px;
                border-radius: 5px;
                margin: -20px -20px 15px -20px;
                font-weight: bold;
            }}
            .read-article {{
                background: #d4edda;
                border: 1px solid #c3e6cb;
                border-radius: 8px;
                padding: 15px;
                margin: 10px 0;
            }}
            .read-title {{
                font-weight: bold;
                color: #155724;
                margin-bottom: 10px;
            }}
            .read-summary {{
                color: #495057;
                margin-bottom: 10px;
            }}
            .read-key-points {{
                background: white;
                padding: 10px;
                border-radius: 5px;
                margin-top: 10px;
            }}
            .key-point {{
                margin: 5px 0;
                padding-left: 15px;
                position: relative;
            }}
            .key-point:before {{
                content: "•";
                color: #28a745;
                font-weight: bold;
                position: absolute;
                left: 0;
            }}
            .error-section {{
                background: #f8d7da;
                border: 1px solid #f5c6cb;
                border-radius: 8px;
                padding: 15px;
                margin: 20px 0;
            }}
            .error-title {{
                color: #721c24;
                font-weight: bold;
                margin-bottom: 10px;
            }}
            .timestamp {{
                text-align: center;
                color: #6c757d;
                font-style: italic;
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #dee2e6;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Relatório do Pipeline - Boletins Gmail</h1>
            
            <div class="timestamp">
                Gerado em: {datetime.now().strftime("%d/%m/%Y às %H:%M:%S")}
            </div>
            
            <!-- Estatísticas Gerais -->
            <h2>📈 Estatísticas Gerais</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">{data.get('collection_stats', {}).get('total_newsletters', 0)}</div>
                    <div class="stat-label">Newsletters Coletadas</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{data.get('collection_stats', {}).get('total_articles', 0)}</div>
                    <div class="stat-label">Artigos Extraídos</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{data.get('segmentation_stats', {}).get('categories_found', 0)}</div>
                    <div class="stat-label">Categorias Encontradas</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{data.get('reading_stats', {}).get('successful_reads', 0)}</div>
                    <div class="stat-label">Artigos Lidos</div>
                </div>
            </div>
            
            <!-- Newsletters Coletadas -->
            <h2>📧 Newsletters Coletadas</h2>
            {_generate_newsletters_html(data.get('newsletters', []))}
            
            <!-- Segmentação -->
            <h2>🧠 Conteúdo Segmentado</h2>
            {_generate_segmentation_html(data.get('segmented_content', {}))}
            
            <!-- Artigos Lidos -->
            <h2>📖 Artigos Lidos</h2>
            {_generate_read_articles_html(data.get('read_articles', []))}
            
            <!-- Erros -->
            {_generate_errors_html(data.get('errors', []))}
            
        </div>
    </body>
    </html>
    """
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Relatório HTML gerado: {output_file}")
    return output_file

def _generate_newsletters_html(newsletters: List[Dict]) -> str:
    """Gera HTML para a seção de newsletters."""
    if not newsletters:
        return "<p>Nenhuma newsletter coletada.</p>"
    
    html = ""
    for newsletter in newsletters:
        articles_count = len(newsletter.get('extracted_articles', []))
        html += f"""
        <div class="newsletter-item">
            <div class="newsletter-title">{newsletter.get('subject', 'Sem assunto')}</div>
            <div class="newsletter-meta">
                📧 De: {newsletter.get('sender', 'Desconhecido')} | 
                📅 {newsletter.get('date', 'Data não disponível')} | 
                📄 {articles_count} artigos
            </div>
            <div class="articles-list">
        """
        
        for article in newsletter.get('extracted_articles', [])[:5]:  # Mostrar apenas os primeiros 5
            html += f"""
                <div class="article-item">
                    <div class="article-title">{article.get('title', 'Sem título')}</div>
                    <a href="{article.get('url', '#')}" class="article-url" target="_blank">{article.get('url', 'Sem URL')}</a>
                </div>
            """
        
        if articles_count > 5:
            html += f"<p><em>... e mais {articles_count - 5} artigos</em></p>"
        
        html += """
            </div>
        </div>
        """
    
    return html

def _generate_segmentation_html(segmented_content: Dict) -> str:
    """Gera HTML para a seção de segmentação."""
    if not segmented_content:
        return "<p>Nenhum conteúdo segmentado disponível.</p>"
    
    html = ""
    for category, items in segmented_content.items():
        html += f"""
        <div class="segment-section">
            <div class="segment-title">📂 {category.replace('_', ' ').title()} ({len(items)} itens)</div>
        """
        
        for item in items[:10]:  # Mostrar apenas os primeiros 10
            html += f"""
                <div class="article-item">
                    <div class="article-title">{item.get('title', 'Sem título')}</div>
                    <div style="color: #6c757d; font-size: 0.9em;">
                        Confiança: {item.get('confidence_score', 0):.2f} | 
                        Relevância: {item.get('relevance_score', 0):.2f}
                    </div>
                </div>
            """
        
        if len(items) > 10:
            html += f"<p><em>... e mais {len(items) - 10} itens nesta categoria</em></p>"
        
        html += "</div>"
    
    return html

def _generate_read_articles_html(read_articles: List[Dict]) -> str:
    """Gera HTML para a seção de artigos lidos."""
    if not read_articles:
        return "<p>Nenhum artigo foi lido com sucesso.</p>"
    
    html = ""
    for article in read_articles:
        html += f"""
        <div class="read-article">
            <div class="read-title">{article.get('title', 'Sem título')}</div>
            <div style="color: #6c757d; font-size: 0.9em; margin-bottom: 10px;">
                🌐 <a href="{article.get('url', '#')}" target="_blank">{article.get('url', 'Sem URL')}</a> | 
                ⏱️ {article.get('reading_time', 0)}s | 
                📊 {article.get('word_count', 0)} palavras
            </div>
            <div class="read-summary">
                <strong>Resumo:</strong> {article.get('summary', 'Sem resumo disponível')}
            </div>
        """
        
        if article.get('key_points'):
            html += """
                <div class="read-key-points">
                    <strong>Pontos-chave:</strong>
            """
            for point in article.get('key_points', [])[:5]:
                html += f'<div class="key-point">{point}</div>'
            html += "</div>"
        
        html += "</div>"
    
    return html

def _generate_errors_html(errors: List[str]) -> str:
    """Gera HTML para a seção de erros."""
    if not errors:
        return ""
    
    html = """
    <h2>⚠️ Erros Encontrados</h2>
    <div class="error-section">
        <div class="error-title">Problemas durante a execução:</div>
    """
    
    for error in errors:
        html += f"<div>• {error}</div>"
    
    html += "</div>"
    return html

def extract_pipeline_data(result) -> Dict[str, Any]:
    """Extrai dados do resultado do pipeline para visualização."""
    data = {
        'collection_stats': {},
        'newsletters': [],
        'segmented_content': {},
        'read_articles': [],
        'errors': []
    }
    
    try:
        # Dados de coleta
        if hasattr(result, 'collection_result') and result.collection_result:
            collection = result.collection_result
            data['collection_stats'] = {
                'total_newsletters': len(collection.relevant_newsletters),
                'total_articles': sum(len(n.extracted_articles or []) for n in collection.relevant_newsletters),
                'processing_time': collection.processing_time,
                'success_rate': collection.success_rate
            }
            
            # Converter newsletters para dict
            for newsletter in collection.relevant_newsletters:
                newsletter_dict = {
                    'subject': newsletter.subject,
                    'sender': newsletter.sender,
                    'date': newsletter.date.strftime('%d/%m/%Y %H:%M') if newsletter.date else 'Data não disponível',
                    'extracted_articles': newsletter.extracted_articles or []
                }
                data['newsletters'].append(newsletter_dict)
        
        # Dados de segmentação
        if hasattr(result, 'segmentation_result') and result.segmentation_result:
            segmentation = result.segmentation_result
            data['segmentation_stats'] = {
                'categories_found': segmentation.categories_found,
                'avg_confidence': segmentation.avg_confidence,
                'processing_time': segmentation.processing_time
            }
            
            # Organizar conteúdo segmentado por categoria
            for item in segmentation.segmented_items:
                category = item.category.value if hasattr(item.category, 'value') else str(item.category)
                if category not in data['segmented_content']:
                    data['segmented_content'][category] = []
                
                item_dict = {
                    'title': item.title,
                    'confidence_score': item.confidence_score,
                    'relevance_score': item.relevance_score,
                    'sentiment': item.sentiment,
                    'keywords': item.keywords
                }
                data['segmented_content'][category].append(item_dict)
        
        # Dados de leitura
        if hasattr(result, 'reading_result') and result.reading_result:
            reading = result.reading_result
            data['reading_stats'] = {
                'successful_reads': reading.successful_reads,
                'total_articles_processed': reading.total_articles_processed,
                'failed_reads': reading.failed_reads,
                'processing_time': reading.processing_time
            }
            
            # Converter artigos lidos para dict
            for article in reading.articles:
                article_dict = {
                    'title': article.title,
                    'url': article.url,
                    'summary': article.summary,
                    'key_points': article.key_points,
                    'reading_time': article.reading_time,
                    'word_count': article.word_count,
                    'sentiment': article.sentiment,
                    'relevance_score': article.relevance_score
                }
                data['read_articles'].append(article_dict)
        
        # Erros
        if hasattr(result, 'errors') and result.errors:
            data['errors'] = result.errors
            
    except Exception as e:
        data['errors'].append(f"Erro ao extrair dados: {str(e)}")
    
    return data

if __name__ == "__main__":
    print("📊 Visualizador de Dados do Pipeline")
    print("Execute o pipeline primeiro para gerar os dados.")
