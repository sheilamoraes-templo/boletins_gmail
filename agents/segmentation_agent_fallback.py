#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 02: Segmentation Agent (Modo Fallback)
============================================================

Versão offline do Segmentation Agent que funciona sem IA.
Usa apenas análise de palavras-chave e heurísticas para categorizar conteúdo.

Segmentos: RH & Gestão de Pessoas, Direito Corporativo, Marketing/Comunicação/Jornalismo
"""

import logging
import time
import re
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional

from config.settings import PROCESSING_CONFIG, SEGMENTATION_CONFIG

# ============================================================================
# ESTRUTURAS DE DADOS (mesmas do agent original)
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
# AGENT DE SEGMENTAÇÃO FALLBACK
# ============================================================================

class SegmentationAgentFallback:
    """Agent de segmentação que funciona completamente offline."""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.confidence_threshold = SEGMENTATION_CONFIG['min_confidence']
        
        # Taxonomia expandida com palavras-chave em português e inglês
        self.taxonomy = {
            "rh_gestao_pessoas": {
                "keywords": [
                    # Português
                    "recursos humanos", "rh", "gestão de pessoas", "funcionários", "empregados",
                    "contratação", "demissão", "salário", "benefícios", "folha de pagamento",
                    "treinamento", "desenvolvimento", "liderança", "gestão", "cultura organizacional",
                    "diversidade", "inclusão", "trabalho remoto", "home office", "jornada de trabalho",
                    "férias", "licença", "sindicato", "greve", "direitos trabalhistas",
                    "clima organizacional", "engajamento", "satisfação", "turnover", "retenção",
                    "avaliação de desempenho", "promoção", "carreira", "sucessão", "mentoria",
                    
                    # Inglês
                    "hiring", "recruitment", "job openings", "headcount", "talent acquisition",
                    "layoffs", "job cuts", "restructuring", "downsizing", "termination",
                    "salary", "compensation", "benefits", "health insurance", "perks",
                    "union", "strike", "labor law", "work hours", "vacation", "remote work", "hybrid",
                    "harassment", "diversity", "inclusion", "employee engagement", "training",
                    "leadership", "management", "workplace culture", "employee satisfaction",
                    "work-life balance", "flexible work", "employee retention", "turnover"
                ],
                "subcategories": [
                    "recruitment", "layoffs", "benefits", "payroll", "culture_climate",
                    "diversity_inclusion", "union_labor_relations", "training_development",
                    "leadership", "remote_hybrid_work", "health_safety", "performance_evaluation"
                ]
            },
            "direito_corporativo": {
                "keywords": [
                    # Português
                    "direito corporativo", "direito empresarial", "compliance", "regulamentação",
                    "lei", "legislação", "jurídico", "advocacia", "tribunal", "justiça",
                    "contrato", "acordo", "litígio", "processo", "ação judicial",
                    "propriedade intelectual", "patente", "marca", "copyright", "direitos autorais",
                    "fusão", "aquisição", "m&a", "due diligence", "antitrust", "concorrência",
                    "privacidade de dados", "lgpd", "proteção de dados", "cybersecurity", "vazamento",
                    "direito tributário", "impostos", "tributação", "fiscal", "receita federal",
                    "direito ambiental", "sustentabilidade", "meio ambiente", "licenciamento",
                    "governança corporativa", "conselho de administração", "acionistas",
                    "direito trabalhista", "clt", "consolidação das leis do trabalho",
                    
                    # Inglês
                    "compliance", "regulations", "legal requirements", "regulatory changes",
                    "contracts", "agreements", "legal disputes", "litigation", "lawsuits",
                    "corporate governance", "board of directors", "shareholder rights",
                    "intellectual property", "patents", "trademarks", "copyright", "IP protection",
                    "mergers", "acquisitions", "M&A", "due diligence", "antitrust", "competition law",
                    "data privacy", "GDPR", "data protection", "cybersecurity", "breach",
                    "securities law", "SEC", "financial regulations", "tax law", "taxation",
                    "environmental law", "sustainability regulations", "employment law", "labor law"
                ],
                "subcategories": [
                    "compliance_regulatory", "contracts_agreements", "corporate_governance",
                    "intellectual_property", "mergers_acquisitions", "tax_law",
                    "data_privacy", "antitrust", "securities_law", "environmental_law",
                    "employment_law", "bankruptcy", "litigation", "regulatory_changes"
                ]
            },
            "marketing_comunicacao_jornalismo": {
                "keywords": [
                    # Português
                    "marketing", "comunicação", "jornalismo", "mídia", "publicidade",
                    "campanha", "marca", "branding", "marketing digital", "redes sociais",
                    "conteúdo", "seo", "sem", "email marketing", "relações públicas", "rp",
                    "imprensa", "comunicado", "crise de comunicação", "reputação da marca",
                    "experiência do cliente", "cx", "experiência do usuário", "ux",
                    "e-commerce", "vendas online", "influencer", "influenciador",
                    "analytics", "métricas", "insights", "pesquisa de mercado",
                    "jornalismo", "editorial", "criação de conteúdo", "broadcasting",
                    "streaming", "podcast", "vídeo viral", "conteúdo viral",
                    
                    # Inglês
                    "marketing", "advertising", "brand", "campaign", "digital marketing",
                    "social media", "content marketing", "SEO", "SEM", "email marketing",
                    "public relations", "PR", "media relations", "press release", "crisis communication",
                    "brand reputation", "customer experience", "CX", "user experience", "UX",
                    "ecommerce", "online retail", "influencer marketing", "social media influencers",
                    "data analytics", "marketing analytics", "customer insights", "market research",
                    "journalism", "media", "publishing", "news", "editorial", "content creation",
                    "media industry", "broadcasting", "streaming", "podcasts", "viral content"
                ],
                "subcategories": [
                    "digital_marketing", "advertising", "brand_management", "social_media",
                    "content_marketing", "public_relations", "media_relations", "crisis_communication",
                    "market_research", "customer_experience", "ecommerce", "influencer_marketing",
                    "data_analytics", "journalism", "media_industry", "publishing"
                ]
            }
        }
        
        # Padrões de exclusão para melhorar precisão
        self.exclusion_patterns = {
            "rh_gestao_pessoas": [
                "legal", "law", "compliance", "regulation", "court", "tribunal"
            ],
            "direito_corporativo": [
                "marketing", "advertising", "social media", "content", "campaign"
            ],
            "marketing_comunicacao_jornalismo": [
                "legal", "compliance", "hr", "human resources", "employment"
            ]
        }

    def segment_content_intelligently(self, content_items: List[Dict[str, Any]]) -> Dict[str, List[SegmentedContent]]:
        """Segmenta conteúdo usando apenas análise de palavras-chave."""
        start_time = time.time()
        self.logger.info(f"🧠 Segmentação fallback iniciando para {len(content_items)} itens")
        
        buckets: Dict[str, List[SegmentedContent]] = {}
        total_confidence = 0.0
        processed_count = 0
        
        for item in content_items:
            try:
                segmented_item = self._segment_single_item(item)
                if segmented_item:
                    category = segmented_item.category.value
                    buckets.setdefault(category, []).append(segmented_item)
                    total_confidence += segmented_item.confidence_score
                    processed_count += 1
                    
            except Exception as e:
                self.logger.error(f"Erro ao segmentar item {item.get('id', 'unknown')}: {e}")
                continue
        
        # Calcular estatísticas
        avg_confidence = total_confidence / max(processed_count, 1)
        processing_time = time.time() - start_time
        
        self.logger.info(f"🎯 Segmentação fallback concluída em {processing_time:.2f}s")
        self.logger.info(f"📊 Processados: {processed_count} itens, confiança média: {avg_confidence:.2f}")
        
        return buckets

    def _segment_single_item(self, item: Dict[str, Any]) -> Optional[SegmentedContent]:
        """Segmenta um item individual usando análise de palavras-chave."""
        try:
            # Extrair texto para análise
            title = item.get("title", "")
            content = item.get("content", "")
            text = f"{title} {content}".lower()
            
            # Calcular scores para cada categoria
            category_scores = {}
            for category, data in self.taxonomy.items():
                score = self._calculate_category_score(text, category, data)
                category_scores[category] = score
            
            # Encontrar melhor categoria
            best_category = max(category_scores.items(), key=lambda x: x[1])
            category_name, confidence = best_category
            
            # Aplicar exclusões se necessário
            if confidence < 0.7:  # Baixa confiança, aplicar exclusões
                category_name = self._apply_exclusion_rules(text, category_scores)
                confidence = category_scores[category_name]
            
            # Extrair palavras-chave encontradas
            keywords = self._extract_keywords(text, category_name)
            
            # Determinar subcategorias
            subcategories = self._determine_subcategories(text, category_name)
            
            # Análise de sentimento simples
            sentiment = self._analyze_sentiment(text)
            
            # Calcular relevância
            relevance = min(confidence * 1.2, 1.0)  # Boost ligeiro para relevância
            
            # Criar objeto SegmentedContent
            segmented_content = SegmentedContent(
                id=str(item.get("id", "")),
                title=title,
                content=content,
                category=ContentCategory(category_name),
                confidence_score=confidence,
                subcategories=subcategories,
                keywords=keywords,
                sentiment=sentiment,
                relevance_score=relevance,
                reasoning=f"Fallback analysis: {len(keywords)} keywords found"
            )
            
            return segmented_content
            
        except Exception as e:
            self.logger.error(f"Erro ao segmentar item: {e}")
            return None

    def _calculate_category_score(self, text: str, category: str, data: Dict) -> float:
        """Calcula score de uma categoria baseado em palavras-chave."""
        keywords = data.get("keywords", [])
        
        # Contar ocorrências de palavras-chave
        keyword_hits = 0
        total_keywords = len(keywords)
        
        for keyword in keywords:
            if keyword.lower() in text:
                keyword_hits += 1
        
        # Calcular score baseado em densidade de palavras-chave
        if total_keywords == 0:
            return 0.0
        
        base_score = keyword_hits / total_keywords
        
        # Boost para títulos (palavras-chave no título têm mais peso)
        title_boost = 0.0
        title_text = text.split('\n')[0] if '\n' in text else text[:100]
        for keyword in keywords:
            if keyword.lower() in title_text.lower():
                title_boost += 0.1
        
        # Score final com boost do título
        final_score = min(base_score + title_boost, 1.0)
        
        return final_score

    def _apply_exclusion_rules(self, text: str, category_scores: Dict[str, float]) -> str:
        """Aplica regras de exclusão para melhorar precisão."""
        best_category = max(category_scores.items(), key=lambda x: x[1])[0]
        
        # Verificar padrões de exclusão
        for category, exclusion_patterns in self.exclusion_patterns.items():
            if category == best_category:
                continue
                
            exclusion_hits = sum(1 for pattern in exclusion_patterns if pattern.lower() in text)
            if exclusion_hits > 2:  # Muitos padrões de exclusão encontrados
                self.logger.debug(f"Aplicando exclusão: {best_category} -> {category}")
                return category
        
        return best_category

    def _extract_keywords(self, text: str, category: str) -> List[str]:
        """Extrai palavras-chave encontradas no texto."""
        keywords = self.taxonomy[category]["keywords"]
        found_keywords = []
        
        for keyword in keywords:
            if keyword.lower() in text:
                found_keywords.append(keyword)
        
        # Limitar número de palavras-chave
        return found_keywords[:10]

    def _determine_subcategories(self, text: str, category: str) -> List[str]:
        """Determina subcategorias baseado no conteúdo."""
        subcategories = self.taxonomy[category]["subcategories"]
        found_subcategories = []
        
        # Mapeamento de palavras-chave para subcategorias
        subcategory_mapping = {
            "recruitment": ["hiring", "recruitment", "job openings", "contratação"],
            "layoffs": ["layoffs", "job cuts", "downsizing", "demissão"],
            "benefits": ["benefits", "compensation", "salary", "benefícios", "salário"],
            "compliance_regulatory": ["compliance", "regulations", "legal", "compliance"],
            "contracts_agreements": ["contracts", "agreements", "contrato", "acordo"],
            "digital_marketing": ["digital marketing", "seo", "sem", "marketing digital"],
            "social_media": ["social media", "redes sociais", "facebook", "twitter", "instagram"],
            "content_marketing": ["content marketing", "conteúdo", "blog", "artigo"]
        }
        
        for subcategory in subcategories:
            if subcategory in subcategory_mapping:
                keywords = subcategory_mapping[subcategory]
                if any(keyword.lower() in text for keyword in keywords):
                    found_subcategories.append(subcategory)
        
        return found_subcategories[:3]  # Máximo 3 subcategorias

    def _analyze_sentiment(self, text: str) -> str:
        """Análise de sentimento simples baseada em palavras-chave."""
        positive_words = [
            "crescimento", "aumento", "melhoria", "sucesso", "inovação", "oportunidade",
            "growth", "increase", "improvement", "success", "innovation", "opportunity"
        ]
        
        negative_words = [
            "crise", "problema", "declínio", "redução", "falha", "risco", "ameaça",
            "crisis", "problem", "decline", "reduction", "failure", "risk", "threat"
        ]
        
        positive_count = sum(1 for word in positive_words if word.lower() in text)
        negative_count = sum(1 for word in negative_words if word.lower() in text)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

# ============================================================================
# TESTE DO AGENT FALLBACK
# ============================================================================

def test_fallback_segmentation():
    """Testa o agent de segmentação fallback."""
    import logging
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Criar agent
    agent = SegmentationAgentFallback(logger)
    
    # Dados de teste
    test_items = [
        {
            "id": "1",
            "title": "Nova política de trabalho remoto da empresa",
            "content": "A empresa anunciou uma nova política de trabalho remoto que permite aos funcionários trabalhar de casa três dias por semana."
        },
        {
            "id": "2", 
            "title": "Mudanças na legislação trabalhista",
            "content": "O governo anunciou novas mudanças na CLT que afetarão as empresas e trabalhadores."
        },
        {
            "id": "3",
            "title": "Campanha de marketing digital aumenta vendas",
            "content": "A nova campanha de marketing digital resultou em um aumento de 30% nas vendas online."
        }
    ]
    
    # Testar segmentação
    result = agent.segment_content_intelligently(test_items)
    
    print("Resultado da segmentação fallback:")
    for category, items in result.items():
        print(f"\n{category}:")
        for item in items:
            print(f"  - {item.title} (confiança: {item.confidence_score:.2f})")
            print(f"    Keywords: {item.keywords[:3]}")
            print(f"    Sentimento: {item.sentiment}")

if __name__ == "__main__":
    test_fallback_segmentation()
