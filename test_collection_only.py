#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste de Coleta Apenas - Boletins_gmail
=======================================

Script que testa apenas a coleta de newsletters, sem processamento de IA.
Útil para verificar se a integração com Gmail está funcionando.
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

def test_gmail_connection():
    """Testa a conexão com Gmail API."""
    try:
        logger.info("🔍 Testando conexão com Gmail API...")
        
        # Verificar credenciais
        credentials_path = os.environ.get("GMAIL_CREDENTIALS_JSON", "./credentials.json")
        if not os.path.exists(credentials_path):
            logger.error(f"❌ Arquivo de credenciais não encontrado: {credentials_path}")
            return False
        
        # Importar e testar Gmail Service
        from services.gmail_service import GmailService
        
        gmail_service = GmailService()
        logger.info("✅ GmailService criado com sucesso")
        
        # Testar busca de mensagens
        logger.info("📧 Testando busca de mensagens...")
        messages = gmail_service.search_messages('newer_than:7d', max_results=5)
        
        logger.info(f"✅ Conexão com Gmail OK - {len(messages)} mensagens encontradas")
        
        # Testar obtenção de uma mensagem
        if messages:
            logger.info("📄 Testando obtenção de mensagem...")
            message = gmail_service.get_message(messages[0]['id'])
            logger.info(f"✅ Mensagem obtida com sucesso - ID: {message.get('id', 'N/A')}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro na conexão com Gmail: {e}")
        return False

def test_collection_agent():
    """Testa o Collection Agent sem IA."""
    try:
        logger.info("📧 Testando Collection Agent...")
        
        # Configurar variáveis de ambiente mínimas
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
        logger.info("🔄 Executando coleta de newsletters...")
        result = collection_agent.collect_all_newsletters()
        
        # Mostrar resultados
        logger.info("📊 Resultados da coleta:")
        logger.info(f"  - Emails processados: {result.total_emails_processed}")
        logger.info(f"  - Newsletters coletadas: {len(result.relevant_newsletters)}")
        logger.info(f"  - Tempo de processamento: {result.processing_time:.2f}s")
        logger.info(f"  - Taxa de sucesso: {result.success_rate:.2%}")
        
        if result.errors:
            logger.warning(f"⚠️ Erros encontrados: {len(result.errors)}")
            for error in result.errors[:3]:  # Mostrar apenas os primeiros 3
                logger.warning(f"  - {error}")
        
        # Mostrar exemplos de newsletters
        if result.relevant_newsletters:
            logger.info("📋 Exemplos de newsletters:")
            for i, newsletter in enumerate(result.relevant_newsletters[:3]):
                articles_count = len(newsletter.extracted_articles or [])
                logger.info(f"  {i+1}. {newsletter.subject[:60]}... ({articles_count} artigos)")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro no Collection Agent: {e}")
        return False

def test_intermediate_visualizer():
    """Testa o visualizador intermediário."""
    try:
        logger.info("📊 Testando visualizador intermediário...")
        
        from intermediate_visualizer import IntermediateVisualizer
        
        visualizer = IntermediateVisualizer()
        
        # Coletar dados
        logger.info("🔄 Coletando dados para visualização...")
        data = visualizer.collect_data_only()
        
        # Salvar relatório
        logger.info("📄 Gerando relatório...")
        html_file = visualizer.save_report(data)
        json_file = visualizer.save_json_data(data)
        
        logger.info(f"✅ Relatório gerado: {html_file}")
        logger.info(f"✅ Dados salvos: {json_file}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro no visualizador: {e}")
        return False

def main():
    """Função principal de teste."""
    print("🚀 Teste de Coleta Apenas - Boletins_gmail")
    print("=" * 50)
    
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
        ("Conexão Gmail", test_gmail_connection),
        ("Collection Agent", test_collection_agent),
        ("Visualizador Intermediário", test_intermediate_visualizer)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Executando: {test_name}")
        print("-" * 30)
        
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
    print("=" * 30)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"  {test_name}: {status}")
    
    print(f"\n🎯 Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 Todos os testes passaram! O sistema de coleta está funcionando.")
        print("💡 Próximo passo: Corrigir problemas de IA para segmentação")
    else:
        print("⚠️ Alguns testes falharam. Verifique os erros acima.")
        print("💡 Foque em corrigir os problemas de conexão primeiro")
    
    return passed == total

if __name__ == "__main__":
    main()
