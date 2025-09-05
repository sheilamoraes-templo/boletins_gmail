#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Execução com Variáveis de Ambiente - Boletins_gmail
==================================================

Script que configura as variáveis de ambiente e executa o visualizador.
"""

import os
import sys
import time
from datetime import datetime

def setup_environment():
    """Configura as variáveis de ambiente necessárias."""
    print("🔧 Configurando variáveis de ambiente...")
    
    # Configurar OpenRouter
    os.environ["OPENROUTER_API_KEY"] = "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"
    os.environ["OPENROUTER_MODEL"] = "google/gemini-2.5-flash"
    os.environ["OPENROUTER_BASE_URL"] = "https://openrouter.ai/api/v1"
    os.environ["OPENROUTER_REFERER"] = "https://templo.cc"
    os.environ["OPENROUTER_APP_TITLE"] = "Boletins_gmail"
    
    # Configurar Gmail
    os.environ["GMAIL_CREDENTIALS_JSON"] = "./credentials.json"
    os.environ["GMAIL_TOKEN_PICKLE"] = "./token.pickle"
    os.environ["GMAIL_SCOPES"] = "modify"
    
    print("✅ Variáveis de ambiente configuradas")

def test_ai_service():
    """Testa o serviço de IA."""
    print("🤖 Testando serviço de IA...")
    
    try:
        from services.ai_service import AIService
        
        ai_service = AIService()
        print("✅ AIService criado com sucesso")
        
        # Testar chamada simples
        test_prompt = "Responda apenas com um número entre 1 e 10."
        test_schema = {"type": "object", "properties": {"number": {"type": "number"}}, "required": ["number"]}
        
        print("🔄 Testando chamada da API...")
        response = ai_service.analyze_json(test_prompt, test_schema)
        print(f"✅ Resposta recebida: {response}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no AIService: {e}")
        return False

def test_gmail_service():
    """Testa o serviço do Gmail."""
    print("📧 Testando serviço do Gmail...")
    
    try:
        from services.gmail_service import GmailService
        
        gmail_service = GmailService()
        print("✅ GmailService criado com sucesso")
        
        # Testar busca de mensagens
        print("🔄 Testando busca de mensagens...")
        messages = gmail_service.search_messages('newer_than:7d', max_results=5)
        
        print(f"✅ {len(messages)} mensagens encontradas")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no GmailService: {e}")
        return False

def run_visualizer():
    """Executa o visualizador intermediário."""
    print("📊 Executando visualizador intermediário...")
    
    try:
        from intermediate_visualizer import IntermediateVisualizer
        
        visualizer = IntermediateVisualizer()
        
        # Coletar dados
        print("🔄 Coletando dados...")
        data = visualizer.collect_data_only()
        
        # Verificar se os dados foram coletados
        if not data or not data.get('newsletters'):
            print("⚠️ Nenhum dado coletado")
            return False
        
        # Gerar relatório HTML
        print("📄 Gerando relatório HTML...")
        html_file = visualizer.save_report(data)
        
        # Gerar dados JSON
        print("💾 Salvando dados JSON...")
        json_file = visualizer.save_json_data(data)
        
        # Mostrar resumo
        stats = data.get('collection_stats', {})
        articles_summary = data.get('articles_summary', {})
        
        print("\n📈 RESUMO:")
        print(f"  📧 Newsletters: {stats.get('newsletters_collected', 0)}")
        print(f"  📄 Artigos: {articles_summary.get('total_articles', 0)}")
        print(f"  ⏱️ Tempo: {stats.get('processing_time', 0):.2f}s")
        print(f"  ✅ Taxa de sucesso: {stats.get('success_rate', 0):.1%}")
        
        print(f"\n📂 Arquivos gerados:")
        print(f"  🌐 Relatório HTML: {html_file}")
        print(f"  📊 Dados JSON: {json_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no visualizador: {e}")
        return False

def main():
    """Função principal."""
    print("🚀 Execução com Variáveis de Ambiente - Boletins_gmail")
    print("=" * 60)
    
    start_time = time.time()
    
    try:
        # Configurar ambiente
        setup_environment()
        
        # Testar serviços
        print("\n🧪 Testando serviços...")
        
        ai_ok = test_ai_service()
        gmail_ok = test_gmail_service()
        
        if not ai_ok or not gmail_ok:
            print("❌ Alguns serviços falharam")
            return False
        
        # Executar visualizador
        print("\n📊 Executando visualizador...")
        success = run_visualizer()
        
        # Calcular tempo total
        total_time = time.time() - start_time
        
        if success:
            print(f"\n🎉 Execução concluída com sucesso em {total_time:.2f}s!")
            print("💡 Abra o arquivo HTML no navegador para visualizar os dados")
        else:
            print(f"\n❌ Execução falhou após {total_time:.2f}s")
        
        return success
        
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
