#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Web Corrigido - Boletins_gmail
======================================

Servidor HTTP com melhor tratamento de erros e logs.
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Template HTML melhorado
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Visualizador</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 8px;
            font-size: 1.1em;
            cursor: pointer;
            margin: 10px;
            transition: transform 0.2s;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .status {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
            border-left: 4px solid #667eea;
        }
        .results {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
        }
        .loading {
            text-align: center;
            padding: 20px;
            display: none;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .segment {
            background: white;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            border: 1px solid #e9ecef;
        }
        .item {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            border: 1px solid #e9ecef;
        }
        .item-title {
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        .item-content {
            color: #666;
            font-size: 0.9em;
        }
        .debug {
            background: #2d3748;
            color: #e2e8f0;
            border-radius: 10px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            margin: 20px 0;
            max-height: 200px;
            overflow-y: auto;
        }
        .error {
            background: #fed7d7;
            color: #c53030;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
        }
        .success {
            background: #c6f6d5;
            color: #22543d;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Visualizador Web do Pipeline Completo</p>
        </div>
        
        <div style="text-align: center;">
            <button class="btn" onclick="runPipeline()" id="runBtn">🚀 Executar Pipeline</button>
            <button class="btn" onclick="loadResults()" id="loadBtn">📊 Carregar Resultados</button>
            <button class="btn" onclick="testConnection()" id="testBtn">🔧 Testar Conexão</button>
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
        
        <div class="debug" id="debug" style="display: none;">
            <h4>🔍 Debug</h4>
            <div id="debugContent"></div>
        </div>
    </div>

    <script>
        function addDebug(message) {
            const debugDiv = document.getElementById('debug');
            const debugContent = document.getElementById('debugContent');
            debugDiv.style.display = 'block';
            debugContent.innerHTML += '<div>' + new Date().toLocaleTimeString() + ': ' + message + '</div>';
            debugContent.scrollTop = debugContent.scrollHeight;
        }
        
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('status').style.display = 'none';
            document.getElementById('results').style.display = 'none';
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
        }
        
        function testConnection() {
            addDebug('Testando conexão com servidor...');
            fetch('/test')
            .then(response => {
                addDebug('Resposta do servidor: ' + response.status);
                return response.text();
            })
            .then(data => {
                addDebug('Dados recebidos: ' + data.substring(0, 100) + '...');
                alert('Conexão OK! Servidor funcionando.');
            })
            .catch(error => {
                addDebug('Erro na conexão: ' + error.message);
                alert('Erro na conexão: ' + error.message);
            });
        }
        
        function runPipeline() {
            document.getElementById('runBtn').disabled = true;
            showLoading();
            addDebug('Iniciando execução do pipeline...');
            
            fetch('/run_pipeline', {method: 'POST'})
            .then(response => {
                addDebug('Resposta recebida: ' + response.status);
                return response.json();
            })
            .then(data => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                addDebug('Pipeline executado. Sucesso: ' + data.success);
                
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
                        addDebug('Gerando visualização do boletim...');
                        let bulletinHtml = `
                            <h4>📋 Boletim Gerado</h4>
                            <div class="segment">
                                <h5>Resumo Executivo</h5>
                                <div>${data.bulletin.executive_summary}</div>
                            </div>
                        `;
                        
                        if (data.bulletin.segments) {
                            bulletinHtml += '<h4>📂 Segmentos:</h4>';
                            Object.entries(data.bulletin.segments).forEach(([segment, info]) => {
                                bulletinHtml += `
                                    <div class="segment">
                                        <h5>${segment.replace('_', ' ').toUpperCase()}</h5>
                                        <p><strong>Resumo:</strong> ${info.executive_summary}</p>
                                        <p><strong>Resumo Semanal:</strong> ${info.weekly_summary}</p>
                                        ${info.items ? info.items.map(item => `
                                            <div class="item">
                                                <div class="item-title">${item.title}</div>
                                                <div class="item-content">${item.insight}</div>
                                                <div class="item-content"><strong>Por que importa:</strong> ${item.why_it_matters}</div>
                                            </div>
                                        `).join('') : ''}
                                    </div>
                                `;
                            });
                        }
                        
                        document.getElementById('resultsContent').innerHTML = bulletinHtml;
                        addDebug('Boletim exibido com sucesso');
                    }
                } else {
                    document.getElementById('status').style.display = 'block';
                    document.getElementById('statusContent').innerHTML = `
                        <div class="error">
                            <p>❌ Erro: ${data.error}</p>
                        </div>
                    `;
                    addDebug('Erro no pipeline: ' + data.error);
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
                addDebug('Erro de conexão: ' + error.message);
            });
        }
        
        function loadResults() {
            addDebug('Carregando últimos resultados...');
            fetch('/latest_results')
            .then(response => {
                addDebug('Resposta de latest_results: ' + response.status);
                return response.json();
            })
            .then(data => {
                addDebug('Dados carregados. Sucesso: ' + data.success);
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
                        document.getElementById('resultsContent').innerHTML = `
                            <h4>📋 Boletim</h4>
                            <div class="segment">
                                <div>${d.bulletin.executive_summary}</div>
                            </div>
                        `;
                        addDebug('Boletim carregado e exibido');
                    }
                } else {
                    addDebug('Nenhum resultado encontrado');
                    alert('Nenhum resultado encontrado');
                }
            })
            .catch(error => {
                addDebug('Erro ao carregar resultados: ' + error.message);
                alert('Erro ao carregar resultados: ' + error.message);
            });
        }
        
        // Carregar resultados automaticamente ao abrir a página
        window.onload = function() {
            addDebug('Página carregada, testando conexão...');
            testConnection();
            loadResults();
        };
    </script>
