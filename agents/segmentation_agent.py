#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 02: Segmentation Agent
============================================

Responsável pela categorização e segmentação de conteúdo usando IA avançada.
Funcionalidades:
- Análise de categorias (marketing, legal, RH, tech)
- Extração de palavras-chave
- Análise de sentimento
- Cálculo de confiança de categorização

Segmentos finais: RH & Gestão de Pessoas, Direito Corporativo, Marketing/Comunicação/Jornalismo
Taxonomia focada em títulos de notícias (subcategorias + vocabulário típico)
JSON-first + schema rígido; baixa confiança => top-2 + desempate por keywords
Heurística de fallback; contrato estável para o Orchestrator/Bulletin
"""

import asyncio
import logging
import json
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional

from config.settings import PROCESSING_CONFIG, SEGMENTATION_CONFIG
from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

class ContentCategory(Enum):
    RH_GESTAO_PESSOAS = "rh_gestao_pessoas"
    DIREITO_CORPORATIVO = "direito_corporativo"
    MARKETING_COMUNICACAO_JORNALISMO = "marketing_comunicacao_jornalismo"
    OUTRAS_CATEGORIAS = "outras_categorias"

@dataclass
class SegmentedContent:
    """Representa conteúdo segmentado."""
    id: str
    title: str
    content: str
    category: ContentCategory
    confidence_score: float
    subcategories: List[str]
    keywords: List[str]
    sentiment: str  # "positivo" | "negativo" | "neutral"
    relevance_score: float
    reasoning: Optional[str] = None

@dataclass
class SegmentationResult:
    """Resultado da segmentação."""
    total_items_processed: int
    categories_found: Dict[str, int]
    avg_confidence: float
    processing_time: float
    segmented_items: List[SegmentedContent]
    errors: List[str]

# ============================================================================
# AGENT DE SEGMENTAÇÃO
# ============================================================================

class SegmentationAgent:
    """Agent responsável pela segmentação inteligente de conteúdo."""
    
    def __init__(
        self,
        ai_service: AIService,
        logger: logging.Logger,
        confidence_threshold: float = None,
        high_confidence_threshold: float = None,
        batch_size: int = None,
        taxonomy: Optional[Dict[str, Dict[str, List[str]]]] = None,
    ) -> None:
        self.ai_service = ai_service
        self.logger = logger
        self.confidence_threshold = confidence_threshold or SEGMENTATION_CONFIG['min_confidence']
        self.high_confidence_threshold = high_confidence_threshold or PROCESSING_CONFIG['high_confidence_threshold']
        self.batch_size = batch_size or PROCESSING_CONFIG['batch_size']

        # Taxonomia focada em manchetes (em inglês)
        self.taxonomy = taxonomy or {
            "rh_gestao_pessoas": {
                "subcategories": [
                    "recruitment", "layoffs", "benefits", "payroll",
                    "culture_climate", "diversity_inclusion", "union_labor_relations",
                    "training_development", "leadership", "remote_hybrid_work",
                    "health_safety", "performance_evaluation", "workload_hours",
                    "labor_compliance",
                ],
                "keywords": [
                    "hiring", "recruitment", "job openings", "headcount", "talent acquisition",
                    "layoffs", "job cuts", "restructuring", "downsizing", "termination",
                    "salary increase", "compensation", "benefits", "health insurance", "perks",
                    "union", "strike", "labor law", "work hours", "vacation", "remote work", "hybrid",
                    "harassment", "diversity", "inclusion", "employee engagement", "training",
                    "leadership", "management", "workplace culture", "employee satisfaction",
                    "work-life balance", "flexible work", "employee retention", "turnover"
                ]
            },
            "direito_corporativo": {
                "subcategories": [
                    "compliance_regulatory", "contracts_agreements", "corporate_governance",
                    "intellectual_property", "mergers_acquisitions", "tax_law",
                    "data_privacy", "antitrust", "securities_law", "environmental_law",
                    "employment_law", "bankruptcy", "litigation", "regulatory_changes"
                ],
                "keywords": [
                    "compliance", "regulations", "legal requirements", "regulatory changes",
                    "contracts", "agreements", "legal disputes", "litigation", "lawsuits",
                    "corporate governance", "board of directors", "shareholder rights",
                    "intellectual property", "patents", "trademarks", "copyright", "IP protection",
                    "mergers", "acquisitions", "M&A", "due diligence", "antitrust", "competition law",
                    "data privacy", "GDPR", "data protection", "cybersecurity", "breach",
                    "securities law", "SEC", "financial regulations", "tax law", "taxation",
                    "environmental law", "sustainability regulations", "employment law", "labor law"
                ]
            },
            "marketing_comunicacao_jornalismo": {
                "subcategories": [
                    "digital_marketing", "advertising", "brand_management", "social_media",
                    "content_marketing", "public_relations", "media_relations", "crisis_communication",
                    "market_research", "customer_experience", "ecommerce", "influencer_marketing",
                    "data_analytics", "journalism", "media_industry", "publishing"
                ],
                "keywords": [
                    "marketing", "advertising", "brand", "campaign", "digital marketing",
                    "social media", "content marketing", "SEO", "SEM", "email marketing",
                    "public relations", "PR", "media relations", "press release", "crisis communication",
                    "brand reputation", "customer experience", "CX", "user experience", "UX",
                    "ecommerce", "online retail", "influencer marketing", "social media influencers",
                    "data analytics", "marketing analytics", "customer insights", "market research",
                    "journalism", "media", "publishing", "news", "editorial", "content creation",
                    "media industry", "broadcasting", "streaming", "podcasts", "viral content"
                ]
            }
        }

        self.segmentation_stats = {
            "total_processed": 0,
            "categories_found": {},
            "avg_confidence": 0.0,
            "processing_time": 0.0,
            "low_confidence": 0,
        }

    # --------------- Public API ---------------

    def segment_content_intelligently(
        self, content_items: List[Dict[str, Any]]
    ) -> Dict[str, List[SegmentedContent]]:
        start = time.time()
        self.logger.info("🧠 Segmentação iniciando para %d itens", len(content_items))

        buckets: Dict[str, List[SegmentedContent]] = {}

        for batch in self._chunk(content_items, self.batch_size):
            results = self._segment_batch(batch)
            for seg in results:
                if not seg:
                    continue
                cat = seg.category.value
                buckets.setdefault(cat, []).append(seg)
                self.segmentation_stats["total_processed"] += 1
                self.segmentation_stats["categories_found"].setdefault(cat, 0)
                self.segmentation_stats["categories_found"][cat] += 1
                if seg.confidence_score < self.confidence_threshold:
                    self.segmentation_stats["low_confidence"] += 1

        # finish stats
        if self.segmentation_stats["total_processed"]:
            s = 0.0
            for items in buckets.values():
                for it in items:
                    s += it.confidence_score
            self.segmentation_stats["avg_confidence"] = s / self.segmentation_stats["total_processed"]
        self.segmentation_stats["processing_time"] = time.time() - start
        self.logger.info("🎯 Segmentação concluída em %.2fs", self.segmentation_stats["processing_time"])
        return buckets

    # --------------- Core ---------------

    def _segment_batch(self, items: List[Dict[str, Any]]) -> List[Optional[SegmentedContent]]:
        if not items:
            return []

        prompt = self._build_prompt(items)
        schema = self._json_schema(len(items))

        try:
            data = self.ai_service.analyze_json(prompt, schema)
            parsed = data.get("results", [])
            self.logger.debug("✅ IA retornou %d itens de %d solicitados", len(parsed), len(items))
        except Exception as e:
            self.logger.warning("AI segmentation falhou; aplicando heurística simplificada: %s", e)
            parsed = [self._heuristic_segment(x) for x in items]

        out: List[Optional[SegmentedContent]] = []
        for raw, original in zip(parsed, items):
            seg = self._coerce_segment(original, raw)
            if seg and seg.confidence_score < self.confidence_threshold:
                seg = self._escalate_low_confidence(seg, original)
            out.append(seg)
        return out

    def _escalate_low_confidence(self, seg: SegmentedContent, item: Dict[str, Any]) -> SegmentedContent:
        """If low confidence, ask top-2 categories and tie-break with keyword hits."""
        try:
            compact = {
                "title": item.get("title", "")[:160],
                "content": (item.get("content") or "")[:1200],
                "current": seg.category.value,
            }
            instruction = (
                "Dado o item abaixo, forneça as 2 categorias mais prováveis (entre rh_gestao_pessoas/direito_corporativo/marketing_comunicacao_jornalismo) com confianca (0-1) e breve razão. "
                "Responda JSON {candidates:[{category,confidence,reason}]}."
            )
            schema = {
                "type": "object",
                "properties": {
                    "candidates": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "category": {"type": "string"},
                                "confidence": {"type": "number"},
                                "reason": {"type": "string"},
                            },
                            "required": ["category", "confidence"],
                        },
                        "minItems": 1,
                        "maxItems": 2,
                    }
                },
                "required": ["candidates"],
            }
            payload = json.dumps({"instruction": instruction, "item": compact}, ensure_ascii=False)
            resp = self.ai_service.analyze_json(payload, schema)
            cands = resp.get("candidates", [])

            best_cat = seg.category.value
            best_conf = seg.confidence_score
            text = (item.get("title", "") + "\n" + (item.get("content", "") or "")).lower()
            for c in cands:
                cat = c.get("category", best_cat)
                conf = float(c.get("confidence", 0))
                hits = self._keyword_hits(cat, text)
                score = 0.7 * conf + 0.3 * hits
                baseline = 0.7 * best_conf + 0.3 * self._keyword_hits(best_cat, text)
                if score > baseline:
                    best_cat, best_conf = cat, conf
            if best_cat in ContentCategory._value2member_map_:
                seg.category = ContentCategory(best_cat)
                seg.confidence_score = max(seg.confidence_score, best_conf)
            return seg
        except Exception:
            return seg

    # --------------- Prompting ---------------

    def _build_prompt(self, items: List[Dict[str, Any]]) -> str:
        compact_items = []
        for it in items:
            compact_items.append({
                "id": it.get("id", ""),
                "title": (it.get("title") or "")[:160],
                "content": (it.get("content") or "")[:1200],
            })
        guidance = {
            "task": (
                "Categorize each item in EXACTLY one of: rh_gestao_pessoas, direito_corporativo, marketing_comunicacao_jornalismo. "
                "Also use subcategories and keywords inspired by the taxonomy below. Return valid JSON."
            ),
            "taxonomy": self.taxonomy,
            "rubric": (
                "Precision > Coverage. Prefer DIREITO_CORPORATIVO for regulation/law/privacy/processes; "
                "RH_GESTAO_PESSOAS for people/employment/culture themes; "
                "MARKETING_COMUNICACAO_JORNALISMO for media/campaigns/press. When in doubt: marketing_comunicacao_jornalismo."
            ),
        }
        return json.dumps({"guidance": guidance, "items": compact_items}, ensure_ascii=False)

    def _json_schema(self, n: int) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "results": {
                    "type": "array",
                    "minItems": 1,
                    "maxItems": n,
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "category": {"type": "string", "enum": [c.value for c in ContentCategory]},
                            "confidence": {"type": "number"},
                            "subcategories": {"type": "array", "items": {"type": "string"}},
                            "keywords": {"type": "array", "items": {"type": "string"}},
                            "sentiment": {"type": "string", "enum": ["positive", "negative", "neutral"]},
                            "relevance": {"type": "number"},
                            "reasoning": {"type": "string"},
                        },
                        "required": ["id", "category", "confidence", "subcategories", "keywords", "sentiment", "relevance"],
                    },
                }
            },
            "required": ["results"],
        }

    # --------------- Validation & Fallbacks ---------------

    def _coerce_segment(self, original: Dict[str, Any], raw: Dict[str, Any]) -> Optional[SegmentedContent]:
        try:
            cat = raw.get("category", ContentCategory.MARKETING_COMUNICACAO_JORNALISMO.value)
            if cat not in ContentCategory._value2member_map_:
                cat = ContentCategory.MARKETING_COMUNICACAO_JORNALISMO.value
            allowed_subs = set(self.taxonomy.get(cat, {}).get("subcategories", []))
            subs = [s for s in (raw.get("subcategories") or []) if s in allowed_subs][:5]
            kws = []
            for k in (raw.get("keywords") or [])[:12]:
                k = str(k).strip().lower()
                if k and k not in kws:
                    kws.append(k)
            if not kws:
                kws = self.taxonomy.get(cat, {}).get("keywords", [])[:5]
            sentiment = raw.get("sentiment", "neutral")
            if sentiment not in ["positive", "negative", "neutral"]:
                sentiment = "neutral"
            conf = float(raw.get("confidence", 0) or 0)
            rel = float(raw.get("relevance", 0) or 0)
            reasoning = (raw.get("reasoning") or "")[:280]
            return SegmentedContent(
                id=str(raw.get("id") or original.get("id") or ""),
                title=str(original.get("title") or ""),
                content=str(original.get("content") or ""),
                category=ContentCategory(cat),
                confidence_score=conf,
                subcategories=subs,
                keywords=kws,
                sentiment=sentiment,
                relevance_score=rel,
                reasoning=reasoning,
            )
        except Exception as e:
            self.logger.error("Coercion failure: %s", e)
            return None

    def _heuristic_segment(self, item: Dict[str, Any]) -> Dict[str, Any]:
        text = ((item.get("title") or "") + "\n" + (item.get("content") or "")).lower()
        choices = [c.value for c in ContentCategory]
        best = max(choices, key=lambda c: self._keyword_hits(c, text))
        return {
            "id": item.get("id", ""),
            "category": best,
            "confidence": 0.55,
            "subcategories": [],
            "keywords": list({w for w in text.split() if len(w) > 5})[:6],
            "sentiment": "neutral",
            "relevance": 0.5,
            "reasoning": "heuristic",
        }

    def _keyword_hits(self, cat: str, text: str) -> int:
        hints = [k.lower() for k in self.taxonomy.get(cat, {}).get("keywords", [])]
        return sum(1 for k in hints if k in text)

    # --------------- Utils ---------------

    def _chunk(self, seq: List[Any], n: int) -> List[List[Any]]:
        return [seq[i : i + n] for i in range(0, len(seq), n)]
