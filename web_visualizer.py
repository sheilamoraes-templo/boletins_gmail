#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizador Web - Boletins_gmail
=================================

Servidor web para visualizar o pipeline completo em localhost.
"""

import os
import sys
import json
import logging
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request
import threading
import time

# Configurar variáveis de ambiente
os.environ['OPENROUTER_API_KEY'] = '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'
os.environ['OPENROUTER_MODEL'] = 'google/gemini-2.5-flash'
os.environ['GMAIL_CREDENTIALS_JSON'] = './credentials.json'

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent
from agents.segmentation_agent import SegmentationAgent
from agents.reading_agent import ReadingAgent
from agents.bulletin_agent import BulletinAgent
from utils.logger import setup_logger

app = Flask(__name__)

# Template HTML
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletins_gmail - Visualizador Web</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .header h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            color: #666;
            font-size: 1.2em;
        }
        
        .controls {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 8px;
            font-size: 1.1em;
            cursor: pointer;
            margin: 5px;
            transition: transform 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .status {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        
        .status h3 {
            color: #667eea;
            margin-bottom: 15px;
        }
        
        .phase {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #667eea;
        }
        
        .phase.running {
            border-left-color: #28a745;
            background: #d4edda;
        }
        
        .phase.error {
            border-left-color: #dc3545;
            background: #f8d7da;
        }
        
        .phase.completed {
            border-left-color: #17a2b8;
            background: #d1ecf1;
        }
        
        .results {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        
        .results h3 {
            color: #667eea;
            margin-bottom: 15px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .stat-card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            border: 2px solid #e9ecef;
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            color: #666;
            margin-top: 5px;
        }
        
        .segment {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin: 15px 0;
            border: 1px solid #e9ecef;
        }
        
        .segment h4 {
            color: #667eea;
            margin-bottom: 10px;
        }
        
        .item {
            background: white;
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
        
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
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
        
        .log {
            background: #2d3748;
            color: #e2e8f0;
            border-radius: 10px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            max-height: 300px;
            overflow-y: auto;
            margin-top: 15px;
        }
        
        .log-entry {
            margin: 2px 0;
        }
        
        .log-info { color: #63b3ed; }
        .log-success { color: #68d391; }
        .log-warning { color: #f6e05e; }
        .log-error { color: #fc8181; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Boletins_gmail</h1>
            <p>Visualizador Web do Pipeline Completo</p>
        </div>
        
        <div class="controls">
            <h3>🎮 Controles</h3>
            <button class="btn" onclick="runPipeline()" id="runBtn">🚀 Executar Pipeline</button>
            <button class="btn" onclick="loadLatestResults()" id="loadBtn">📊 Carregar Últimos Resultados</button>
            <button class="btn" onclick="clearResults()" id="clearBtn">🗑️ Limpar</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Executando pipeline...</p>
        </div>
        
        <div class="status" id="status" style="display: none;">
            <h3>📊 Status do Pipeline</h3>
            <div id="phases"></div>
        </div>
        
        <div class="results" id="results" style="display: none;">
            <h3>📋 Resultados</h3>
            <div id="stats"></div>
            <div id="bulletin"></div>
        </div>
        
        <div class="log" id="log" style="display: none;">
            <h4>📝 Log de Execução</h4>
            <div id="logContent"></div>
        </div>
    </div>

    <script>
        let pipelineRunning = false;
        let logEntries = [];
        
        function addLogEntry(message, type = 'info') {
            const timestamp = new Date().toLocaleTimeString();
            logEntries.push({timestamp, message, type});
            updateLogDisplay();
        }
        
        function updateLogDisplay() {
            const logContent = document.getElementById('logContent');
            logContent.innerHTML = logEntries.map(entry => 
                `<div class="log-entry log-${entry.type}">[${entry.timestamp}] ${entry.message}</div>`
            ).join('');
            logContent.scrollTop = logContent.scrollHeight;
        }
        
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('status').style.display = 'none';
            document.getElementById('results').style.display = 'none';
            document.getElementById('log').style.display = 'block';
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
        }
        
        function updatePhase(phaseName, status, message = '') {
            const phasesDiv = document.getElementById('phases');
            const phaseDiv = document.createElement('div');
            phaseDiv.className = `phase ${status}`;
            phaseDiv.innerHTML = `
                <strong>${phaseName}</strong>
                ${message ? `<br><small>${message}</small>` : ''}
            `;
            phasesDiv.appendChild(phaseDiv);
        }
        
        function runPipeline() {
            if (pipelineRunning) return;
            
            pipelineRunning = true;
            document.getElementById('runBtn').disabled = true;
            logEntries = [];
            
            showLoading();
            addLogEntry('Iniciando pipeline completo...', 'info');
            
            fetch('/run_pipeline', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                pipelineRunning = false;
                
                if (data.success) {
                    addLogEntry('Pipeline executado com sucesso!', 'success');
                    displayResults(data);
                } else {
                    addLogEntry('Pipeline falhou: ' + data.error, 'error');
                }
            })
            .catch(error => {
                hideLoading();
                document.getElementById('runBtn').disabled = false;
                pipelineRunning = false;
                addLogEntry('Erro: ' + error.message, 'error');
            });
        }
        
        function displayResults(data) {
            document.getElementById('status').style.display = 'block';
            document.getElementById('results').style.display = 'block';
            
            // Limpar fases anteriores
            document.getElementById('phases').innerHTML = '';
            
            // Mostrar fases
            if (data.phases) {
                Object.entries(data.phases).forEach(([phase, info]) => {
                    const status = info.success ? 'completed' : 'error';
                    const message = info.success ? 
                        `Tempo: ${info.processing_time?.toFixed(2)}s` : 
                        info.error || 'Erro desconhecido';
                    updatePhase(phase, status, message);
                });
            }
            
            // Mostrar estatísticas
            const statsDiv = document.getElementById('stats');
            statsDiv.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number">${data.total_time?.toFixed(2) || 0}</div>
                        <div class="stat-label">Tempo Total (s)</div>
                    </div>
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
                </div>
            `;
            
            // Mostrar boletim
            if (data.bulletin) {
                const bulletinDiv = document.getElementById('bulletin');
                bulletinDiv.innerHTML = `
                    <h4>📋 Boletim Gerado</h4>
                    <div class="segment">
                        <h5>Resumo Executivo</h5>
                        <p>${data.bulletin.executive_summary || 'Não disponível'}</p>
                    </div>
                    ${Object.entries(data.bulletin.segments || {}).map(([segment, info]) => `
                        <div class="segment">
                            <h4>${segment.replace('_', ' ').toUpperCase()}</h4>
                            <p><strong>Resumo:</strong> ${info.executive_summary || 'Não disponível'}</p>
                            <p><strong>Resumo Semanal:</strong> ${info.weekly_summary || 'Não disponível'}</p>
                            <h5>Itens Destacados:</h5>
                            ${(info.items || []).map(item => `
                                <div class="item">
                                    <div class="item-title">${item.title}</div>
                                    <div class="item-content">${item.insight}</div>
                                    <div class="item-content"><strong>Por que importa:</strong> ${item.why_it_matters}</div>
                                </div>
                            `).join('')}
                        </div>
                    `).join('')}
                `;
            }
        }
        
        function loadLatestResults() {
            fetch('/latest_results')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    displayResults(data);
                    addLogEntry('Últimos resultados carregados', 'success');
                } else {
                    addLogEntry('Nenhum resultado encontrado', 'warning');
                }
            })
            .catch(error => {
                addLogEntry('Erro ao carregar resultados: ' + error.message, 'error');
            });
        }
        
        function clearResults() {
            document.getElementById('status').style.display = 'none';
            document.getElementById('results').style.display = 'none';
            document.getElementById('log').style.display = 'none';
            logEntries = [];
        }
        
        // Carregar resultados iniciais se existirem
        window.onload = function() {
            loadLatestResults();
        };
    </script>
</body>
</html>
"""

