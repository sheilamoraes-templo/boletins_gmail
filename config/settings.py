# -*- coding: utf-8 -*-
"""
Configurações do Boletins_gmail - Sistema de Automação de Newsletters
====================================================================

Este módulo contém todas as configurações necessárias para o funcionamento
do sistema de automação de newsletters com 5 Agents Inteligentes.
"""

import os
from typing import Dict, List
from dataclasses import dataclass

# ============================================================================
# CONFIGURAÇÕES DE API
# ============================================================================

# OpenRouter API (Gemini 2.5 Flash)
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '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')
OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'google/gemini-2.5-flash')
OPENROUTER_BASE_URL = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
OPENROUTER_REFERER = os.getenv('OPENROUTER_REFERER', 'https://templo.cc')
OPENROUTER_APP_TITLE = os.getenv('OPENROUTER_APP_TITLE', 'Boletins_gmail')

# Gmail API
GMAIL_CREDENTIALS_JSON = os.getenv('GMAIL_CREDENTIALS_JSON', './credentials.json')
GMAIL_TOKEN_PICKLE = os.getenv('GMAIL_TOKEN_PICKLE', './token.pickle')
GMAIL_SCOPES = os.getenv('GMAIL_SCOPES', 'modify')  # 'readonly' ou 'modify'

# ============================================================================
# CONFIGURAÇÕES DE QUERIES GMAIL
# ============================================================================

GMAIL_QUERIES = {
    'marketing_comunicacao_jornalismo': (
        'from:(newsletter@marketingweek.com OR newsletter@adweek.com OR '
        'newsletter@hubspot.com OR newsletter@mailchimp.com OR '
        'newsletter@contentmarketing.com OR newsletter@socialmediaexaminer.com) '
        'newer_than:7d'
    ),
    'direito_corporativo_tributario': (
        'from:(newsletter@lexology.com OR newsletter@law360.com OR '
        'newsletter@legaltech.com OR newsletter@taxnotes.com OR '
        'newsletter@bloomberg.com/law OR newsletter@reuters.com/legal) '
        'newer_than:7d'
    ),
    'recursos_humanos_gestao_pessoas': (
        'from:(newsletter@shrm.org OR newsletter@hr.com OR '
        'newsletter@hrtechnologist.com OR newsletter@hrdive.com OR '
        'newsletter@workforce.com) newer_than:7d'
    )
}

# ============================================================================
# CONFIGURAÇÕES DE TIMEOUT E RETRY
# ============================================================================

TIMEOUTS = {
    'gmail_api': 30,
    'scraping': 30,
    'ai_analysis': 60,
    'email_sending': 30,
    'file_operations': 10
}

RETRY_CONFIG = {
    'max_retries': 3,
    'retry_delay': 2,
    'backoff_multiplier': 2,
    'max_concurrent_requests': 5
}

# ============================================================================
# CONFIGURAÇÕES DE PROCESSAMENTO
# ============================================================================

PROCESSING_CONFIG = {
    'max_articles_per_segment': 50,
    'max_content_length': 12000,
    'confidence_threshold': 0.60,
    'high_confidence_threshold': 0.80,
    'batch_size': 12,
    'max_links_per_newsletter': 20
}

# ============================================================================
# CONFIGURAÇÕES DE LOGGING
# ============================================================================

LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'logs/newsletter_automation.log',
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# ============================================================================
# CONFIGURAÇÕES DE OUTPUT
# ============================================================================

OUTPUT_CONFIG = {
    'reports_dir': 'reports',
    'data_dir': 'data',
    'outputs_dir': 'outputs',
    'logs_dir': 'logs',
    'backup_dir': 'backups'
}

# ============================================================================
# CONFIGURAÇÕES DE EMAIL
# ============================================================================

EMAIL_CONFIG = {
    'sender_email': os.getenv('SENDER_EMAIL', 'teste@gmail.com'),
    'sender_password': os.getenv('SENDER_PASSWORD', 'dnqr bdtt uuvl mlzw'),
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'recipients': [],  # Lista de emails para receber os boletins
    'subject_template': '📋 Boletim de Newsletters - {date}',
    'html_template': True
}

# ============================================================================
# CONFIGURAÇÕES DE SEGMENTAÇÃO
# ============================================================================

SEGMENTATION_CONFIG = {
    'categories': [
        'rh_gestao_pessoas',
        'direito_corporativo', 
        'marketing_comunicacao_jornalismo',
        'outras_categorias'
    ],
    'default_category': 'outras_categorias',
    'min_confidence': 0.60,
    'max_keywords': 12,
    'max_subcategories': 5
}

# ============================================================================
# CONFIGURAÇÕES DE WEB SCRAPING
# ============================================================================

SCRAPING_CONFIG = {
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'headers': {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    },
    'extractors': ['trafilatura', 'readability', 'fallback'],
    'clean_html': True,
    'remove_ads': True
}

# ============================================================================
# CONFIGURAÇÕES DE MONITORAMENTO
# ============================================================================

MONITORING_CONFIG = {
    'enable_metrics': True,
    'enable_alerts': True,
    'alert_thresholds': {
        'low_success_rate': 0.80,
        'high_processing_time': 600,  # 10 minutos
        'max_api_errors': 5,
        'low_relevance_score': 0.60
    }
}

# ============================================================================
# VALIDAÇÃO DE CONFIGURAÇÕES
# ============================================================================

def validate_config() -> bool:
    """Valida se todas as configurações obrigatórias estão presentes."""
    required_vars = [
        'OPENROUTER_API_KEY',
        'OPENROUTER_MODEL',
        'GMAIL_CREDENTIALS_JSON'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not globals().get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Variáveis de ambiente obrigatórias não encontradas: {missing_vars}")
        return False
    
    print("✅ Configurações validadas com sucesso!")
    return True

# ============================================================================
# INICIALIZAÇÃO
# ============================================================================

if __name__ == "__main__":
    validate_config()
