#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizador Completo - Boletins_gmail
=====================================

Baseado no sistema_boletins_ia, este visualizador mostra:
- Dados de coleta e segmentação
- Boletim completo com segmentos detalhados
- Links originais das notícias
- Relatório do processo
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

# Template HTML completo baseado no sistema_boletins_ia
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Visualizador Completo</title>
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
            max-width: 1200px;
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
        
        .link-url {
            color: #2563EB;
            text-decoration: none;
            font-size: 0.9em;
        }
        
        .link-url:hover {
            text-decoration: underline;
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
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Visualizador Completo do Pipeline</p>
        </div>
        
        <div class="controls">
            <button class="btn" onclick="runPipeline()" id="runBtn">🚀 Executar Pipeline</button>
            <button class="btn" onclick="loadResults()" id="loadBtn">📊 Carregar Resultados</button>
            <button class="btn" onclick="showRawData()" id="rawBtn">🔍 Ver Dados Brutos</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Executando pipeline...</p>
        </div>
        
        <div id="content" class="hidden">
            <!-- Conteúdo será inserido aqui -->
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
        
        function renderBulletin(data) {
            let html = '';
            
            // Estatísticas
            html += `
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number">${data.newsletters || 0}</div>
                        <div class="stat-label">Newsletters</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">${data.articles || 0}</div>
                        <div class="stat-label">Artigos</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">${data.segments || 0}</div>
                        <div class="stat-label">Segmentos</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">${data.total_time?.toFixed(2) || 0}s</div>
                        <div class="stat-label">Tempo Total</div>
                    </div>
                </div>
            `;
            
            if (data.bulletin) {
                // Resumo Executivo
                html += `
                    <div class="card">
                        <div class="kicker">Resumo Executivo</div>
                        <div class="exec-summary">
                            ${data.bulletin.executive_summary}
                        </div>
                    </div>
                `;
                
                // Segmentos
                if (data.bulletin.segments) {
                    Object.entries(data.bulletin.segments).forEach(([segmentKey, segment]) => {
                        const segmentTitle = segmentKey.replace('_', ' ').toUpperCase();
                        
                        html += `
                            <div class="segment">
                                <div class="segment-header">
                                    <div class="segment-title">${segmentTitle}</div>
                                    <div class="segment-summary">${segment.executive_summary}</div>
                                </div>
                                <div class="segment-content">
                                    <div class="kicker">Resumo Semanal</div>
                                    <p>${segment.weekly_summary}</p>
                                    
                                    ${segment.items && segment.items.length > 0 ? `
                                        <div class="kicker" style="margin-top: 20px;">Notícias e Artigos</div>
                                        ${segment.items.map(item => `
                                            <div class="item">
                                                <div class="item-title">${item.title}</div>
                                                <div class="item-insight"><strong>Insight:</strong> ${item.insight}</div>
                                                <div class="item-why"><strong>Por que importa:</strong> ${item.why_it_matters}</div>
                                            </div>
                                        `).join('')}
                                    ` : ''}
                                    
                                    ${segment.selected_links && segment.selected_links.length > 0 ? `
                                        <div class="links-section">
                                            <div class="kicker">Links Originais</div>
                                            ${segment.selected_links.map(link => `
                                                <div class="link-item">
                                                    <div class="link-title">${link.title}</div>
                                                    <a href="${link.url}" target="_blank" class="link-url">${link.url}</a>
                                                </div>
                                            `).join('')}
                                        </div>
                                    ` : ''}
                                </div>
                            </div>
                        `;
                    });
                }
                
                // Highlights
                if (data.bulletin.highlights && data.bulletin.highlights.length > 0) {
                    html += `
                        <div class="highlights">
                            <div class="kicker">⭐ Principais Destaques</div>
                            <ul>
                                ${data.bulletin.highlights.map(highlight => `<li>${highlight}</li>`).join('')}
                            </ul>
                        </div>
                    `;
                }
            }
            
            return html;
        }
        
        function runPipeline() {
            document.getElementById('runBtn').disabled = true;
            showLoading();
            
            fetch('/run_pipeline', {method: 'POST'})
            .then(response => response.json())
            .then(data => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                
                if (data.success) {
                    currentData = data;
                    document.getElementById('content').innerHTML = renderBulletin(data);
                    showContent();
                } else {
                    document.getElementById('content').innerHTML = `
                        <div class="error">
                            <p>❌ Erro: ${data.error}</p>
                        </div>
                    `;
                    showContent();
                }
            })
            .catch(error => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                document.getElementById('content').innerHTML = `
                    <div class="error">
                        <p>❌ Erro de conexão: ${error.message}</p>
                    </div>
                `;
                showContent();
            });
        }
        
        function loadResults() {
            fetch('/latest_results')
            .then(response => response.json())
            .then(data => {
                if (data.success && data.data) {
                    currentData = data.data;
                    document.getElementById('content').innerHTML = renderBulletin(data.data);
                    showContent();
                } else {
                    alert('Nenhum resultado encontrado');
                }
            })
            .catch(error => {
                alert('Erro ao carregar resultados: ' + error.message);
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
    
    def do_POST(self):
        if self.path == '/run_pipeline':
            self.handle_run_pipeline()
        else:
            self.send_response(404)
            self.end_headers()
    
    def handle_run_pipeline(self):
        try:
            print("Executando pipeline completo...")
            
            # Importar módulos
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            from services.gmail_service import GmailService
            from services.ai_service import AIService
            from agents.collection_agent import CollectionAgent
            from agents.segmentation_agent import SegmentationAgent
            from agents.reading_agent import ReadingAgent
            from agents.bulletin_agent import BulletinAgent
            from utils.logger import setup_logger
            
            logger = setup_logger("visualizador_completo")
            
            # Inicializar serviços
            gmail_service = GmailService()
            ai_service = AIService()
            
            # Inicializar agents
            collection_agent = CollectionAgent(gmail_service, ai_service, logger)
            segmentation_agent = SegmentationAgent(ai_service, logger)
            reading_agent = ReadingAgent(ai_service, logger)
            bulletin_agent = BulletinAgent(ai_service, logger)
            
            start_time = time.time()
            
            # FASE 1: COLETA
            print("Fase 1: Coleta de newsletters...")
            collection_result = collection_agent.collect_all_newsletters()
            
            if not collection_result.relevant_newsletters:
                result = {"success": False, "error": "Nenhuma newsletter coletada"}
            else:
                # FASE 2: SEGMENTAÇÃO
                print("Fase 2: Segmentação...")
                articles = []
                for newsletter in collection_result.relevant_newsletters[:5]:  # Limitar para web
                    if newsletter.extracted_articles:
                        for article in newsletter.extracted_articles[:2]:
                            articles.append({
                                "id": f"{newsletter.id}_{article.get('url', '')}",
                                "title": article.get('title', ''),
                                "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                                "source": newsletter.sender
                            })
                
                segmentation_result = segmentation_agent.segment_content_intelligently(articles)
                
                # FASE 3: LEITURA
                print("Fase 3: Leitura de artigos...")
                articles_for_reading = []
                for category, items in segmentation_result.items():
                    if items:
                        item = items[0]
                        content = item.content or ''
                        url = ''
                        if 'http' in content:
                            import re
                            url_match = re.search(r'https?://[^\s]+', content)
                            if url_match:
                                url = url_match.group(0)
                        
                        if url:
                            articles_for_reading.append({
                                'url': url,
                                'title': item.title,
                                'category': category
                            })
                
                reading_result = None
                if articles_for_reading:
                    reading_result = reading_agent.read_articles_completely(articles_for_reading)
                
                # FASE 4: BOLETIM
                print("Fase 4: Geração de boletim...")
                bulletin_items = []
                for category, items in segmentation_result.items():
                    for item in items:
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
                            'relevance': item.relevance_score
                        })
                
                bulletin_result = None
                if bulletin_items:
                    bulletin_result = bulletin_agent.generate_bulletin(bulletin_items)
                
                total_time = time.time() - start_time
                
                # Preparar resultado
                result = {
                    "success": True,
                    "total_time": total_time,
                    "newsletters": len(collection_result.relevant_newsletters),
                    "articles": len(articles),
                    "segments": len(segmentation_result)
                }
                
                if bulletin_result and bulletin_result.success:
                    result["bulletin"] = {
                        "executive_summary": bulletin_result.bulletin.executive_summary,
                        "segments": bulletin_result.bulletin.segments,
                        "highlights": bulletin_result.bulletin.highlights,
                        "total_items": bulletin_result.bulletin.total_items
                    }
                
                # Salvar resultado
                os.makedirs("outputs", exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                json_file = f"outputs/visualizador_completo_{timestamp}.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                
                print(f"Pipeline concluído em {total_time:.2f}s")
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            print(f"Erro: {e}")
            result = {"success": False, "error": str(e)}
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def handle_latest_results(self):
        try:
            if not os.path.exists("outputs"):
                result = {"success": False, "error": "Diretório outputs não encontrado"}
            else:
                files = [f for f in os.listdir("outputs") if f.startswith(('boletim_', 'web_pipeline_', 'visualizador_completo_')) and f.endswith('.json')]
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
    print("🌐 Boletins_gmail - Visualizador Completo")
    print("=" * 50)
    print("🚀 Servidor iniciando em http://localhost:8080")
    print("📋 Abra seu navegador e acesse: http://localhost:8080")
    print("=" * 50)
    
    server = HTTPServer(('localhost', 8080), WebHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Servidor parado")
        server.shutdown()
