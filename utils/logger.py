#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Sistema de Logging
===================================

Sistema robusto de logging para monitoramento e debug do sistema.
Inclui:
- Configuração de logs por módulo
- Rotação de arquivos
- Formatação personalizada
- Níveis de log configuráveis
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from config.settings import LOGGING_CONFIG, OUTPUT_CONFIG

# ============================================================================
# CONFIGURAÇÃO DE LOGGING
# ============================================================================

def setup_logger(
    name: str = "boletins_gmail",
    level: str = "INFO",
    format: str = None,
    file: str = None,
    console: bool = True
) -> logging.Logger:
    """
    Configura um logger personalizado para o sistema.
    
    Args:
        name: Nome do logger
        level: Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format: Formato personalizado das mensagens
        file: Caminho do arquivo de log
        console: Se deve mostrar logs no console
    
    Returns:
        Logger configurado
    """
    
    # Criar logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Evitar duplicação de handlers
    if logger.handlers:
        return logger
    
    # Formato padrão se não especificado
    if not format:
        format = LOGGING_CONFIG['format']
    
    # Criar formatter
    formatter = logging.Formatter(format)
    
    # Handler para console
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Handler para arquivo
    if file:
        # Criar diretório de logs se não existir
        log_dir = Path(file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Configurar rotação de arquivos
        file_handler = logging.handlers.RotatingFileHandler(
            filename=file,
            maxBytes=LOGGING_CONFIG['max_file_size'],
            backupCount=LOGGING_CONFIG['backup_count'],
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def get_logger(name: str = None) -> logging.Logger:
    """Função conveniente para obter um logger."""
    if name is None:
        name = "boletins_gmail"
    return setup_logger(name)

# ============================================================================
# LOGGERS ESPECÍFICOS POR MÓDULO
# ============================================================================

def get_collection_logger() -> logging.Logger:
    """Logger específico para o Collection Agent."""
    return setup_logger(
        name="boletins_gmail.collection",
        file=f"{OUTPUT_CONFIG['logs_dir']}/collection_agent.log"
    )

def get_segmentation_logger() -> logging.Logger:
    """Logger específico para o Segmentation Agent."""
    return setup_logger(
        name="boletins_gmail.segmentation",
        file=f"{OUTPUT_CONFIG['logs_dir']}/segmentation_agent.log"
    )

def get_reading_logger() -> logging.Logger:
    """Logger específico para o Reading Agent."""
    return setup_logger(
        name="boletins_gmail.reading",
        file=f"{OUTPUT_CONFIG['logs_dir']}/reading_agent.log"
    )

def get_bulletin_logger() -> logging.Logger:
    """Logger específico para o Bulletin Agent."""
    return setup_logger(
        name="boletins_gmail.bulletin",
        file=f"{OUTPUT_CONFIG['logs_dir']}/bulletin_agent.log"
    )

def get_orchestrator_logger() -> logging.Logger:
    """Logger específico para o Orchestrator Agent."""
    return setup_logger(
        name="boletins_gmail.orchestrator",
        file=f"{OUTPUT_CONFIG['logs_dir']}/orchestrator_agent.log"
    )

def get_gmail_service_logger() -> logging.Logger:
    """Logger específico para o Gmail Service."""
    return setup_logger(
        name="boletins_gmail.gmail_service",
        file=f"{OUTPUT_CONFIG['logs_dir']}/gmail_service.log"
    )

def get_ai_service_logger() -> logging.Logger:
    """Logger específico para o AI Service."""
    return setup_logger(
        name="boletins_gmail.ai_service",
        file=f"{OUTPUT_CONFIG['logs_dir']}/ai_service.log"
    )

# ============================================================================
# FUNÇÕES DE LOGGING CONVENIENTES
# ============================================================================

def log_performance(logger: logging.Logger, operation: str, start_time: datetime, **kwargs):
    """Log de performance de operações."""
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"⏱️ {operation} concluído em {duration:.2f}s", extra=kwargs)

def log_success(logger: logging.Logger, message: str, **kwargs):
    """Log de sucesso."""
    logger.info(f"✅ {message}", extra=kwargs)

def log_error(logger: logging.Logger, message: str, error: Exception = None, **kwargs):
    """Log de erro."""
    if error:
        logger.error(f"❌ {message}: {error}", exc_info=True, extra=kwargs)
    else:
        logger.error(f"❌ {message}", extra=kwargs)

def log_warning(logger: logging.Logger, message: str, **kwargs):
    """Log de aviso."""
    logger.warning(f"⚠️ {message}", extra=kwargs)

def log_info(logger: logging.Logger, message: str, **kwargs):
    """Log de informação."""
    logger.info(f"ℹ️ {message}", extra=kwargs)

def log_debug(logger: logging.Logger, message: str, **kwargs):
    """Log de debug."""
    logger.debug(f"🔍 {message}", extra=kwargs)

# ============================================================================
# CONTEXT MANAGER PARA LOGGING DE OPERAÇÕES
# ============================================================================

class LoggedOperation:
    """Context manager para logging automático de operações."""
    
    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.info(f"🔄 Iniciando {self.operation}...")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (datetime.now() - self.start_time).total_seconds()
        
        if exc_type is None:
            self.logger.info(f"✅ {self.operation} concluído em {duration:.2f}s")
        else:
            self.logger.error(f"❌ {self.operation} falhou após {duration:.2f}s: {exc_val}")

# ============================================================================
# DECORATOR PARA LOGGING AUTOMÁTICO
# ============================================================================

def logged_operation(operation_name: str = None):
    """Decorator para logging automático de funções."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Tentar encontrar logger nos argumentos
            logger = None
            for arg in args:
                if isinstance(arg, logging.Logger):
                    logger = arg
                    break
            
            if not logger:
                # Criar logger padrão
                logger = setup_logger("boletins_gmail.default")
            
            op_name = operation_name or func.__name__
            
            with LoggedOperation(logger, op_name):
                return func(*args, **kwargs)
        
        return wrapper
    return decorator

# ============================================================================
# TESTE DO SISTEMA DE LOGGING
# ============================================================================

def test_logging_system():
    """Testa o sistema de logging."""
    
    # Criar logger principal
    logger = setup_logger("test")
    
    # Testar diferentes tipos de log
    log_info(logger, "Teste de informação")
    log_success(logger, "Teste de sucesso")
    log_warning(logger, "Teste de aviso")
    log_error(logger, "Teste de erro")
    
    # Testar context manager
    with LoggedOperation(logger, "Operação de Teste"):
        import time
        time.sleep(1)
    
    # Testar decorator
    @logged_operation("Função de Teste")
    def test_function(logger):
        log_info(logger, "Executando função de teste")
        import time
        time.sleep(0.5)
    
    test_function(logger)

if __name__ == "__main__":
    test_logging_system()
