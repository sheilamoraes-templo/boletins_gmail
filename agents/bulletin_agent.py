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
            
            # Normalização de contagens por segmento, usando o que foi realmente lido
            for cat in buckets.keys():
                seg = bulletin_data.setdefault("segments", {}).setdefault(cat, {})
                read_list = read_articles_by_category.get(cat, []) if read_articles else []
                seg["articles_used_count"] = len(read_list)
                seg["articles_used_titles"] = [a.get("title", "") for a in read_list if a.get("title")]
            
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
                "- marketing_comunicacao_jornalismo (Marketing, Comunicação e Jornalismo)\n"
                "- outras_categorias (Outras Categorias - temas diversos)\n\n"
                "PARA CADA SEGMENTO, produza:\n"
                "1) RESUMO EXECUTIVO (2-4 pontos objetivos, acionáveis, só texto puro).\n"
                "2) RESUMO SEMANAL (BOLETIM COMPLETO): mencione nominalmente CADA notícia lida (use os dados em '<segmento>_read_articles'), "
                "e para cada uma faça um mini-resumo com início, meio e fim (o que aconteceu, por que, desfecho ou próximo passo). "
                "Costure esses mini-resumos num texto único, coerente e fluido. Este deve ser o BOLETIM COMPLETO do segmento.\n"
                "3) DESTAQUES: 3-5 itens com {title curto, insight 1 linha, why_it_matters 1 linha}.\n"
                "4) LINKS SELECIONADOS: liste todas as notícias relevantes do segmento (título + url).\n"
                "5) METADADOS: inclua quantas notícias foram usadas no RESUMO SEMANAL: 'articles_used_count' e 'articles_used_titles' (lista com os títulos exatamente como lidos).\n\n"
                "REGRAS:\n"
                "- Texto puro (sem HTML/markdown). Evite jargões.\n"
                "- Use APENAS os '_read_articles' para compor o RESUMO SEMANAL. Não invente títulos.\n"
                "- Em 'articles_used_titles' use os títulos exatamente como recebidos.\n"
                "- O RESUMO SEMANAL deve ser um boletim completo e detalhado, não apenas um resumo.\n"
                "- IMPORTANTE: Todo o conteúdo deve ser em PORTUGUÊS, mesmo que as notícias originais sejam em inglês.\n"
                "- Use tom JORNALÍSTICO profissional, como um boletim de notícias corporativo.\n"
                "- O boletim deve ser baseado APENAS nas notícias segmentadas e lidas, não em todas as coletadas.\n"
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
                            "articles_used_count": {"type": "integer"},
                            "articles_used_titles": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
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
                        "required": [
                            "executive_summary",
                            "weekly_summary",
                            "articles_used_count",
                            "articles_used_titles",
                            "items",
                            "selected_links"
                        ],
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
            # Fallback mínimo com chaves esperadas
            empty_segments = {
                k.replace("_read_articles", ""): {
                    "executive_summary": "",
                    "weekly_summary": "",
                    "articles_used_count": 0,
                    "articles_used_titles": [],
                    "items": [],
                    "selected_links": [],
                }
                for k in compact_data.keys() if not k.endswith("_read_articles")
            }
            return {
                "executive_summary": "Resumo não disponível (fallback).",
                "segments": empty_segments,
                "highlights": [],
            }
