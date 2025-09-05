#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 04: Bulletin Agent
=======================================

Responsável pela criação de boletins inteligentes e insights.
Funcionalidades:
- Geração de resumos executivos
- Criação de seções por categoria
- Análise de tendências
- Geração de recomendações

Recebe items segmentados (lista achatada) e organiza por segmento
Gera: Sumário Executivo Geral + Sumários Executivos por Segmento + Seções detalhadas
JSON-first via ai_service.analyze_json com schema rígido; títulos curtos e frases-gancho
Hints específicos para títulos de newsletter
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

from config.settings import SEGMENTATION_CONFIG
from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

@dataclass
class BulletinOutput:
    """Saída do boletim gerado."""
    executive_summary: str
    segments: Dict[str, Dict[str, Any]]  # {segment: {executive_summary, items:[{title,insight,why_it_matters,link?}]}}
    highlights: List[str]
    generated_date: datetime
    total_items: int

@dataclass
class BulletinResult:
    """Resultado da geração do boletim."""
    bulletin: BulletinOutput
    processing_time: float
    segments_processed: int
    items_processed: int
    success: bool
    errors: List[str]

@dataclass
class IntelligentBulletin:
    """Boletim inteligente gerado pela IA."""
    executive_summary: str
    segments: Dict[str, Dict[str, Any]]
    highlights: List[str]
    metadata: Dict[str, Any]

# ============================================================================
# AGENT DE BOLETIM
# ============================================================================

class BulletinAgent:
    """Agent responsável pela geração de boletins inteligentes."""
    
    def __init__(self, ai_service: AIService, logger: logging.Logger) -> None:
        self.ai_service = ai_service
        self.logger = logger

    def generate_bulletin(self, segmented_items: List[Dict[str, Any]]) -> BulletinResult:
        """Gera boletim a partir de itens segmentados."""
        start_time = datetime.now()
        self.logger.info(f"📋 Iniciando geração de boletim com {len(segmented_items)} itens...")
        
        try:
            # Organiza por segmento
            buckets: Dict[str, List[Dict[str, Any]]] = {}
            for item in segmented_items:
                cat = item.get("category", SEGMENTATION_CONFIG['default_category'])
                buckets.setdefault(cat, []).append(item)

            # Compacta payload para LLM
            compact = {}
            for cat, lst in buckets.items():
                compact[cat] = [
                    {
                        "title": item.get("title", "")[:160],
                        "summary": item.get("content", "")[:900],
                        "keywords": item.get("keywords", [])[:8],
                        "sentiment": item.get("sentiment", "neutral"),
                        "relevance": float(item.get("relevance", 0)),
                    }
                    for item in lst[:30]  # limita por segmento para manter custo
                ]

            # Gera boletim com IA
            bulletin_data = self._generate_with_ai(compact)
            
            # Cria objeto BulletinOutput
            bulletin_output = BulletinOutput(
                executive_summary=bulletin_data.get("executive_summary", ""),
                segments=bulletin_data.get("segments", {}),
                highlights=bulletin_data.get("highlights", []),
                generated_date=datetime.now(),
                total_items=len(segmented_items)
            )
            
            # Calcula métricas
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = BulletinResult(
                bulletin=bulletin_output,
                processing_time=processing_time,
                segments_processed=len(buckets),
                items_processed=len(segmented_items),
                success=True,
                errors=[]
            )
            
            self.logger.info(f"✅ Boletim gerado com sucesso em {processing_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar boletim: {e}")
            return BulletinResult(
                bulletin=BulletinOutput("", {}, [], datetime.now(), 0),
                processing_time=0.0,
                segments_processed=0,
                items_processed=0,
                success=False,
                errors=[str(e)]
            )

    def _generate_with_ai(self, compact_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Gera boletim usando IA."""
        prompt = {
            "task": (
                "You are the editor of an executive bulletin. You receive news already segmented into: \n"
                "- rh_gestao_pessoas\n- direito_corporativo\n- marketing_comunicacao_jornalismo.\n\n"
                "For each segment, generate:\n"
                "1. Executive summary (2-4 bullets)\n"
                "2. Weekly summary that connects all news\n"
                "3. Highlights with insights (3-5 main news)\n"
                "4. List of links from all relevant news\n\n"
                "Produce a concise, clear and actionable bulletin."
            ),
            "guidelines": {
                "style": "tom objetivo, jornalístico, sem jargões; títulos curtos (máx 12 palavras).",
                "exec_summary": "3–5 bullets que conectem tendências gerais do dia.",
                "segment_exec": "2–4 bullets por segmento com leitura executiva.",
                "weekly_summary": "Resumo semanal que conecta todas as notícias do segmento, mostrando tendências e padrões da semana.",
                "item_rule": "Para cada item selecionado, gere título curto, 1 linha de insight e 1 linha 'por que importa'.",
                "selection": "Priorize atualidade, impacto, novidade e convergência temática. Evite redundâncias.",
                "links_section": "Inclua links de todas as notícias relevantes do segmento, mesmo as que não foram destacadas.",
            },
            "data": compact_data,
        }

        schema = {
            "type": "object",
            "properties": {
                "executive_summary": {"type": "string"},
                "segments": {
                    "type": "object",
                    "additionalProperties": {
                        "type": "object",
                        "properties": {
                            "executive_summary": {"type": "string"},
                            "weekly_summary": {"type": "string"},
                            "items": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "insight": {"type": "string"},
                                        "why_it_matters": {"type": "string"},
                                        "link": {"type": "string"},
                                    },
                                    "required": ["title", "insight", "why_it_matters"],
                                },
                            },
                            "selected_links": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "url": {"type": "string"},
                                    },
                                    "required": ["title", "url"],
                                },
                            },
                        },
                        "required": ["executive_summary", "weekly_summary", "items", "selected_links"],
                    },
                },
                "highlights": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["executive_summary", "segments", "highlights"],
        }

        # Converte prompt para string
        prompt_str = json.dumps(prompt, ensure_ascii=False, indent=2)
        
        try:
            # Chama IA
            result = self.ai_service.analyze_json(prompt_str, schema)
            return result
        except Exception as e:
            self.logger.exception("Bulletin LLM failure: %s", e)
            # Fallback mínimo
            return {
                "executive_summary": "Resumo não disponível (fallback).",
                "segments": {k: {"executive_summary": "", "weekly_summary": "", "items": [], "selected_links": []} for k in compact.keys()},
                "highlights": [],
            }
