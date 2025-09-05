#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizador com Abas - Boletins_gmail
=====================================

Visualizador organizado em abas:
1. Relatório do Processo (coleta, segmentação, leitura, tradução)
2. Aba para cada categoria de segmento
3. Boletim completo por categoria
4. Notícias utilizadas com links, título, fonte e data
"""

import os
import sys
import json
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from html import escape
from typing import Any, Dict, List, Optional

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Template HTML com abas
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Visualizador com Abas</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background: #F9FAFB;
            color: #111827;
            line-height: 1.6;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: linear-gradient(135deg, #111827 0%, #374151 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .controls {
            background: white;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            text-align: center;
        }
        
        .btn {
            background: #2563EB;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 1em;
            cursor: pointer;
            margin: 8px;
            transition: all 0.2s;
        }
        
        .btn:hover {
            background: #1D4ED8;
            transform: translateY(-1px);
        }
        
        .btn:disabled {
            background: #9CA3AF;
            cursor: not-allowed;
            transform: none;
        }
        
        .btn.secondary {
            background: #6B7280;
        }
        
        .btn.secondary:hover {
            background: #4B5563;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            display: none;
        }
        
        .spinner {
            border: 4px solid #E5E7EB;
            border-top: 4px solid #2563EB;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Sistema de Abas */
        .tabs {
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }
        
        .tab-headers {
            display: flex;
            background: #F3F4F6;
            border-bottom: 1px solid #E5E7EB;
        }
        
        .tab-header {
            flex: 1;
            padding: 16px 20px;
            background: #F3F4F6;
            border: none;
            cursor: pointer;
            font-size: 1em;
            font-weight: 500;
            color: #6B7280;
            transition: all 0.2s;
            border-right: 1px solid #E5E7EB;
        }
        
        .tab-header:last-child {
            border-right: none;
        }
        
        .tab-header:hover {
            background: #E5E7EB;
            color: #374151;
        }
        
        .tab-header.active {
            background: white;
            color: #111827;
            border-bottom: 3px solid #2563EB;
        }
        
        .tab-content {
            display: none;
            padding: 30px;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .card {
            background: white;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            border: 1px solid #E5E7EB;
        }
        
        .kicker {
            color: #6B7280;
            font-size: 0.875em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 12px;
        }
        
        .exec-summary {
            background: linear-gradient(135deg, #F3F4F6 0%, #E5E7EB 100%);
            border-left: 4px solid #2563EB;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 24px;
        }
        
        .segment {
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            margin-bottom: 24px;
            overflow: hidden;
        }
        
        .segment-header {
            background: #F9FAFB;
            padding: 20px;
            border-bottom: 1px solid #E5E7EB;
        }
        
        .segment-title {
            font-size: 1.5em;
            font-weight: 700;
            color: #111827;
            margin-bottom: 8px;
        }
        
        .segment-summary {
            color: #6B7280;
            font-size: 1em;
            margin-bottom: 16px;
        }
        
        .segment-content {
            padding: 20px;
        }
        
        .item {
            background: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 16px;
        }
        
        .item-title {
            font-weight: 600;
            color: #111827;
            margin-bottom: 8px;
            font-size: 1.1em;
        }
        
        .item-insight {
            color: #374151;
            margin-bottom: 8px;
        }
        
        .item-why {
            color: #6B7280;
            font-size: 0.9em;
            font-style: italic;
        }
        
        .links-section {
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #E5E7EB;
        }
        
        .link-item {
            background: white;
            border: 1px solid #E5E7EB;
            border-radius: 6px;
            padding: 12px;
            margin-bottom: 8px;
        }
        
        .link-title {
            font-weight: 500;
            color: #111827;
            margin-bottom: 4px;
        }
        
        .link-title-clickable {
            font-weight: 500;
            color: #2563EB;
            text-decoration: none;
            font-size: 1em;
            display: block;
            margin-bottom: 4px;
        }
        
        .link-title-clickable:hover {
            text-decoration: underline;
            color: #1D4ED8;
        }
        
        .link-url {
            color: #2563EB;
            text-decoration: none;
            font-size: 0.9em;
        }
        
        .link-url:hover {
            text-decoration: underline;
        }
        
        .link-meta {
            color: #6B7280;
            font-size: 0.8em;
            margin-top: 4px;
        }
        
        .highlights {
            background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
            border: 1px solid #F59E0B;
            border-radius: 12px;
            padding: 20px;
        }
        
        .highlights ul {
            list-style: none;
            padding: 0;
        }
        
        .highlights li {
            padding: 8px 0;
            border-bottom: 1px solid #F59E0B;
        }
        
        .highlights li:last-child {
            border-bottom: none;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        
        .stat-card {
            background: white;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: 700;
            color: #2563EB;
            margin-bottom: 4px;
        }
        
        .stat-label {
            color: #6B7280;
            font-size: 0.9em;
        }
        
        .process-step {
            background: white;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 16px;
        }
        
        .process-step h3 {
            color: #111827;
            margin-bottom: 12px;
            font-size: 1.2em;
        }
        
        .newsletter-item {
            background: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 6px;
            padding: 12px;
            margin-bottom: 8px;
        }
        
        .newsletter-title {
            font-weight: 500;
            color: #111827;
            margin-bottom: 4px;
        }
        
        .newsletter-meta {
            color: #6B7280;
            font-size: 0.8em;
        }
        
        .error {
            background: #FEE2E2;
            color: #DC2626;
            border: 1px solid #FCA5A5;
            border-radius: 8px;
            padding: 16px;
            margin: 16px 0;
        }
        
        .success {
            background: #D1FAE5;
            color: #065F46;
            border: 1px solid #A7F3D0;
            border-radius: 8px;
            padding: 16px;
            margin: 16px 0;
        }
        
        .hidden {
            display: none;
        }
        
        .no-data {
            text-align: center;
            color: #6B7280;
            padding: 40px;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Visualizador com Abas - Relatórios e Segmentos</p>
        </div>
        
        <div class="controls">
            <button class="btn" onclick="loadResults()" id="loadBtn">📊 Carregar Resultados</button>
            <button class="btn secondary" onclick="showRawData()" id="rawBtn">🔍 Ver Dados Brutos</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Carregando dados...</p>
        </div>
        
        <div id="content" class="hidden">
            <div class="tabs">
                <div class="tab-headers">
                    <button class="tab-header active" onclick="showTab('relatorio')">📊 Relatório do Processo</button>
                    <button class="tab-header" onclick="showTab('marketing')">📢 Marketing & Comunicação</button>
                    <button class="tab-header" onclick="showTab('direito')">⚖️ Direito Corporativo</button>
                    <button class="tab-header" onclick="showTab('rh')">👥 Recursos Humanos</button>
                    <button class="tab-header" onclick="showTab('outros')">📰 Outras Categorias</button>
                </div>
                
                <div id="tab-relatorio" class="tab-content active">
                    <!-- Relatório do processo será inserido aqui -->
                </div>
                
                <div id="tab-marketing" class="tab-content">
                    <!-- Marketing & Comunicação será inserido aqui -->
                </div>
                
                <div id="tab-direito" class="tab-content">
                    <!-- Direito Corporativo será inserido aqui -->
                </div>
                
                <div id="tab-rh" class="tab-content">
                    <!-- Recursos Humanos será inserido aqui -->
                </div>
                
                <div id="tab-outros" class="tab-content">
                    <!-- Outras categorias será inserido aqui -->
                </div>
            </div>
        </div>
        
        <div id="rawData" class="hidden">
            <div class="card">
                <div class="kicker">Dados Brutos</div>
                <pre id="rawContent"></pre>
            </div>
        </div>
    </div>

    <script>
        let currentData = null;
        
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('content').classList.add('hidden');
            document.getElementById('rawData').classList.add('hidden');
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
        }
        
        function showContent() {
            document.getElementById('content').classList.remove('hidden');
            document.getElementById('rawData').classList.add('hidden');
        }
        
        function showRawData() {
            if (currentData) {
                document.getElementById('rawContent').textContent = JSON.stringify(currentData, null, 2);
                document.getElementById('rawData').classList.remove('hidden');
                document.getElementById('content').classList.add('hidden');
            }
        }
        
        function showTab(tabName) {
            // Remover active de todos os headers
            document.querySelectorAll('.tab-header').forEach(header => {
                header.classList.remove('active');
            });
            
            // Remover active de todos os contents
            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.remove('active');
            });
            
            // Ativar o header clicado
            event.target.classList.add('active');
            
            // Ativar o content correspondente
            document.getElementById('tab-' + tabName).classList.add('active');
        }
        
        function renderRelatorio(data) {
            let html = `
                <div class="card">
                    <div class="kicker">Estatísticas Gerais</div>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">${data.newsletters || 0}</div>
                            <div class="stat-label">Newsletters Coletadas</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${data.articles || 0}</div>
                            <div class="stat-label">Artigos Extraídos</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${data.segments || 0}</div>
                            <div class="stat-label">Segmentos Criados</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${data.total_time?.toFixed(2) || 0}s</div>
                            <div class="stat-label">Tempo Total</div>
                        </div>
                    </div>
                </div>
            `;
            
            // Processo de Coleta
            html += `
                <div class="process-step">
                    <h3>📧 Fase 1: Coleta de Newsletters</h3>
                    <p><strong>Total de newsletters coletadas:</strong> ${data.newsletters || 0}</p>
                    <p><strong>Período:</strong> Últimos 5 dias</p>
                    <p><strong>Fonte:</strong> Gmail API</p>
                </div>
            `;
            
            // Processo de Segmentação
            html += `
                <div class="process-step">
                    <h3>🧠 Fase 2: Segmentação Inteligente</h3>
                    <p><strong>Total de artigos segmentados:</strong> ${data.articles || 0}</p>
                    <p><strong>Segmentos criados:</strong> ${data.segments || 0}</p>
                    <p><strong>Método:</strong> IA (Gemini 2.5 Flash)</p>
                </div>
            `;
            
            // Processo de Leitura
            html += `
                <div class="process-step">
                    <h3>📖 Fase 3: Leitura de Artigos</h3>
                    <p><strong>Artigos selecionados para leitura:</strong> ${data.articles_read || 'N/A'}</p>
                    <p><strong>Taxa de sucesso:</strong> ${data.reading_success_rate || 'N/A'}</p>
                    <p><strong>Método:</strong> Extração de conteúdo web + IA</p>
                </div>
            `;
            
            // Processo de Geração de Boletim
            html += `
                <div class="process-step">
                    <h3>📋 Fase 4: Geração de Boletim</h3>
                    <p><strong>Boletim gerado:</strong> ${data.bulletin ? 'Sim' : 'Não'}</p>
                    <p><strong>Total de itens:</strong> ${data.bulletin?.total_items || 0}</p>
                    <p><strong>Método:</strong> IA (Gemini 2.5 Flash)</p>
                </div>
            `;
            
            return html;
        }
        
        function renderSegmento(segmentKey, segment, segmentTitle) {
            // Contar notícias utilizadas
            const newsCount = segment.articles_used_count || (segment.selected_links ? segment.selected_links.length : 0);
            const newsTitles = segment.articles_used_titles || [];
            
            let html = `
                <div class="card">
                    <div class="kicker">Boletim - ${segmentTitle} (${newsCount} notícias utilizadas)</div>
                    
                    <div class="exec-summary">
                        <h3>Resumo 1 - Executivo</h3>
                        <div>${segment.executive_summary}</div>
                    </div>
                    
                    <div class="segment">
                        <div class="segment-header">
                            <div class="segment-title">Resumo 2 - Semanal (Boletim Completo)</div>
                            <div class="segment-summary">Baseado em ${newsCount} notícias lidas e analisadas</div>
                        </div>
                        <div class="segment-content">
                            <div>${segment.weekly_summary}</div>
                        </div>
                    </div>
            `;
            
            // Links utilizados (sem insights, apenas links clicáveis)
            if (segment.selected_links && segment.selected_links.length > 0) {
                html += `
                    <div class="links-section">
                        <h3>Notícias Utilizadas</h3>
                        ${segment.selected_links.map(link => {
                            // Extrair URL do título se o campo url estiver vazio
                            let url = link.url;
                            if (!url || url === '') {
                                const urlMatch = link.title.match(/https?:\/\/[^\s]+/);
                                url = urlMatch ? urlMatch[0] : '#';
                            }
                            
                            // Limpar título removendo URLs
                            let cleanTitle = link.title.replace(/https?:\/\/[^\s]+/g, '').trim();
                            if (cleanTitle === '') cleanTitle = link.title;
                            
                            return `
                                <div class="link-item">
                                    <a href="${url}" target="_blank" class="link-title-clickable">${cleanTitle}</a>
                                    <div class="link-meta">Data: ${link.date || 'N/A'}</div>
                                </div>
                            `;
                        }).join('')}
                    </div>
                `;
            }
            
            html += '</div>';
            return html;
        }
        
        function renderAllTabs(data) {
            // Relatório
            document.getElementById('tab-relatorio').innerHTML = renderRelatorio(data);
            
            // Segmentos
            if (data.bulletin && data.bulletin.segments) {
                const segments = data.bulletin.segments;
                
                // Marketing & Comunicação
                if (segments.marketing_comunicacao_jornalismo) {
                    document.getElementById('tab-marketing').innerHTML = renderSegmento(
                        'marketing_comunicacao_jornalismo',
                        segments.marketing_comunicacao_jornalismo,
                        'Marketing, Comunicação & Jornalismo'
                    );
                } else {
                    document.getElementById('tab-marketing').innerHTML = '<div class="no-data">Nenhum conteúdo disponível para este segmento</div>';
                }
                
                // Direito Corporativo
                if (segments.direito_corporativo) {
                    document.getElementById('tab-direito').innerHTML = renderSegmento(
                        'direito_corporativo',
                        segments.direito_corporativo,
                        'Direito Corporativo'
                    );
                } else {
                    document.getElementById('tab-direito').innerHTML = '<div class="no-data">Nenhum conteúdo disponível para este segmento</div>';
                }
                
                // Recursos Humanos
                if (segments.rh_gestao_pessoas) {
                    document.getElementById('tab-rh').innerHTML = renderSegmento(
                        'rh_gestao_pessoas',
                        segments.rh_gestao_pessoas,
                        'Recursos Humanos & Gestão de Pessoas'
                    );
                } else {
                    document.getElementById('tab-rh').innerHTML = '<div class="no-data">Nenhum conteúdo disponível para este segmento</div>';
                }
                
                // Outras categorias
                const otherSegments = Object.keys(segments).filter(key => 
                    !['marketing_comunicacao_jornalismo', 'direito_corporativo', 'rh_gestao_pessoas'].includes(key)
                );
                
                if (otherSegments.length > 0) {
                    let otherHtml = '';
                    otherSegments.forEach(segmentKey => {
                        otherHtml += renderSegmento(segmentKey, segments[segmentKey], segmentKey.replace('_', ' ').toUpperCase());
                    });
                    document.getElementById('tab-outros').innerHTML = otherHtml;
                } else {
                    document.getElementById('tab-outros').innerHTML = '<div class="no-data">Nenhuma outra categoria encontrada</div>';
                }
            } else {
                // Se não há segmentos, mostrar mensagem em todas as abas
                ['marketing', 'direito', 'rh', 'outros'].forEach(tab => {
                    document.getElementById('tab-' + tab).innerHTML = '<div class="no-data">Nenhum segmento disponível</div>';
                });
            }
        }
        
        function loadResults() {
            showLoading();
            
            fetch('/latest_results')
            .then(response => response.json())
            .then(data => {
                hideLoading();
                
                if (data.success && data.data) {
                    currentData = data.data;
                    renderAllTabs(data.data);
                    showContent();
                } else {
                    document.getElementById('content').innerHTML = `
                        <div class="error">
                            <p>❌ Nenhum resultado encontrado</p>
                            <p>Execute o pipeline primeiro para gerar dados.</p>
                        </div>
                    `;
                    showContent();
                }
            })
            .catch(error => {
                hideLoading();
                document.getElementById('content').innerHTML = `
                    <div class="error">
                        <p>❌ Erro ao carregar resultados: ${error.message}</p>
                    </div>
                `;
                showContent();
            });
        }
        
        // Carregar resultados automaticamente
        window.onload = function() {
            loadResults();
        };
    </script>
</body>
</html>
"""

