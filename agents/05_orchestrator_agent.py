#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 05: Orchestrator Agent
===========================================

Responsável pela coordenação de todos os Agents.
Funcionalidades:
- Orquestração de todas as fases
- Monitoramento de performance
- Geração de relatórios consolidados
- Verificação de saúde do sistema

Integra Collection → Reading → Segmentation (3 segmentos) → Bulletin (por segmento)
Usa as versões melhoradas criadas no canvas
Pronto para injetar seu cliente OpenRouter em `ai_service`
"""

import asyncio
import logging
from datetime import datetime
from dataclasses import dataclass

from agents.02_segmentation_agent import SegmentationAgent, SegmentationResult
from typing import Any, Dict, List, Optional
from agents.04_bulletin_agent import BulletinAgent, BulletinResult
from services.gmail_service import GmailService
from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

@dataclass
class OrchestrationResult:
    """Resultado da orquestração completa."""
    collection_result: CollectionResult
    reading_result: ReadingResult
    segmentation_result: SegmentationResult
    bulletin_result: BulletinResult
    total_processing_time: float
    success: bool
    errors: List[str]
    generated_date: datetime

# ============================================================================
# AGENT ORQUESTRADOR
# ============================================================================

class OrchestratorAgent:
    """Agent responsável pela orquestração de todo o pipeline."""
    
    def __init__(
        self,
        gmail_service: GmailService,
        ai_service: AIService,
        logger: logging.Logger
    ) -> None:
        self.gmail_service = gmail_service
        self.ai_service = ai_service
        self.logger = logger
        
        # Inicializar todos os agents
        self.collection_agent = CollectionAgent(gmail_service, ai_service, logger)
        self.reading_agent = ReadingAgent(ai_service, logger)
        self.segmentation_agent = SegmentationAgent(ai_service, logger)
        self.bulletin_agent = BulletinAgent(ai_service, logger)

    async def run(self) -> OrchestrationResult:
        """Executa o pipeline completo de orquestração."""
        start_time = datetime.now()
        self.logger.info("🚀 Iniciando pipeline completo de orquestração...")
        
        try:
            # FASE 1: COLETA
            self.logger.info("📧 [1/4] Coletando newsletters...")
            collection_result = await self.collection_agent.collect_intelligent_newsletters()
            
            if not collection_result.relevant_newsletters:
                self.logger.warning("⚠️ Nenhuma newsletter relevante encontrada")
                return OrchestrationResult(
                    collection_result=collection_result,
                    reading_result=ReadingResult(0, 0, 0, [], 0.0, 0.0, []),
                    segmentation_result=SegmentationResult(0, {}, 0.0, 0.0, [], []),
                    bulletin_result=BulletinResult(BulletinOutput("", {}, [], datetime.now(), 0), 0.0, 0, 0, []),
                    total_processing_time=(datetime.now() - start_time).total_seconds(),
                    success=False,
                    errors=["Nenhuma newsletter relevante encontrada"],
                    generated_date=datetime.now()
                )
            
            # Agregar links para leitura
            all_links = []
            for newsletter in collection_result.relevant_newsletters:
                all_links.extend(newsletter.links)
            
            self.logger.info(f"📖 [2/4] Lendo {len(all_links)} artigos...")
            
            # FASE 2: LEITURA
            reading_result = await self.reading_agent.read_articles_completely(all_links)
            
            # Preparar dados para segmentação
            items_for_segmentation = []
            for article in reading_result.articles:
                items_for_segmentation.append({
                    "id": article.id,
                    "title": article.title,
                    "content": article.full_content,
                    "url": article.url,
                    "domain": article.source_domain
                })
            
            self.logger.info(f"🧠 [3/4] Segmentando {len(items_for_segmentation)} artigos...")
            
            # FASE 3: SEGMENTAÇÃO
            segmentation_result = await self.segmentation_agent.segment_content_intelligently(items_for_segmentation)
            
            # Achatar para o boletim
            segmented_list = []
            for segmented_item in segmentation_result.segmented_items:
                segmented_list.append({
                    "id": segmented_item.id,
                    "title": segmented_item.title,
                    "content": segmented_item.content,
                    "category": segmented_item.category.value,
                    "confidence": segmented_item.confidence_score,
                    "keywords": segmented_item.keywords,
                    "subcategories": segmented_item.subcategories,
                    "sentiment": segmented_item.sentiment,
                    "relevance": segmented_item.relevance_score,
                })
            
            self.logger.info(f"📋 [4/4] Gerando boletim com {len(segmented_list)} itens...")
            
            # FASE 4: BOLETIM
            bulletin_result = await self.bulletin_agent.generate_bulletin(segmented_list)
            
            # Calcular tempo total
            total_time = (datetime.now() - start_time).total_seconds()
            
            # Criar resultado final
            result = OrchestrationResult(
                collection_result=collection_result,
                reading_result=reading_result,
                segmentation_result=segmentation_result,
                bulletin_result=bulletin_result,
                total_processing_time=total_time,
                success=True,
                errors=[],
                generated_date=datetime.now()
            )
            
            self.logger.info(f"✅ Pipeline concluído com sucesso em {total_time:.2f}s")
            self._log_summary(result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erro durante orquestração: {e}")
            return OrchestrationResult(
                collection_result=CollectionResult(0, [], 0.0, 0.0, [str(e)]),
                reading_result=ReadingResult(0, 0, 0, [], 0.0, 0.0, [str(e)]),
                segmentation_result=SegmentationResult(0, {}, 0.0, 0.0, [], [str(e)]),
                bulletin_result=BulletinResult(BulletinOutput("", {}, [], datetime.now(), 0), 0.0, 0, 0, [str(e)]),
                total_processing_time=(datetime.now() - start_time).total_seconds(),
                success=False,
                errors=[str(e)],
                generated_date=datetime.now()
            )

    def _log_summary(self, result: OrchestrationResult):
        """Loga um resumo dos resultados."""
        self.logger.info("📊 RESUMO DO PIPELINE:")
        self.logger.info(f"  📧 Newsletters coletadas: {len(result.collection_result.relevant_newsletters)}")
        self.logger.info(f"  📖 Artigos lidos: {result.reading_result.successful_reads}/{result.reading_result.total_articles_processed}")
        self.logger.info(f"  🧠 Itens segmentados: {len(result.segmentation_result.segmented_items)}")
        self.logger.info(f"  📋 Boletim gerado: {result.bulletin_result.segments_processed} segmentos")
        self.logger.info(f"  ⏱️ Tempo total: {result.total_processing_time:.2f}s")
        
        if result.bulletin_result.bulletin.executive_summary:
            self.logger.info("📝 RESUMO EXECUTIVO:")
            self.logger.info(result.bulletin_result.bulletin.executive_summary)

# ============================================================================
# TESTE DO AGENT
# ============================================================================

async def test_orchestrator_agent():
    """Função de teste para o Orchestrator Agent."""
    import logging
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Criar serviços (mock para teste)
    gmail_service = None  # Será implementado
    ai_service = None    # Será implementado
    
    # Criar agent
    agent = OrchestratorAgent(gmail_service, ai_service, logger)
    
    # Testar pipeline
    result = await agent.run()
    
    print(f"Resultado: {result}")

if __name__ == "__main__":
    asyncio.run(test_orchestrator_agent())
    gmail_service = None  # TODO: injete aqui seu serviço autenticado do Gmail
    ai_service = AIService(client=None)  # TODO: injete seu cliente OpenRouter

    # 2) Instancie os agentes
    collection = NewsletterCollectionAgent(gmail_service=gmail_service, ai_service=ai_service)
    reading = ReadingAgentImproved()
    segmentation = SegmentationAgent(ai_service=ai_service)
    bulletin = BulletinAgentImproved(ai_service)

    # 3) Rode o orquestrador final
    orch = OrchestratorAgentFinal(collection, reading, segmentation, bulletin)
    result = await orch.run()

    # 4) Exemplo de pós-processamento (imprimir só o sumário executivo)
    exec_summary = result.get("bulletin", {}).get("executive_summary", "")
    print("\n==== EXECUTIVE SUMMARY ====\n", exec_summary)

if __name__ == "__main__":
    asyncio.run(main())
