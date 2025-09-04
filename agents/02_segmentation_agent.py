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

        # Taxonomia focada em manchetes
        self.taxonomy = taxonomy or {
            "rh_gestao_pessoas": {
                "subcategories": [
                    "recrutamento", "demissao", "beneficios", "folha_pagamento",
                    "clima_cultura", "diversidade_inclusao", "sindicato_relacoes_trabalho",
                    "treinamento_desenvolvimento", "lideranca", "trabalho_remoto_hibrido",
                    "saude_seguranca", "performance_avaliacao", "jornada_carga_horaria",
                    "compliance_trabalhista",
                ],
                "keywords": [
                    "contratação", "contratar", "vagas", "seleção", "recrutamento", "headcount",
                    "demissão", "desligamento", "corte de vagas", "layoff", "reestruturação",
                    "aumento salarial", "salário", "benefícios", "vale", "plano de saúde",
                    "sindicato", "greve", "CLT", "jornada", "férias", "home office", "híbrido",
                    "assédio", "diversidade", "inclusão", "engajamento", "treinamento",
                    "capacitação", "promoção", "liderança", "cultura", "clima", "teletrabalho",
                ],
            },
            "direito_corporativo": {
                "subcategories": [
                    "trabalhista", "tributario", "societario", "regulacao_setorial",
                    "privacidade_dados", "compliance_integridade", "concorrencia_antitruste",
                    "contratos", "propriedade_intelectual", "ambiental", "consumidor",
                    "governanca_corporativa", "responsabilidade_social", "mercado_capitais",
                ],
                "keywords": [
                    "lei", "legislação", "regulamentação", "compliance", "auditoria",
                    "imposto", "tributo", "fiscal", "tributário", "sociedade", "empresa",
                    "contrato", "cláusula", "penalidade", "multa", "sanção", "processo",
                    "litígio", "arbitragem", "privacy", "LGPD", "dados pessoais",
                    "propriedade intelectual", "patente", "marca", "direito autoral",
                    "concorrência", "antitruste", "fusão", "aquisição", "governança",
                ],
            },
            "marketing_comunicacao_jornalismo": {
                "subcategories": [
                    "marketing_digital", "publicidade", "branding", "comunicacao_corporativa",
                    "redes_sociais", "influencer", "content_marketing", "seo_sem",
                    "analytics_dados", "crm", "automacao", "ecommerce", "mobile_marketing",
                    "video_marketing", "podcast", "jornalismo", "media", "pr",
                ],
                "keywords": [
                    "marketing", "publicidade", "anúncio", "campanha", "branding",
                    "marca", "comunicação", "mídia", "social media", "influencer",
                    "SEO", "tráfego", "conversão", "lead", "funnel", "CRM", "automation",
                    "analytics", "dados", "performance", "ROI", "CTR", "CPC", "CPM",
                    "e-commerce", "vendas", "customer experience", "UX", "design",
                    "conteúdo", "blog", "newsletter", "email marketing", "mídia paga",
                ],
            },
        }
                    "consumidor",
                    "sancoes_multas",
                    "jurisprudencia_decisoes",
                    "fiscalizacao",
                ],
                "keywords": [
                    "STF", "STJ", "TST", "decisão judicial", "liminar", "sentença", "jurisprudência", "ação civil",
                    "processo", "autuação", "multa", "fiscalização", "ANPD", "LGPD", "GDPR", "privacidade",
                    "dados pessoais", "compliance", "due diligence", "regulação", "agência reguladora", "CVM", "Bacen",
                    "Anatel", "Anvisa", "CADE", "tributo", "tributário", "imposto", "ICMS", "ISS", "IRPJ", "alíquota",
                    "arrecadação", "planejamento tributário", "societário", "assembleia", "acionista", "governança",
                    "conselho", "contrato", "cláusula", "M&A", "fusão", "aquisição",
                ],
            },
            "marketing_comunicacao_jornalismo": {
                "subcategories": [
                    "branding_marca",
                    "campanha_publicitaria",
                    "midia_paga",
                    "midia_own_earned",
                    "redes_sociais",
                    "conteudo_editorial",
                    "imprensa_relacoes_publicas",
                    "seo",
                    "produto_lancamento",
                    "eventos_patrocinios",
                    "audiovisual_podcast",
                    "medicao_metricas",
                    "crise_comunicacao",
                    "jornalismo_investigativo",
                ],
                "keywords": [
                    "marca", "branding", "reposicionamento", "campanha", "anúncio", "propaganda", "criativo", "slogan",
                    "lançamento", "engajamento", "alcance", "audiência", "mídia", "CPC", "CTR", "CPM", "conversão",
                    "leads", "SEO", "algoritmo", "Google", "TikTok", "Instagram", "YouTube", "Twitter", "X", "social",
                    "viral", "influenciador", "imprensa", "coletiva", "release", "reportagem", "entrevista", "apuração",
                    "cobertura", "editorial", "redação", "pauta", "nota", "PR", "crise de imagem", "storytelling",
                    "patrocínio", "evento", "podcast", "vídeo",
                ],
            },
        }

        self.segmentation_stats = {
            "total_processed": 0,
            "categories_found": {},
            "avg_confidence": 0.0,
            "processing_time": 0.0,
            "low_confidence": 0,
        }

    # --------------- Public API ---------------

    async def segment_content_intelligently(
        self, content_items: List[Dict[str, Any]]
    ) -> Dict[str, List[SegmentedContent]]:
        start = asyncio.get_event_loop().time()
        self.logger.info("🧠 Segmentação iniciando para %d itens", len(content_items))

        buckets: Dict[str, List[SegmentedContent]] = {}

        for batch in self._chunk(content_items, self.batch_size):
            results = await self._segment_batch(batch)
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
        self.segmentation_stats["processing_time"] = asyncio.get_event_loop().time() - start
        self.logger.info("🎯 Segmentação concluída em %.2fs", self.segmentation_stats["processing_time"])
        return buckets

    # --------------- Core ---------------

    async def _segment_batch(self, items: List[Dict[str, Any]]) -> List[Optional[SegmentedContent]]:
        if not items:
            return []

        prompt = self._build_prompt(items)
        schema = self._json_schema(len(items))

        try:
            data = await self.ai_service.analyze_json(prompt, schema)
            parsed = data.get("results", [])
        except Exception as e:
            self.logger.exception("AI segmentation falhou; aplicando heurística simplificada: %s", e)
            parsed = [self._heuristic_segment(x) for x in items]

        out: List[Optional[SegmentedContent]] = []
        for raw, original in zip(parsed, items):
            seg = self._coerce_segment(original, raw)
            if seg and seg.confidence_score < self.confidence_threshold:
                seg = await self._escalate_low_confidence(seg, original)
            out.append(seg)
        return out

    async def _escalate_low_confidence(self, seg: SegmentedContent, item: Dict[str, Any]) -> SegmentedContent:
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
            resp = await self.ai_service.analyze_json(payload, schema)
            cands = resp.get("candidates", [])

            best_cat = seg.category.value
            best_conf = seg.confidence_score
            text = (item.get("title", "") + "
" + (item.get("content", "") or "")).lower()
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
                "Categorize cada item em EXACTAMENTE uma de: rh_gestao_pessoas, direito_corporativo, marketing_comunicacao_jornalismo. "
                "Use também subcategories e keywords inspiradas na taxonomia abaixo. Retorne JSON válido."
            ),
            "taxonomy": self.taxonomy,
            "rubric": (
                "Precisão > Abrangência. Prefira DIREITO_CORPORATIVO para regulação/lei/privacidade/processos; "
                "RH_GESTAO_PESSOAS para temas de pessoas/emprego/cultura; "
                "MARKETING_COMUNICACAO_JORNALISMO para mídia/campanhas/imprensa. Quando em dúvida: marketing_comunicacao_jornalismo."
            ),
        }
        return json.dumps({"guidance": guidance, "items": compact_items}, ensure_ascii=False)

    def _json_schema(self, n: int) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "results": {
                    "type": "array",
                    "minItems": n,
                    "maxItems": n,
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "category": {"type": "string", "enum": [c.value for c in ContentCategory]},
                            "confidence": {"type": "number"},
                            "subcategories": {"type": "array", "items": {"type": "string"}},
                            "keywords": {"type": "array", "items": {"type": "string"}},
                            "sentiment": {"type": "string", "enum": ["positivo", "negativo", "neutral"]},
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
            if sentiment not in ["positivo", "negativo", "neutral"]:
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
        text = ((item.get("title") or "") + "
" + (item.get("content") or "")).lower()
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
