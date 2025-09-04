# -*- coding: utf-8 -*-
"""
Services Package
================

Este pacote contém os serviços externos do sistema Boletins_gmail.
"""

from .gmail_service import GmailService
from .ai_service import AIService

__all__ = [
    'GmailService',
    'AIService'
]
