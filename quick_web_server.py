#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Web Rápido - Boletins_gmail
===================================

Servidor HTTP simples e funcional.
"""

import os
import sys
import json
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Template HTML simples
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Boletins_gmail - Visualizador</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; }
        .btn { background: #007bff; color: white; border: none; padding: 10px 20px; margin: 10px; border-radius: 5px; cursor: pointer; }
        .btn:hover { background: #0056b3; }
        .btn:disabled { background: #ccc; cursor: not-allowed; }
        .status { background: #e9ecef; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .results { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .loading { text-align: center; padding: 20px; display: none; }
        .spinner { border: 4px solid #f3f3f3; border-top: 4px solid #007bff; border-radius: 50%; width: 40px; height: 40px; animation: spin 1s linear infinite; margin: 0 auto; }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .segment { background: white; padding: 15px; margin: 10px 0; border: 1px solid #ddd; border-radius: 5px; }
        .item { background: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 3px; }
        .error { background: #f8d7da; color: #721c24; padding: 10px; border-radius: 5px; }
        .success { background: #d4edda; color: #155724; padding: 10px; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📋 Boletins_gmail - Visualizador</h1>
        
        <div style="text-align: center;">
            <button class="btn" onclick="runPipeline()" id="runBtn">🚀 Executar Pipeline</button>
            <button class="btn" onclick="loadResults()" id="loadBtn">📊 Carregar Resultados</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Executando pipeline...</p>
        </div>
        
        <div class="status" id="status" style="display: none;">
            <h3>📊 Status</h3>
            <div id="statusContent"></div>
        </div>
        
        <div class="results" id="results" style="display: none;">
            <h3>📋 Resultados</h3>
            <div id="resultsContent"></div>
        </div>
    </div>

    <script>
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('status').style.display = 'none';
            document.getElementById('results').style.display = 'none';
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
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
                    document.getElementById('status').style.display = 'block';
                    document.getElementById('results').style.display = 'block';
                    
                    document.getElementById('statusContent').innerHTML = `
                        <div class="success">
                            <p>✅ Pipeline executado com sucesso!</p>
                            <p>⏱️ Tempo total: ${data.total_time?.toFixed(2)}s</p>
                            <p>📧 Newsletters: ${data.newsletters}</p>
                            <p>📄 Artigos: ${data.articles}</p>
                            <p>📂 Segmentos: ${data.segments}</p>
                        </div>
                    `;
                    
                    if (data.bulletin) {
                        let bulletinHtml = `
                            <h4>📋 Boletim Gerado</h4>
                            <div class="segment">
                                <h5>📝 Resumo Executivo</h5>
                                <div>${data.bulletin.executive_summary}</div>
                            </div>
                        `;
                        
                        // Mostrar segmentos detalhados
                        if (data.bulletin.segments) {
                            bulletinHtml += '<h4>📂 Segmentos Detalhados</h4>';
                            Object.entries(data.bulletin.segments).forEach(([segment, info]) => {
                                bulletinHtml += `
                                    <div class="segment">
                                        <h5>🎯 ${segment.replace('_', ' ').toUpperCase()}</h5>
                                        <p><strong>📊 Resumo do Segmento:</strong></p>
                                        <div>${info.executive_summary}</div>
                                        <p><strong>📅 Resumo Semanal:</strong></p>
                                        <div>${info.weekly_summary}</div>
                                        
                                        <h6>📰 Notícias e Artigos:</h6>
                                        ${info.items ? info.items.map(item => `
                                            <div class="item">
                                                <div><strong>📄 ${item.title}</strong></div>
                                                <div><strong>💡 Insight:</strong> ${item.insight}</div>
                                                <div><strong>🎯 Por que importa:</strong> ${item.why_it_matters}</div>
                                            </div>
                                        `).join('') : '<p>Nenhum item específico disponível</p>'}
                                        
                                        ${info.selected_links && info.selected_links.length > 0 ? `
                                            <h6>🔗 Links Originais:</h6>
                                            ${info.selected_links.map(link => `
                                                <div class="item">
                                                    <div><strong>📰 ${link.title}</strong></div>
                                                    <div><a href="${link.url}" target="_blank">🔗 ${link.url}</a></div>
                                                </div>
                                            `).join('')}
                                        ` : ''}
                                    </div>
                                `;
                            });
                        }
                        
                        // Mostrar highlights
                        if (data.bulletin.highlights && data.bulletin.highlights.length > 0) {
                            bulletinHtml += `
                                <h4>⭐ Principais Destaques</h4>
                                <div class="segment">
                                    <ul>
                                        ${data.bulletin.highlights.map(highlight => `<li>${highlight}</li>`).join('')}
                                    </ul>
                                </div>
                            `;
                        }
                        
                        // Mostrar estatísticas gerais
                        bulletinHtml += `
                            <h4>📊 Estatísticas do Processo</h4>
                            <div class="segment">
                                <p><strong>📧 Total de Newsletters:</strong> ${data.newsletters || 0}</p>
                                <p><strong>📄 Total de Artigos:</strong> ${data.articles || 0}</p>
                                <p><strong>📂 Total de Segmentos:</strong> ${data.segments || 0}</p>
                                <p><strong>📋 Total de Itens no Boletim:</strong> ${data.bulletin.total_items || 0}</p>
                                <p><strong>⏱️ Tempo Total de Processamento:</strong> ${data.total_time?.toFixed(2) || 0} segundos</p>
                            </div>
                        `;
                        
                        document.getElementById('resultsContent').innerHTML = bulletinHtml;
                    }
                } else {
                    document.getElementById('status').style.display = 'block';
                    document.getElementById('statusContent').innerHTML = `
                        <div class="error">
                            <p>❌ Erro: ${data.error}</p>
                        </div>
                    `;
                }
            })
            .catch(error => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                document.getElementById('status').style.display = 'block';
                document.getElementById('statusContent').innerHTML = `
                    <div class="error">
                        <p>❌ Erro de conexão: ${error.message}</p>
                    </div>
                `;
            });
        }
        
        function loadResults() {
            fetch('/latest_results')
            .then(response => response.json())
            .then(data => {
                if (data.success && data.data) {
                    document.getElementById('status').style.display = 'block';
                    document.getElementById('results').style.display = 'block';
                    
                    const d = data.data;
                    document.getElementById('statusContent').innerHTML = `
                        <div class="success">
                            <p>📊 Últimos resultados carregados</p>
                            <p>📧 Newsletters: ${d.newsletters || 0}</p>
                            <p>📄 Artigos: ${d.articles || 0}</p>
                            <p>📂 Segmentos: ${d.segments || 0}</p>
                        </div>
                    `;
                    
                    if (d.bulletin) {
                        let bulletinHtml = `
                            <h4>📋 Boletim Completo</h4>
                            <div class="segment">
                                <h5>📝 Resumo Executivo</h5>
                                <div>${d.bulletin.executive_summary}</div>
                            </div>
                        `;
                        
                        // Mostrar segmentos detalhados
                        if (d.bulletin.segments) {
                            bulletinHtml += '<h4>📂 Segmentos Detalhados</h4>';
                            Object.entries(d.bulletin.segments).forEach(([segment, info]) => {
                                bulletinHtml += `
                                    <div class="segment">
                                        <h5>🎯 ${segment.replace('_', ' ').toUpperCase()}</h5>
                                        <p><strong>📊 Resumo do Segmento:</strong></p>
                                        <div>${info.executive_summary}</div>
                                        <p><strong>📅 Resumo Semanal:</strong></p>
                                        <div>${info.weekly_summary}</div>
                                        
                                        <h6>📰 Notícias e Artigos:</h6>
                                        ${info.items ? info.items.map(item => `
                                            <div class="item">
                                                <div><strong>📄 ${item.title}</strong></div>
                                                <div><strong>💡 Insight:</strong> ${item.insight}</div>
                                                <div><strong>🎯 Por que importa:</strong> ${item.why_it_matters}</div>
                                            </div>
                                        `).join('') : '<p>Nenhum item específico disponível</p>'}
                                        
                                        ${info.selected_links && info.selected_links.length > 0 ? `
                                            <h6>🔗 Links Originais:</h6>
                                            ${info.selected_links.map(link => `
                                                <div class="item">
                                                    <div><strong>📰 ${link.title}</strong></div>
                                                    <div><a href="${link.url}" target="_blank">🔗 ${link.url}</a></div>
                                                </div>
                                            `).join('')}
                                        ` : ''}
                                    </div>
                                `;
                            });
                        }
                        
                        // Mostrar highlights
                        if (d.bulletin.highlights && d.bulletin.highlights.length > 0) {
                            bulletinHtml += `
                                <h4>⭐ Principais Destaques</h4>
                                <div class="segment">
                                    <ul>
                                        ${d.bulletin.highlights.map(highlight => `<li>${highlight}</li>`).join('')}
                                    </ul>
                                </div>
                            `;
                        }
                        
                        // Mostrar estatísticas gerais
                        bulletinHtml += `
                            <h4>📊 Estatísticas do Processo</h4>
                            <div class="segment">
                                <p><strong>📧 Total de Newsletters:</strong> ${d.newsletters || 0}</p>
                                <p><strong>📄 Total de Artigos:</strong> ${d.articles || 0}</p>
                                <p><strong>📂 Total de Segmentos:</strong> ${d.segments || 0}</p>
                                <p><strong>📋 Total de Itens no Boletim:</strong> ${d.bulletin.total_items || 0}</p>
                                <p><strong>⏱️ Tempo Total de Processamento:</strong> ${d.total_time?.toFixed(2) || 0} segundos</p>
                            </div>
                        `;
                        
                        document.getElementById('resultsContent').innerHTML = bulletinHtml;
                    }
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
            print("Executando pipeline...")
            
            # Importar módulos
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            from services.gmail_service import GmailService
            from services.ai_service import AIService
            from agents.collection_agent import CollectionAgent
            from agents.segmentation_agent import SegmentationAgent
            from agents.reading_agent import ReadingAgent
            from agents.bulletin_agent import BulletinAgent
            from utils.logger import setup_logger
            
            logger = setup_logger("web_pipeline")
            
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
            collection_result = collection_agent.collect_all_newsletters()
            
            if not collection_result.relevant_newsletters:
                result = {"success": False, "error": "Nenhuma newsletter coletada"}
            else:
                # FASE 2: SEGMENTAÇÃO
                articles = []
                for newsletter in collection_result.relevant_newsletters[:3]:  # Limitar para web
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
                json_file = f"outputs/web_pipeline_{timestamp}.json"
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
                files = [f for f in os.listdir("outputs") if f.startswith(('boletim_', 'web_pipeline_')) and f.endswith('.json')]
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
    print("🌐 Boletins_gmail - Servidor Web Rápido")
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
