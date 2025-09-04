#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Sistema de Automação de Newsletters
===================================================

Arquivo principal do sistema de automação de newsletters com 5 Agents Inteligentes.
Executa o pipeline completo: Coleta → Segmentação → Leitura → Boletim → Orquestração.
"""

import asyncio
import logging
import sys
import os
from datetime import datetime
from pathlib import Path

# Adiciona o diretório raiz ao path para imports
sys.path.append(str(Path(__file__).parent))

from config.settings import validate_config, LOGGING_CONFIG
from agents.orchestrator_agent import OrchestratorAgent
from services.gmail_service import GmailService
from services.ai_service import AIService
from utils.logger import setup_logger

# ============================================================================
# CONFIGURAÇÃO DE LOGGING
# ============================================================================

def setup_logging():
    """Configura o sistema de logging."""
    logger = setup_logger(
        name="boletins_gmail",
        level=LOGGING_CONFIG['level'],
        format=LOGGING_CONFIG['format'],
        file=LOGGING_CONFIG['file']
    )
    return logger

# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

async def main():
    """Função principal do sistema."""
    print("🚀 Iniciando Boletins_gmail - Sistema de Automação de Newsletters")
    print("=" * 70)
    
    # Configurar logging
    logger = setup_logging()
    logger.info("Sistema iniciado")
    
    try:
        # Validar configurações
        logger.info("Validando configurações...")
        if not validate_config():
            logger.error("Configurações inválidas. Verifique as variáveis de ambiente.")
            return False
        
        # Inicializar serviços
        logger.info("Inicializando serviços...")
        gmail_service = GmailService()
        ai_service = AIService()
        
        # Inicializar orquestrador
        logger.info("Inicializando orquestrador...")
        orchestrator = OrchestratorAgent(
            gmail_service=gmail_service,
            ai_service=ai_service,
            logger=logger
        )
        
        # Executar pipeline completo
        logger.info("Executando pipeline completo...")
        start_time = datetime.now()
        
        result = await orchestrator.run_complete_workflow()
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # Log dos resultados
        logger.info(f"Pipeline concluído em {processing_time:.2f} segundos")
        logger.info(f"Newsletters coletadas: {len(result.get('collected', {}))}")
        logger.info(f"Artigos processados: {len(result.get('articles', []))}")
        logger.info(f"Segmentos criados: {len(result.get('segments', {}))}")
        
        # Salvar resultados
        await orchestrator.save_results(result)
        
        # Enviar boletim por email
        if result.get('bulletin'):
            await orchestrator.send_bulletin_email(result['bulletin'])
        
        logger.info("Sistema executado com sucesso!")
        return True
        
    except Exception as e:
        logger.exception(f"Erro durante execução: {e}")
        return False

# ============================================================================
# EXECUÇÃO
# ============================================================================

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        if success:
            print("✅ Sistema executado com sucesso!")
            sys.exit(0)
        else:
            print("❌ Erro durante execução do sistema")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⏹️ Execução interrompida pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        sys.exit(1)
