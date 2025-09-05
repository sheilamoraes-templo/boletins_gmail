#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Teste do Pipeline Completo
===========================================

Script para testar o pipeline completo com timeouts e checkpoints detalhados.
"""

import asyncio
import logging
import os
import signal
import sys
from datetime import datetime
from typing import Optional

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Variável global para controle de timeout
TIMEOUT_SECONDS = 1800  # 30 minutos máximo
start_time = None
timeout_task = None

def timeout_handler():
    """Handler para timeout global."""
    logger.error(f"⏰ TIMEOUT: Pipeline excedeu {TIMEOUT_SECONDS} segundos")
    logger.error("🛑 Interrompendo execução...")
    sys.exit(1)

async def timeout_watcher():
    """Watcher para timeout global."""
    await asyncio.sleep(TIMEOUT_SECONDS)
    timeout_handler()

def signal_handler(signum, frame):
    """Handler para interrupção do usuário."""
    logger.info("\n⏹️ Interrupção solicitada pelo usuário (Ctrl+C)")
    logger.info("🛑 Finalizando pipeline...")
    sys.exit(0)

async def test_pipeline_with_timeouts():
    """Testa o pipeline completo com timeouts e checkpoints."""
    global start_time, timeout_task
    
    try:
        # Configurar handlers
        signal.signal(signal.SIGINT, signal_handler)
        
        # Iniciar timer global
        start_time = datetime.now()
        timeout_task = asyncio.create_task(timeout_watcher())
        
        logger.info("🚀 INICIANDO TESTE DO PIPELINE COMPLETO")
        logger.info("=" * 60)
        logger.info(f"⏰ Timeout configurado: {TIMEOUT_SECONDS} segundos ({TIMEOUT_SECONDS//60} minutos)")
        logger.info(f"🕐 Início: {start_time.strftime('%H:%M:%S')}")
        logger.info("=" * 60)
        
        # Definir variáveis de ambiente
        os.environ["OPENROUTER_API_KEY"] = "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"
        os.environ["OPENROUTER_MODEL"] = "google/gemini-2.5-flash"
        os.environ["OPENROUTER_REFERER"] = "https://templo.cc"
        os.environ["OPENROUTER_APP_TITLE"] = "Boletins_gmail"
        
        # Verificar configurações
        logger.info("🔍 [CHECKPOINT 1/6] Verificando configurações...")
        
        gmail_creds = os.environ.get("GMAIL_CREDENTIALS_JSON")
        if not gmail_creds or not os.path.exists(gmail_creds):
            logger.error("❌ GMAIL_CREDENTIALS_JSON não encontrado")
            return False
        
        logger.info("✅ Configurações verificadas")
        
        # Importar serviços
        logger.info("📦 [CHECKPOINT 2/6] Importando serviços...")
        from services.gmail_service import GmailService
        from services.ai_service import AIService
        
        # Criar serviços
        logger.info("🔧 [CHECKPOINT 3/6] Criando serviços...")
        gmail_service = GmailService()
        ai_service = AIService()
        
        # Testar conexões
        logger.info("🔗 [CHECKPOINT 4/6] Testando conexões...")
        
        # Testar Gmail API
        try:
            messages = gmail_service.search_messages('newer_than:7d', max_results=5)
            logger.info(f"✅ Gmail API: {len(messages)} emails encontrados")
        except Exception as e:
            logger.error(f"❌ Gmail API: {e}")
            return False
        
        # Testar OpenRouter API
        try:
            test_prompt = "Responda apenas com um número entre 1 e 10."
            test_schema = {"type": "object", "properties": {"number": {"type": "number"}}, "required": ["number"]}
            response = ai_service.analyze_json(test_prompt, test_schema)
            logger.info(f"✅ OpenRouter API: {response}")
        except Exception as e:
            logger.error(f"❌ OpenRouter API: {e}")
            return False
        
        # Inicializar orquestrador
        logger.info("🎯 [CHECKPOINT 5/6] Inicializando orquestrador...")
        from agents.orchestrator_agent import OrchestratorAgent
        
        orchestrator = OrchestratorAgent()
        
        # Executar pipeline
        logger.info("🚀 [CHECKPOINT 6/6] Executando pipeline completo...")
        logger.info("=" * 60)
        
        # Executar com timeout específico
        try:
            result = await asyncio.wait_for(
                orchestrator.run(),
                timeout=TIMEOUT_SECONDS
            )
            
            # Cancelar timeout task
            if timeout_task:
                timeout_task.cancel()
            
            # Calcular tempo total
            end_time = datetime.now()
            total_time = (end_time - start_time).total_seconds()
            
            # Log dos resultados
            logger.info("=" * 60)
            logger.info("📊 RESULTADOS FINAIS:")
            logger.info(f"✅ Sucesso: {result.success}")
            logger.info(f"⏱️ Tempo total: {total_time:.2f}s ({total_time/60:.1f} minutos)")
            logger.info(f"📧 Newsletters coletadas: {len(result.collection_result.relevant_newsletters)}")
            logger.info(f"📖 Artigos lidos: {result.reading_result.successful_reads}/{result.reading_result.total_articles_processed}")
            logger.info(f"🧠 Itens segmentados: {len(result.segmentation_result.segmented_items)}")
            logger.info(f"📋 Boletim gerado: {result.bulletin_result.segments_processed} segmentos")
            
            if result.success and result.bulletin_result.bulletin.executive_summary:
                logger.info("📝 RESUMO EXECUTIVO GERADO:")
                logger.info(result.bulletin_result.bulletin.executive_summary[:200] + "...")
            
            logger.info("🎉 Pipeline completo executado com sucesso!")
            return True
            
        except asyncio.TimeoutError:
            logger.error(f"⏰ TIMEOUT: Pipeline excedeu {TIMEOUT_SECONDS} segundos")
            return False
            
    except Exception as e:
        logger.error(f"❌ Erro crítico no pipeline: {e}")
        return False

async def main():
    """Função principal."""
    try:
        success = await test_pipeline_with_timeouts()
        if success:
            print("\n✅ TESTE DO PIPELINE CONCLUÍDO COM SUCESSO!")
            sys.exit(0)
        else:
            print("\n❌ TESTE DO PIPELINE FALHOU!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⏹️ Teste interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro crítico: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