class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))
        elif self.path == '/latest_results':
            self.handle_latest_results()
        else:
            self.send_response(404)
            self.end_headers()
    
    def handle_latest_results(self):
        try:
            if not os.path.exists("outputs"):
                result = {"success": False, "error": "Diretório outputs não encontrado"}
            else:
                files = [f for f in os.listdir("outputs") if f.startswith(('boletim_', 'web_pipeline_', 'visualizador_completo_', 'pipeline_completo_')) and f.endswith('.json')]
                if not files:
                    result = {"success": False, "error": "Nenhum resultado encontrado"}
                else:
                    latest_file = max(files, key=lambda f: os.path.getctime(os.path.join("outputs", f)))
                    
                    with open(os.path.join("outputs", latest_file), 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    result = {"success": True, "data": data}
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            result = {"success": False, "error": str(e)}
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    print("🌐 Boletins_gmail - Visualizador com Abas")
    print("=" * 50)
    print("🚀 Servidor iniciando em http://localhost:8080")
    print("📋 Abra seu navegador e acesse: http://localhost:8080")
    print("=" * 50)
    print("📊 Abas disponíveis:")
    print("   • Relatório do Processo")
    print("   • Marketing & Comunicação")
    print("   • Direito Corporativo")
    print("   • Recursos Humanos")
    print("   • Outras Categorias")
    print("=" * 50)
    
    server = HTTPServer(('localhost', 8080), WebHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Servidor parado")
        server.shutdown()
