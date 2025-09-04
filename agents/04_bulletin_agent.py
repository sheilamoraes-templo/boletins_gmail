#!/usr/bin/env python3
"""
Bulletin Agent — Improved (por segmento)
---------------------------------------
• Recebe items segmentados (lista achatada) e organiza por segmento
• Gera: Sumário Executivo Geral + Sumários Executivos por Segmento + Seções detalhadas
• JSON-first via ai_service.analyze_json com schema rígido; títulos curtos e frases-gancho
• Hints específicos para títulos de newsletter

Assumes ai_service with:
  analyze_json(prompt: str, schema: dict) -> dict (async)
"""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

# Data model opcional (mantém compatibilidade com orquestrador atual)

@dataclass
class BulletinOutput:
    executive_summary: str
    segments: Dict[str, Dict[str, Any]]  # {segment: {executive_summary, items:[{title,insight,why_it_matters,link?}]}}
    highlights: List[str]

class BulletinAgentImproved:
    def __init__(self, ai_service, *, logger: Optional[logging.Logger] = None) -> None:
        self.ai = ai_service
        self.logger = logger or logging.getLogger(__name__)

    async def generate_bulletin(self, segmented_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Organiza por segmento
        buckets: Dict[str, List[Dict[str, Any]]] = {}
        for it in segmented_items:
            cat = it.get("category", "marketing_comunicacao_jornalismo")
            buckets.setdefault(cat, []).append(it)

        # Compacta payload para LLM
        compact = {}
        for cat, lst in buckets.items():
            compact[cat] = [
                {
                    "title": x.get("title", "")[:160],
                    "summary": (x.get("content", "")[:900]),
                    "keywords": (x.get("keywords", [])[:8]),
                    "sentiment": x.get("sentiment", "neutral"),
                    "relevance": float(x.get("relevance", 0)),
                }
                for x in lst[:30]  # limita por segmento para manter custo
            ]

        prompt = {
            "task": (
                "Você é editor de um boletim executivo. Recebe notícias já segmentadas em: \n"
                "- rh_gestao_pessoas\n- direito_corporativo\n- marketing_comunicacao_jornalismo.\n\n"
                "Produza um boletim conciso, claro e acionável."
            ),
            "guidelines": {
                "style": "tom objetivo, jornalístico, sem jargões; títulos curtos (máx 12 palavras).",
                "exec_summary": "3–5 bullets que conectem tendências gerais do dia.",
                "segment_exec": "2–4 bullets por segmento com leitura executiva.",
                "item_rule": "Para cada item selecionado, gere título curto, 1 linha de insight e 1 linha 'por que importa'.",
                "selection": "Priorize atualidade, impacto, novidade e convergência temática. Evite redundâncias.",
            },
            "data": compact,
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
                            "items": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "insight": {"type": "string"},
                                        "why_it_matters": {"type": "string"},
                                    },
                                    "required": ["title", "insight", "why_it_matters"],
                                },
                            },
                        },
                        "required": ["executive_summary", "items"],
                    },
                },
                "highlights": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["executive_summary", "segments", "highlights"],
        }

        try:
            result = await self.ai.analyze_json(json.dumps(prompt, ensure_ascii=False), schema)
        except Exception as e:
            self.logger.exception("Bulletin LLM failure: %s", e)
            # Fallback mínimo
            return {
                "executive_summary": "Resumo não disponível (fallback).",
                "segments": {k: {"executive_summary": "", "items": []} for k in buckets.keys()},
                "highlights": [],
            }

        # Pass-through (já validado pela IA via schema)
        return result
