#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste do Visualizador Intermediário - Boletins_gmail
===================================================

Script para testar o visualizador intermediário que mostra
os dados coletados ANTES da geração dos boletins.
"""

import os
import sys
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_intermediate_visualizer():
    """Testa o visualizador intermediário."""
    try:
        logger.info("🔍 Testando visualizador intermediário...")
        
        # Verificar se o arquivo existe
        if not os.path.exists("intermediate_visualizer.py"):
            logger.error("❌ Arquivo intermediate_visualizer.py não encontrado")
            return False
        
        # Importar visualizador
        from intermediate_visualizer import IntermediateVisualizer
        
        # Criar visualizador
        visualizer = IntermediateVisualizer()
        logger.info("✅ Visualizador criado com sucesso")
        
        # Coletar dados
        logger.info("📊 Coletando dados...")
        data = visualizer.collect_data_only()
        
        # Verificar se os dados foram coletados
        if not data or not data.get('newsletters'):
            logger.warning("⚠️ Nenhum dado coletado")
            return False
        
        logger.info(f"✅ Dados coletados: {len(data['newsletters'])} newsletters")
        
        # Gerar relatório HTML
        logger.info("📄 Gerando relatório HTML...")
        html_file = visualizer.save_report(data)
        
        # Verificar se o arquivo foi criado
        if not os.path.exists(html_file):
            logger.error("❌ Arquivo HTML não foi criado")
            return False
        
        logger.info(f"✅ Relatório HTML gerado: {html_file}")
        
        # Gerar dados JSON
        logger.info("💾 Salvando dados JSON...")
        json_file = visualizer.save_json_data(data)
        
        # Verificar se o arquivo foi criado
        if not os.path.exists(json_file):
            logger.error("❌ Arquivo JSON não foi criado")
            return False
        
        logger.info(f"✅ Dados JSON salvos: {json_file}")
        
        # Mostrar estatísticas
        stats = data.get('collection_stats', {})
        articles_summary = data.get('articles_summary', {})
        
        logger.info("📈 Estatísticas coletadas:")
        logger.info(f"  - Newsletters: {stats.get('newsletters_collected', 0)}")
        logger.info(f"  - Artigos: {articles_summary.get('total_articles', 0)}")
        logger.info(f"  - Tempo: {stats.get('processing_time', 0):.2f}s")
        logger.info(f"  - Taxa de sucesso: {stats.get('success_rate', 0):.1%}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro no visualizador: {e}")
        return False

def test_simple_orchestrator():
    """Testa o orquestrador simplificado."""
    try:
        logger.info("🔍 Testando orquestrador simplificado...")
        
        # Verificar se o arquivo existe
        if not os.path.exists("simple_orchestrator.py"):
            logger.error("❌ Arquivo simple_orchestrator.py não encontrado")
            return False
        
        # Importar orquestrador
        from simple_orchestrator import SimpleOrchestrator
        
        # Criar orquestrador
        orchestrator = SimpleOrchestrator()
        logger.info("✅ Orquestrador criado com sucesso")
        
        # Executar coleta
        logger.info("📊 Executando coleta...")
        result = orchestrator.run_collection_only()
        
        # Verificar resultado
        if not result.success:
            logger.error("❌ Orquestração falhou")
            return False
        
        logger.info("✅ Orquestração executada com sucesso")
        
        # Mostrar resumo
        orchestrator.log_summary(result)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro no orquestrador: {e}")
        return False

def test_collection_agent_direct():
    """Testa o Collection Agent diretamente."""
    try:
        logger.info("🔍 Testando Collection Agent diretamente...")
        
        # Configurar variáveis de ambiente
        os.environ["OPENROUTER_API_KEY"] = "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"
        os.environ["OPENROUTER_MODEL"] = "google/gemini-2.5-flash"
        
        # Importar serviços
        from services.gmail_service import GmailService
        from services.ai_service import AIService
        from agents.collection_agent import CollectionAgent
        
        # Criar serviços
        gmail_service = GmailService()
        ai_service = AIService()
        
        # Criar Collection Agent
        collection_agent = CollectionAgent(gmail_service, ai_service, logger)
        
        # Executar coleta
        logger.info("📧 Executando coleta de newsletters...")
        result = collection_agent.collect_all_newsletters()
        
        # Verificar resultado
        if result.total_emails_processed == 0:
            logger.warning("⚠️ Nenhum email processado")
            return False
        
        logger.info(f"✅ Coleta executada: {len(result.relevant_newsletters)} newsletters")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro no Collection Agent: {e}")
        return False

def main():
    """Função principal de teste."""
    print("🚀 Teste do Visualizador Intermediário - Boletins_gmail")
    print("=" * 60)
    
    # Verificar configurações
    logger.info("🔍 Verificando configurações...")
    
    # Gmail
    gmail_creds = os.environ.get("GMAIL_CREDENTIALS_JSON", "./credentials.json")
    if not os.path.exists(gmail_creds):
        logger.error(f"❌ Arquivo de credenciais não encontrado: {gmail_creds}")
        logger.info("💡 Dica: Configure GMAIL_CREDENTIALS_JSON ou coloque credentials.json na raiz")
        return False
    
    logger.info("✅ Configurações verificadas")
    
    # Executar testes
    tests = [
        ("Collection Agent Direto", test_collection_agent_direct),
        ("Orquestrador Simplificado", test_simple_orchestrator),
        ("Visualizador Intermediário", test_intermediate_visualizer)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Executando: {test_name}")
        print("-" * 40)
        
        try:
            success = test_func()
            results.append((test_name, success))
            
            if success:
                print(f"✅ {test_name}: PASSOU")
            else:
                print(f"❌ {test_name}: FALHOU")
                
        except Exception as e:
            print(f"❌ {test_name}: ERRO - {e}")
            results.append((test_name, False))
    
    # Resumo final
    print("\n📊 RESUMO DOS TESTES:")
    print("=" * 40)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"  {test_name}: {status}")
    
    print(f"\n🎯 Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 Todos os testes passaram!")
        print("💡 O visualizador intermediário está funcionando corretamente")
        print("📂 Verifique os arquivos gerados na pasta 'outputs/'")
    else:
        print("⚠️ Alguns testes falharam. Verifique os erros acima.")
        print("💡 Foque em corrigir os problemas de conexão primeiro")
    
    return passed == total

if __name__ == "__main__":
    main()
