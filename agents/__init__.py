# -*- coding: utf-8 -*-
"""
Agents Package
==============

Este pacote contém todos os agents inteligentes do sistema Boletins_gmail.
"""

from .collection_agent import CollectionAgent, NewsletterItem, CollectionResult
from .segmentation_agent import SegmentationAgent, SegmentedContent, SegmentationResult
from .reading_agent import ReadingAgent, ArticleContent, ReadingResult
from .bulletin_agent import BulletinAgent, IntelligentBulletin, BulletinResult
from .orchestrator_agent import OrchestratorAgent, OrchestrationResult

__all__ = [
    'CollectionAgent',
    'NewsletterItem', 
    'CollectionResult',
    'SegmentationAgent',
    'SegmentedContent',
    'SegmentationResult',
    'ReadingAgent',
    'ArticleContent',
    'ReadingResult',
    'BulletinAgent',
    'IntelligentBulletin',
    'BulletinResult',
    'OrchestratorAgent',
    'OrchestrationResult'
]