class WebVisualizer:
    """Visualizador web do pipeline."""
    
    def __init__(self):
        self.logger = setup_logger("web_visualizer")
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
        
        self.logger.info("🌐 Visualizador web inicializado")

@app.route('/')
def index():
    """Página principal."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/run_pipeline', methods=['POST'])
def run_pipeline():
    """Executa o pipeline completo."""
    try:
        visualizer = WebVisualizer()
        
        # Executar pipeline em thread separada
        def run_pipeline_thread():
            try:
                start_time = time.time()
                
                # FASE 1: COLETA
                collection_result = visualizer.collection_agent.collect_all_newsletters()
                collection_time = time.time() - start_time
                
                if not collection_result.relevant_newsletters:
                    return {
                        "success": False,
                        "error": "Nenhuma newsletter coletada"
                    }
                
                # FASE 2: SEGMENTAÇÃO
                segmentation_start = time.time()
                articles = []
                for newsletter in collection_result.relevant_newsletters[:10]:  # Limitar para web
                    if newsletter.extracted_articles:
                        for article in newsletter.extracted_articles[:2]:
                            articles.append({
                                "id": f"{newsletter.id}_{article.get('url', '')}",
                                "title": article.get('title', ''),
                                "content": article.get('subtitle', '') + ' ' + article.get('url', ''),
                                "source": newsletter.sender
                            })
                
                segmentation_result = visualizer.segmentation_agent.segment_content_intelligently(articles)
                segmentation_time = time.time() - segmentation_start
                
                # FASE 3: LEITURA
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
                    reading_result = visualizer.reading_agent.read_articles_completely(articles_for_reading)
                reading_time = time.time() - reading_start
                
                # FASE 4: BOLETIM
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
                    bulletin_result = visualizer.bulletin_agent.generate_bulletin(bulletin_items)
                bulletin_time = time.time() - bulletin_start
                
                total_time = time.time() - start_time
                
                # Preparar resultado
                result = {
                    "success": True,
                    "total_time": total_time,
                    "newsletters": len(collection_result.relevant_newsletters),
                    "articles": len(articles),
                    "segments": len(segmentation_result),
                    "phases": {
                        "collection": {
                            "success": True,
                            "processing_time": collection_time
                        },
                        "segmentation": {
                            "success": True,
                            "processing_time": segmentation_time
                        },
                        "reading": {
                            "success": reading_result is not None,
                            "processing_time": reading_time
                        },
                        "bulletin": {
                            "success": bulletin_result is not None and bulletin_result.success,
                            "processing_time": bulletin_time
                        }
                    }
                }
                
                if bulletin_result and bulletin_result.success:
                    result["bulletin"] = {
                        "executive_summary": bulletin_result.bulletin.executive_summary,
                        "segments": bulletin_result.bulletin.segments,
                        "highlights": bulletin_result.bulletin.highlights,
                        "total_items": bulletin_result.bulletin.total_items
                    }
                
                # Salvar resultado
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                json_file = os.path.join(visualizer.output_dir, f"web_pipeline_{timestamp}.json")
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                
                return result
                
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }
        
        # Executar pipeline
        result = run_pipeline_thread()
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })

@app.route('/latest_results')
def latest_results():
    """Carrega os últimos resultados."""
    try:
        output_dir = "outputs"
        if not os.path.exists(output_dir):
            return jsonify({"success": False, "error": "Diretório outputs não encontrado"})
        
        # Buscar arquivo mais recente
        files = [f for f in os.listdir(output_dir) if f.startswith(('boletim_', 'web_pipeline_')) and f.endswith('.json')]
        if not files:
            return jsonify({"success": False, "error": "Nenhum resultado encontrado"})
        
        latest_file = max(files, key=lambda f: os.path.getctime(os.path.join(output_dir, f)))
        
        with open(os.path.join(output_dir, latest_file), 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify({
            "success": True,
            "data": data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })

def main():
    """Inicia o servidor web."""
    print("🌐 Iniciando Visualizador Web - Boletins_gmail")
    print("=" * 50)
    print("🚀 Servidor iniciando em http://localhost:5000")
    print("📋 Abra seu navegador e acesse: http://localhost:5000")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == "__main__":
    main()
