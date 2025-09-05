#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Relatórios Visuais - Boletins_gmail
==============================================

Gera relatórios visuais detalhados do pipeline de processamento de notícias
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Any

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class PipelineReporter:
    """Gerador de relatórios visuais do pipeline"""
    
    def __init__(self):
        """Inicializa o gerador de relatórios"""
        self.report_data = {}
        self.start_time = None
        self.end_time = None
    
    def start_pipeline_tracking(self):
        """Inicia o rastreamento do pipeline"""
        self.start_time = time.time()
        self.report_data = {
            'pipeline_start': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'stages': {},
            'statistics': {},
            'performance': {}
        }
    
    def track_stage(self, stage_name: str, data: Dict[str, Any]):
        """Rastreia uma etapa do pipeline"""
        self.report_data['stages'][stage_name] = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'data': data
        }
    
    def end_pipeline_tracking(self):
        """Finaliza o rastreamento do pipeline"""
        self.end_time = time.time()
        self.report_data['pipeline_end'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.report_data['performance']['total_time'] = self.end_time - self.start_time
    
    def generate_visual_report(self, cache_file: str = None) -> str:
        """
        Gera relatório visual completo
        
        Args:
            cache_file: Arquivo de cache para análise
            
        Returns:
            Relatório em formato HTML
        """
        # Carregar dados do cache se fornecido
        cache_data = None
        if cache_file and os.path.exists(cache_file):
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
                print(f"📊 Carregando dados do cache: {cache_file}")
                print(f"   📧 Emails: {cache_data.get('metadata', {}).get('total_emails', 0)}")
                print(f"   📰 Artigos: {cache_data.get('metadata', {}).get('total_articles', 0)}")
                print(f"   🔍 Filtrados: {cache_data.get('metadata', {}).get('filtered_articles', 0)}")
                print(f"   📊 Segmentados: {cache_data.get('metadata', {}).get('total_segmented', 0)}")
                print(f"   ✅ Selecionados: {cache_data.get('metadata', {}).get('total_selected', 0)}")
        else:
            print("⚠️ Nenhum arquivo de cache fornecido ou arquivo não encontrado")
        
        # Gerar HTML
        html_content = self._generate_html_report(cache_data)
        
        # Salvar relatório
        report_filename = f"relatorio_pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_filename
    
    def _generate_html_report(self, cache_data: Dict = None) -> str:
        """Gera o conteúdo HTML do relatório"""
        
        # Dados padrão se não houver cache
        if not cache_data:
            cache_data = {
                'metadata': {
                    'total_emails': 0,
                    'total_articles': 0,
                    'filtered_articles': 0,
                    'total_segmented': 0,
                    'total_selected': 0,
                    'architecture': 'optimized_with_filter'
                },
                'segmented_data': {},
                'selected_articles': {}
            }
        
        metadata = cache_data.get('metadata', {})
        segmented_data = cache_data.get('segmented_data', {})
        selected_articles = cache_data.get('selected_articles', {})
        
        # Calcular estatísticas
        total_emails = metadata.get('total_emails', 0)
        total_articles = metadata.get('total_articles', 0)
        filtered_articles = metadata.get('filtered_articles', 0)
        total_segmented = metadata.get('total_segmented', 0)
        total_selected = metadata.get('total_selected', 0)
        
        # Taxas de conversão
        filter_rate = ((total_articles - filtered_articles) / total_articles * 100) if total_articles > 0 else 0
        segmentation_rate = (total_segmented / filtered_articles * 100) if filtered_articles > 0 else 0
        selection_rate = (total_selected / total_segmented * 100) if total_segmented > 0 else 0
        
        html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório Pipeline - Boletins_gmail</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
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
            opacity: 0.8;
            font-size: 1.1em;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .funnel-container {{
            margin: 30px 0;
        }}
        
        .funnel-stage {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            margin: 20px 0;
            border-left: 5px solid #3498db;
            transition: transform 0.3s ease;
        }}
        
        .funnel-stage:hover {{
            transform: translateX(10px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        }}
        
        .stage-title {{
            font-size: 1.4em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }}
        
        .stage-icon {{
            font-size: 1.8em;
            margin-right: 15px;
        }}
        
        .stage-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #3498db;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .conversion-rate {{
            background: #e8f5e8;
            color: #27ae60;
            padding: 10px 15px;
            border-radius: 20px;
            font-weight: 600;
            display: inline-block;
            margin-top: 10px;
        }}
        
        .categories-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .category-card {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            border-top: 4px solid #e74c3c;
        }}
        
        .category-title {{
            font-size: 1.2em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 15px;
        }}
        
        .article-list {{
            max-height: 200px;
            overflow-y: auto;
        }}
        
        .article-item {{
            padding: 8px 0;
            border-bottom: 1px solid #ecf0f1;
            font-size: 0.9em;
        }}
        
        .article-item:last-child {{
            border-bottom: none;
        }}
        
        .article-title {{
            font-weight: 500;
            color: #2c3e50;
        }}
        
        .article-url {{
            color: #7f8c8d;
            font-size: 0.8em;
            margin-top: 2px;
        }}
        
        .performance-section {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            margin: 30px 0;
        }}
        
        .performance-title {{
            font-size: 1.4em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 20px;
        }}
        
        .performance-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }}
        
        .performance-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}
        
        .performance-value {{
            font-size: 2em;
            font-weight: bold;
            color: #e74c3c;
            margin-bottom: 5px;
        }}
        
        .performance-label {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        
        .footer {{
            background: #2c3e50;
            color: white;
            padding: 20px;
            text-align: center;
            margin-top: 30px;
        }}
        
        .timestamp {{
            opacity: 0.8;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Relatório Pipeline - Boletins_gmail</h1>
            <p>Análise Completa do Funil de Processamento de Notícias</p>
        </div>
        
        <div class="content">
            <div class="funnel-container">
                <h2 style="text-align: center; color: #2c3e50; margin-bottom: 30px;">
                    🔄 Funil de Processamento de Notícias
                </h2>
                
                <!-- ETAPA 1: COLETA -->
                <div class="funnel-stage">
                    <div class="stage-title">
                        <span class="stage-icon">📧</span>
                        ETAPA 1: Coleta de Emails
                    </div>
                    <p>Coleta automática de newsletters dos últimos 5 dias via Gmail API</p>
                    <div class="stage-stats">
                        <div class="stat-card">
                            <div class="stat-number">{total_emails:,}</div>
                            <div class="stat-label">Emails Processados</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{total_articles:,}</div>
                            <div class="stat-label">Artigos Extraídos</div>
                        </div>
                    </div>
                </div>
                
                <!-- ETAPA 2: FILTRO -->
                <div class="funnel-stage">
                    <div class="stage-title">
                        <span class="stage-icon">🔍</span>
                        ETAPA 2: Filtro Inteligente
                    </div>
                    <p>Remoção automática de links não legíveis (imagens, redes sociais, downloads, etc.)</p>
                    <div class="stage-stats">
                        <div class="stat-card">
                            <div class="stat-number">{filtered_articles:,}</div>
                            <div class="stat-label">Artigos Legíveis</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{total_articles - filtered_articles:,}</div>
                            <div class="stat-label">Links Removidos</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{filter_rate:.1f}%</div>
                            <div class="stat-label">Taxa de Filtro</div>
                        </div>
                    </div>
                    <div class="conversion-rate">
                        ✅ {filter_rate:.1f}% dos links não legíveis removidos automaticamente
                    </div>
                </div>
                
                <!-- ETAPA 3: SEGMENTAÇÃO -->
                <div class="funnel-stage">
                    <div class="stage-title">
                        <span class="stage-icon">🧠</span>
                        ETAPA 3: Segmentação por IA
                    </div>
                    <p>Categorização inteligente por tema de mercado usando Gemini 2.5 Flash</p>
                    <div class="stage-stats">
                        <div class="stat-card">
                            <div class="stat-number">{total_segmented:,}</div>
                            <div class="stat-label">Artigos Segmentados</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{len(segmented_data):,}</div>
                            <div class="stat-label">Categorias Criadas</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{segmentation_rate:.1f}%</div>
                            <div class="stat-label">Taxa de Segmentação</div>
                        </div>
                    </div>
                    <div class="conversion-rate">
                        🎯 {segmentation_rate:.1f}% dos artigos categorizados com sucesso
                    </div>
                </div>
                
                <!-- ETAPA 4: SELEÇÃO -->
                <div class="funnel-stage">
                    <div class="stage-title">
                        <span class="stage-icon">🎯</span>
                        ETAPA 4: Seleção Inteligente
                    </div>
                    <p>Seleção dos 15 melhores artigos por categoria baseada em relevância e qualidade</p>
                    <div class="stage-stats">
                        <div class="stat-card">
                            <div class="stat-number">{total_selected:,}</div>
                            <div class="stat-label">Artigos Selecionados</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{len(selected_articles):,}</div>
                            <div class="stat-label">Categorias com Seleção</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{selection_rate:.1f}%</div>
                            <div class="stat-label">Taxa de Seleção</div>
                        </div>
                    </div>
                    <div class="conversion-rate">
                        ⭐ {selection_rate:.1f}% dos artigos selecionados para leitura completa
                    </div>
                </div>
            </div>
            
            <!-- CATEGORIAS E ARTIGOS SELECIONADOS -->
            <div class="performance-section">
                <div class="performance-title">
                    📋 Categorias e Artigos Selecionados
                </div>
                <div class="categories-grid">
        """
        
        # Adicionar categorias
        for category, articles in selected_articles.items():
            html += f"""
                    <div class="category-card">
                        <div class="category-title">🏷️ {category.title()}</div>
                        <div class="article-list">
            """
            
            for article in articles[:10]:  # Mostrar apenas os primeiros 10
                title = article.get('title', 'Sem título')[:80] + '...' if len(article.get('title', '')) > 80 else article.get('title', 'Sem título')
                url = article.get('url', 'Sem URL')
                html += f"""
                            <div class="article-item">
                                <div class="article-title">{title}</div>
                                <div class="article-url">{url[:50]}...</div>
                            </div>
                """
            
            if len(articles) > 10:
                html += f"""
                            <div class="article-item" style="text-align: center; color: #7f8c8d;">
                                ... e mais {len(articles) - 10} artigos
                            </div>
                """
            
            html += """
                        </div>
                    </div>
            """
        
        html += f"""
                </div>
            </div>
            
            <!-- PERFORMANCE -->
            <div class="performance-section">
                <div class="performance-title">
                    ⚡ Performance do Pipeline
                </div>
                <div class="performance-grid">
                    <div class="performance-card">
                        <div class="performance-value">{total_articles:,}</div>
                        <div class="performance-label">Artigos Originais</div>
                    </div>
                    <div class="performance-card">
                        <div class="performance-value">{filtered_articles:,}</div>
                        <div class="performance-label">Após Filtro</div>
                    </div>
                    <div class="performance-card">
                        <div class="performance-value">{total_selected:,}</div>
                        <div class="performance-label">Final Selecionados</div>
                    </div>
                    <div class="performance-card">
                        <div class="performance-value">{(total_selected/total_articles*100):.1f}%</div>
                        <div class="performance-label">Taxa Final</div>
                    </div>
                </div>
            </div>
            
            <!-- RESUMO -->
            <div class="performance-section">
                <div class="performance-title">
                    📈 Resumo do Funil
                </div>
                <div style="background: white; padding: 20px; border-radius: 8px;">
                    <p><strong>🎯 Objetivo Alcançado:</strong> Sistema otimizado que processa apenas os artigos mais relevantes</p>
                    <p><strong>⚡ Eficiência:</strong> {filter_rate:.1f}% dos links não legíveis removidos automaticamente</p>
                    <p><strong>🧠 Inteligência:</strong> IA categoriza e seleciona os melhores artigos por categoria</p>
                    <p><strong>💾 Cache:</strong> Dados salvos temporariamente para evitar reprocessamento</p>
                    <p><strong>📊 Resultado:</strong> {total_selected:,} artigos selecionados de {total_articles:,} originais ({(total_selected/total_articles*100):.1f}%)</p>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <div class="timestamp">
                Relatório gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M:%S")}
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        return html


def main():
    """Função principal para gerar relatório"""
    reporter = PipelineReporter()
    
    # Procurar arquivo de cache mais recente
    cache_dir = "cache"
    if os.path.exists(cache_dir):
        cache_files = [f for f in os.listdir(cache_dir) if f.endswith('.json')]
        if cache_files:
            latest_cache = os.path.join(cache_dir, sorted(cache_files)[-1])
            print(f"📊 Gerando relatório visual...")
            print(f"📁 Usando cache: {latest_cache}")
            
            report_file = reporter.generate_visual_report(latest_cache)
            print(f"✅ Relatório gerado: {report_file}")
            print(f"🌐 Abra o arquivo no navegador para visualizar")
        else:
            print("⚠️ Nenhum arquivo de cache encontrado")
            report_file = reporter.generate_visual_report()
            print(f"✅ Relatório gerado: {report_file}")
    else:
        print("⚠️ Diretório de cache não encontrado")
        report_file = reporter.generate_visual_report()
        print(f"✅ Relatório gerado: {report_file}")


if __name__ == "__main__":
    main()
