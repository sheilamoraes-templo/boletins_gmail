#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Teste de Coleta
===============================

Script para testar a coleta de newsletters e verificar se todos os Agents estão funcionando.
"""

import asyncio
import logging
import os
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_collection():
    """Testa a coleta de newsletters."""
    try:
        # Definir variáveis de ambiente
        os.environ["OPENROUTER_API_KEY"] = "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"
        os.environ["OPENROUTER_MODEL"] = "google/gemini-2.5-flash"
        os.environ["OPENROUTER_REFERER"] = "https://templo.cc"
        os.environ["OPENROUTER_APP_TITLE"] = "Boletins_gmail"
        
        # Verificar variáveis de ambiente
        logger.info("🔍 Verificando configurações...")
        
        # Gmail
        gmail_creds = os.environ.get("GMAIL_CREDENTIALS_JSON")
        if not gmail_creds:
            logger.error("❌ GMAIL_CREDENTIALS_JSON não definido")
            return
        
        if not os.path.exists(gmail_creds):
            logger.error(f"❌ Arquivo de credenciais não encontrado: {gmail_creds}")
            return
        
        # OpenRouter
        openrouter_key = os.environ.get("OPENROUTER_API_KEY", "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")
        openrouter_model = os.environ.get("OPENROUTER_MODEL", "google/gemini-2.5-flash")
        
        if not openrouter_key:
            logger.error("❌ OPENROUTER_API_KEY não definido")
            return
        
        if not openrouter_model:
            logger.error("❌ OPENROUTER_MODEL não definido")
            return
        
        logger.info("✅ Configurações verificadas")
        
        # Importar serviços
        logger.info("📦 Importando serviços...")
        from services.gmail_service import GmailService
        from services.ai_service import AIService
        
        # Criar serviços
        logger.info("🔧 Criando serviços...")
        gmail_service = GmailService()
        ai_service = AIService()
        
        logger.info("✅ Serviços criados com sucesso")
        
        # Testar Gmail API
        logger.info("📧 Testando conexão com Gmail...")
        try:
            # Buscar alguns emails para teste
            messages = gmail_service.search_messages('newer_than:7d', max_results=5)
            
            logger.info(f"✅ Gmail API funcionando - {len(messages)} emails encontrados")
            
        except Exception as e:
            logger.error(f"❌ Erro na Gmail API: {e}")
            return
        
        # Testar OpenRouter API
        logger.info("🤖 Testando conexão com OpenRouter...")
        try:
            test_prompt = "Responda apenas com um número entre 1 e 10."
            test_schema = {"type": "object", "properties": {"number": {"type": "number"}}, "required": ["number"]}
            
            response = ai_service.analyze_json(test_prompt, test_schema)
            logger.info(f"✅ OpenRouter API funcionando - resposta: {response}")
            
        except Exception as e:
            logger.error(f"❌ Erro na OpenRouter API: {e}")
            return
        
        # Testar Collection Agent
        logger.info("📧 Testando Collection Agent...")
        try:
            from agents.collection_agent import CollectionAgent
            
            collection_agent = CollectionAgent(gmail_service, ai_service, logger)
            result = collection_agent.collect_all_newsletters()
            
            logger.info(f"✅ Collection Agent funcionando:")
            logger.info(f"  - Emails processados: {result.total_emails_processed}")
            logger.info(f"  - Newsletters coletadas: {len(result.relevant_newsletters)}")
            logger.info(f"  - Tempo de processamento: {result.processing_time:.2f}s")
            logger.info(f"  - Taxa de sucesso: {result.success_rate:.2%}")
            
            if result.relevant_newsletters:
                logger.info("📋 Exemplos de newsletters encontradas:")
                for i, newsletter in enumerate(result.relevant_newsletters[:3]):
                    logger.info(f"  {i+1}. {newsletter.subject[:50]}... ({len(newsletter.extracted_articles)} artigos)")
            
        except Exception as e:
            logger.error(f"❌ Erro no Collection Agent: {e}")
            return
        
        logger.info("🎉 Teste de coleta concluído com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro geral no teste: {e}")

async def test_full_pipeline():
    """Testa o pipeline completo (opcional)."""
    try:
        logger.info("🚀 Iniciando teste do pipeline completo...")
        
        # Importar e configurar
        from services.gmail_service import build_gmail_service
        from services.ai_service import OpenRouterAIService
        from agents.orchestrator_agent import OrchestratorAgent
        
        # Criar serviços
        gmail_service = build_gmail_service()
        ai_service = OpenRouterAIService()
        
        # Criar orquestrador
        orchestrator = OrchestratorAgent(gmail_service, ai_service, logger)
        
        # Executar pipeline
        result = await orchestrator.run()
        
        logger.info("📊 Resultados do Pipeline:")
        logger.info(f"  - Sucesso: {result.success}")
        logger.info(f"  - Tempo total: {result.total_processing_time:.2f}s")
        logger.info(f"  - Newsletters coletadas: {len(result.collection_result.relevant_newsletters)}")
        logger.info(f"  - Artigos lidos: {result.reading_result.successful_reads}")
        logger.info(f"  - Itens segmentados: {len(result.segmentation_result.segmented_items)}")
        
        if result.success and result.bulletin_result.bulletin.executive_summary:
            logger.info("📝 Resumo Executivo Gerado:")
            logger.info(result.bulletin_result.bulletin.executive_summary)
        
        logger.info("🎉 Pipeline completo testado com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro no pipeline completo: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "full":
        asyncio.run(test_full_pipeline())
    else:
        test_collection()