</body>
</html>
"""

class WebHandler(BaseHTTPRequestHandler):
    """Handler para requisições HTTP com logs melhorados."""
    
    def log_message(self, format, *args):
        """Log personalizado."""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")
    
    def do_GET(self):
        """Processa requisições GET."""
        print(f"GET {self.path}")
        
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))
        elif self.path == '/latest_results':
            self.handle_latest_results()
        elif self.path == '/test':
            self.handle_test()
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        """Processa requisições POST."""
        print(f"POST {self.path}")
        
        if self.path == '/run_pipeline':
            self.handle_run_pipeline()
        else:
            self.send_response(404)
            self.end_headers()
    
    def handle_test(self):
        """Teste de conexão."""
        result = {"status": "OK", "message": "Servidor funcionando", "timestamp": datetime.now().isoformat()}
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def handle_run_pipeline(self):
        """Executa o pipeline completo."""
        try:
            print("Iniciando execução do pipeline...")
            
            # Importar aqui para evitar problemas de inicialização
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
            print("Fase 1: Coleta de newsletters...")
            collection_result = collection_agent.collect_all_newsletters()
            collection_time = time.time() - start_time
            
            if not collection_result.relevant_newsletters:
                result = {
                    "success": False,
                    "error": "Nenhuma newsletter coletada"
                }
            else:
                # FASE 2: SEGMENTAÇÃO
                print("Fase 2: Segmentação...")
                segmentation_start = time.time()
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
                segmentation_time = time.time() - segmentation_start
                
                # FASE 3: LEITURA
                print("Fase 3: Leitura de artigos...")
                reading_start = time.time()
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
                reading_time = time.time() - reading_start
                
                # FASE 4: BOLETIM
                print("Fase 4: Geração de boletim...")
                bulletin_start = time.time()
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
                bulletin_time = time.time() - bulletin_start
                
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
                
                print(f"Pipeline concluído em {total_time:.2f}s. Resultado salvo em {json_file}")
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            print(f"Erro no pipeline: {e}")
            result = {
                "success": False,
                "error": str(e)
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def handle_latest_results(self):
        """Carrega os últimos resultados."""
        try:
            print("Carregando últimos resultados...")
            
            if not os.path.exists("outputs"):
                result = {"success": False, "error": "Diretório outputs não encontrado"}
            else:
                files = [f for f in os.listdir("outputs") if f.startswith(('boletim_', 'web_pipeline_')) and f.endswith('.json')]
                if not files:
                    result = {"success": False, "error": "Nenhum resultado encontrado"}
                else:
                    latest_file = max(files, key=lambda f: os.path.getctime(os.path.join("outputs", f)))
                    print(f"Carregando arquivo: {latest_file}")
                    
                    with open(os.path.join("outputs", latest_file), 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    result = {
                        "success": True,
                        "data": data
                    }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            print(f"Erro ao carregar resultados: {e}")
            result = {
                "success": False,
                "error": str(e)
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))

def main():
    """Inicia o servidor web."""
    print("🌐 Boletins_gmail - Visualizador Web Corrigido")
    print("=" * 50)
    print("🚀 Servidor iniciando em http://localhost:8080")
    print("📋 Abra seu navegador e acesse: http://localhost:8080")
    print("=" * 50)
    print("💡 Pressione Ctrl+C para parar o servidor")
    print("=" * 50)
    
    server = HTTPServer(('localhost', 8080), WebHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Servidor parado pelo usuário")
        server.shutdown()

if __name__ == "__main__":
    main()
