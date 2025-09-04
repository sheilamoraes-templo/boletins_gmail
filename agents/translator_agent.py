#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent Tradutor
===============================

Responsável pela tradução de conteúdo em inglês para português.
Baseado no sistema existente em sistema_boletins_ia.
"""

import asyncio
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass
import re

from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

@dataclass
class TranslationItem:
    """Item para tradução."""
    id: str
    original_text: str
    translated_text: str = ""
    source_language: str = "en"
    target_language: str = "pt"
    translation_confidence: float = 0.0
    needs_translation: bool = True

@dataclass
class TranslationResult:
    """Resultado da tradução."""
    total_items: int
    translated_items: int
    skipped_items: int
    failed_items: int
    processing_time: float
    translations: List[TranslationItem]
    statistics: Dict[str, any]

# ============================================================================
# AGENT TRADUTOR
# ============================================================================

class TranslatorAgent:
    """Agent responsável pela tradução de conteúdo."""
    
    def __init__(self, ai_service: AIService, logger: logging.Logger):
        self.ai_service = ai_service
        self.logger = logger
        self.max_translations = 200
        self.translation_enabled = True
        self.timeout_seconds = 30.0
    
    def translate_newsletters(self, newsletters: List) -> TranslationResult:
        """Traduz newsletters e seus artigos."""
        start_time = asyncio.get_event_loop().time()
        self.logger.info("🔄 Iniciando tradução de newsletters...")
        
        try:
            translation_items = []
            
            # Preparar itens para tradução
            for newsletter in newsletters:
                # Traduzir assunto da newsletter
                if self._needs_translation(newsletter.subject):
                    item = TranslationItem(
                        id=f"subject_{newsletter.id}",
                        original_text=newsletter.subject,
                        source_language="en",
                        target_language="pt"
                    )
                    translation_items.append(item)
                
                # Traduzir artigos
                for i, article in enumerate(newsletter.extracted_articles):
                    # Traduzir título
                    if self._needs_translation(article.get('title', '')):
                        item = TranslationItem(
                            id=f"title_{newsletter.id}_{i}",
                            original_text=article.get('title', ''),
                            source_language="en",
                            target_language="pt"
                        )
                        translation_items.append(item)
                    
                    # Traduzir subtítulo
                    if article.get('subtitle') and self._needs_translation(article.get('subtitle')):
                        item = TranslationItem(
                            id=f"subtitle_{newsletter.id}_{i}",
                            original_text=article.get('subtitle', ''),
                            source_language="en",
                            target_language="pt"
                        )
                        translation_items.append(item)
            
            self.logger.info(f"📝 Preparados {len(translation_items)} itens para tradução")
            
            # Executar traduções
            translated_items = []
            skipped_items = 0
            failed_items = 0
            
            for i, item in enumerate(translation_items):
                if i >= self.max_translations:
                    self.logger.info(f"⚠️ Limite de traduções atingido ({self.max_translations})")
                    break
                
                try:
                    self.logger.info(f"🔄 Traduzindo item {i+1}/{len(translation_items)}: {item.id}")
                    
                    translated_text = self._translate_text(item.original_text)
                    
                    if translated_text:
                        item.translated_text = translated_text
                        item.translation_confidence = 0.9  # Alta confiança para IA
                        translated_items.append(item)
                        self.logger.info(f"✅ Traduzido: {item.original_text[:50]}...")
                    else:
                        item.translated_text = item.original_text  # Fallback
                        failed_items += 1
                        self.logger.warning(f"❌ Falha na tradução: {item.id}")
                        
                except Exception as e:
                    self.logger.error(f"❌ Erro ao traduzir {item.id}: {e}")
                    item.translated_text = item.original_text  # Fallback
                    failed_items += 1
            
            # Calcular métricas
            processing_time = asyncio.get_event_loop().time() - start_time
            statistics = self._generate_translation_statistics(translation_items, translated_items)
            
            result = TranslationResult(
                total_items=len(translation_items),
                translated_items=len(translated_items),
                skipped_items=skipped_items,
                failed_items=failed_items,
                processing_time=processing_time,
                translations=translated_items,
                statistics=statistics
            )
            
            self.logger.info(f"✅ Tradução concluída: {len(translated_items)} itens traduzidos")
            self.logger.info(f"📊 Estatísticas: {statistics}")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erro durante tradução: {e}")
            return TranslationResult(
                total_items=0,
                translated_items=0,
                skipped_items=0,
                failed_items=0,
                processing_time=0.0,
                translations=[],
                statistics={}
            )
    
    def _needs_translation(self, text: str) -> bool:
        """Verifica se o texto precisa de tradução."""
        if not text or not self.translation_enabled:
            return False
        
        # Verificar se já está em português
        portuguese_patterns = [
            r'\b(é|são|está|estão|foi|foram|será|serão|tem|têm|terá|terão)\b',
            r'\b(para|com|por|de|da|do|das|dos|em|na|no|nas|nos)\b',
            r'\b(que|qual|quais|como|quando|onde|porque|pois)\b',
            r'\b(não|sim|também|ainda|sempre|nunca|agora|hoje|amanhã)\b'
        ]
        
        text_lower = text.lower()
        for pattern in portuguese_patterns:
            if re.search(pattern, text_lower):
                return False
        
        # Verificar se contém palavras em inglês
        english_patterns = [
            r'\b(the|and|or|but|in|on|at|to|for|of|with|by|from|up|down)\b',
            r'\b(is|are|was|were|will|would|could|should|can|may|might)\b',
            r'\b(technology|business|marketing|management|strategy|innovation)\b'
        ]
        
        for pattern in english_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def _translate_text(self, text: str) -> str:
        """Traduz um texto usando IA."""
        try:
            prompt = f"""
            Traduza o seguinte texto do inglês para português brasileiro.
            Mantenha o tom profissional e técnico.
            Retorne apenas o texto traduzido, sem explicações.
            
            Texto: {text}
            """
            
            schema = {
                "type": "object",
                "properties": {
                    "translated_text": {"type": "string"}
                },
                "required": ["translated_text"]
            }
            
            response = self.ai_service.analyze_json(prompt, schema)
            translated_text = response.get("translated_text", text)
            
            return translated_text
            
        except Exception as e:
            self.logger.error(f"Erro na tradução: {e}")
            return text  # Retorna texto original em caso de erro
    
    def _generate_translation_statistics(self, all_items: List[TranslationItem], 
                                       translated_items: List[TranslationItem]) -> Dict[str, any]:
        """Gera estatísticas da tradução."""
        stats = {
            'total_items': len(all_items),
            'translated_items': len(translated_items),
            'success_rate': len(translated_items) / max(len(all_items), 1),
            'average_confidence': 0.0,
            'language_distribution': {},
            'text_length_stats': {
                'short_texts': 0,  # < 50 chars
                'medium_texts': 0,  # 50-200 chars
                'long_texts': 0     # > 200 chars
            }
        }
        
        if translated_items:
            # Calcular confiança média
            total_confidence = sum(item.translation_confidence for item in translated_items)
            stats['average_confidence'] = total_confidence / len(translated_items)
            
            # Distribuição por tamanho de texto
            for item in translated_items:
                text_length = len(item.original_text)
                if text_length < 50:
                    stats['text_length_stats']['short_texts'] += 1
                elif text_length < 200:
                    stats['text_length_stats']['medium_texts'] += 1
                else:
                    stats['text_length_stats']['long_texts'] += 1
        
        return stats
    
    def apply_translations_to_newsletters(self, newsletters: List, 
                                        translation_result: TranslationResult) -> List:
        """Aplica as traduções de volta às newsletters."""
        # Criar dicionário de traduções
        translations_dict = {}
        for item in translation_result.translations:
            translations_dict[item.id] = item.translated_text
        
        # Aplicar traduções
        for newsletter in newsletters:
            # Traduzir assunto
            subject_key = f"subject_{newsletter.id}"
            if subject_key in translations_dict:
                newsletter.subject = translations_dict[subject_key]
            
            # Traduzir artigos
            for i, article in enumerate(newsletter.extracted_articles):
                title_key = f"title_{newsletter.id}_{i}"
                subtitle_key = f"subtitle_{newsletter.id}_{i}"
                
                if title_key in translations_dict:
                    article['title'] = translations_dict[title_key]
                
                if subtitle_key in translations_dict:
                    article['subtitle'] = translations_dict[subtitle_key]
        
        return newsletters
