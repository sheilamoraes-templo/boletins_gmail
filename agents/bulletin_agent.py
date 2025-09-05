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

    def generate_bulletin(self, segmented_items: List[Dict[str, Any]], read_articles: List[Dict[str, Any]] = None) -> BulletinResult:
        """Gera boletim a partir de itens segmentados."""
        start_time = datetime.now()
        self.logger.info(f"📋 Iniciando geração de boletim com {len(segmented_items)} itens...")
        
        try:
            # Organiza por segmento
            buckets: Dict[str, List[Dict[str, Any]]] = {}
            for item in segmented_items:
                cat = item.get("category", SEGMENTATION_CONFIG['default_category'])
                buckets.setdefault(cat, []).append(item)

            # Organiza notícias lidas por categoria
            read_articles_by_category = {}
            if read_articles:
                for article in read_articles:
                    cat = article.get("category", SEGMENTATION_CONFIG['default_category'])
                    if cat not in read_articles_by_category:
                        read_articles_by_category[cat] = []
                    read_articles_by_category[cat].append(article)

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
                
                # Adiciona informações sobre notícias lidas para esta categoria
                if cat in read_articles_by_category:
                    compact[cat + "_read_articles"] = [
                        {
                            "title": article.get("title", "")[:160],
                            "url": article.get("url", ""),
                            "content": article.get("content", "")[:800],
                            "summary": article.get("summary", "")[:400]
                        }
                        for article in read_articles_by_category[cat]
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
                "Você é o editor-chefe de um boletim executivo inteligente. Recebe notícias já segmentadas em:\n"
                "- rh_gestao_pessoas (Recursos Humanos e Gestão de Pessoas)\n"
                "- direito_corporativo (Direito Corporativo, Trabalhista, Tributário)\n"
                "- marketing_comunicacao_jornalismo (Marketing, Comunicação e Jornalismo)\n\n"
                "Para cada segmento, gere:\n"
                "1. RESUMO EXECUTIVO: 2-4 pontos-chave objetivos e acionáveis\n"
                "2. RESUMO SEMANAL: Análise detalhada de cada notícia lida, criando uma narrativa coerente com início, meio e fim. Mencione especificamente os artigos analisados e conecte-os em uma história coesa da semana.\n"
                "3. DESTAQUES: 3-5 principais notícias com insights profundos\n"
                "4. LINKS SELECIONADOS: Lista de todas as notícias relevantes do segmento\n\n"
                "IMPORTANTE: Use os dados '_read_articles' para criar resumos semanais detalhados e específicos. Evite linguagem genérica.\n\n"
                "EXEMPLO DE RESUMO SEMANAL:\n"
                "Esta semana no Marketing destacou-se a análise do artigo 'Google integra IA no Fotos' que mostra como a empresa está revolucionando a experiência do usuário. Complementando essa tendência, o artigo 'OpenAI investe em chips' revela a estratégia de infraestrutura por trás da revolução da IA. Juntos, esses desenvolvimentos indicam uma consolidação do mercado de IA para consumo final, com implicações diretas para profissionais de marketing que precisam adaptar suas estratégias."
            ),
            "guidelines": {
                "style": "Tom objetivo e jornalístico, sem jargões técnicos. Texto limpo, sem HTML ou markdown.",
                "exec_summary": "3-5 pontos-chave que conectem tendências gerais da semana. Use apenas texto puro.",
                "segment_exec": "2-4 pontos por segmento com análise executiva objetiva. Sem formatação HTML.",
                "weekly_summary": "Narrativa detalhada analisando cada notícia lida individualmente. Mencione títulos específicos dos artigos e conecte-os em uma história coesa. Use dados dos '_read_articles' para criar análise profunda e específica.",
                "item_rule": "Para cada destaque: título curto (máx 12 palavras), insight específico (1 linha), impacto prático (1 linha).",
                "selection": "Priorize atualidade, impacto, novidade e convergência temática. Evite redundâncias.",
                "links_section": "Inclua todas as notícias relevantes do segmento, mesmo as não destacadas.",
                "format": "TODOS os textos devem ser texto puro, sem HTML, markdown ou formatação especial.",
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
                "segments": {k: {"executive_summary": "", "weekly_summary": "", "items": [], "selected_links": []} for k in compact_data.keys()},
                "highlights": [],
            }
