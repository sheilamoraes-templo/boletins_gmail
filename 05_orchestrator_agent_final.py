#!/usr/bin/env python3
"""
Orchestrator Agent — FINAL (integração completa)
-----------------------------------------------
• Integra Collection → Reading → Segmentation (3 segmentos) → Bulletin (por segmento)
• Usa as versões melhoradas criadas no canvas
• Pronto para injetar seu cliente OpenRouter em `ai_service`

Arquivos esperados no PYTHONPATH (mesma pasta):
- 01_collection_agent_improved.py        (NewsletterCollectionAgent, NewsletterSource)
- 03_reading_and_05_orchestrator_improved.py (ReadingAgentImproved)
- 02_segmentation_agent_improved.py     (SegmentationAgent + ContentCategory)  # arquivo atualizado
- 04_bulletin_agent_improved.py         (BulletinAgentImproved)

Se seus nomes estiverem diferentes, ajuste os imports abaixo.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict

# === Imports dos agentes melhorados ===
from 01_collection_agent_improved import NewsletterCollectionAgent, NewsletterSource
from 03_reading_and_05_orchestrator_improved import ReadingAgentImproved
from 02_segmentation_agent_improved import SegmentationAgent
from 04_bulletin_agent_improved import BulletinAgentImproved

# === Exemplo de ai_service (placeholder) ===
class AIService:  # substitua pelo wrapper do OpenRouter
    def __init__(self, client):
        self.client = client
    async def analyze_json(self, prompt: str, schema: dict) -> dict:
        # Implemente sua chamada OpenRouter aqui (JSON mode + temperature baixa)
        raise NotImplementedError("Plugue seu cliente OpenRouter aqui.")

# === Orquestrador Final ===
class OrchestratorAgentFinal:
    def __init__(self, collection: NewsletterCollectionAgent, reading: ReadingAgentImproved,
                 segmentation: SegmentationAgent, bulletin: BulletinAgentImproved,
                 *, logger: logging.Logger | None = None) -> None:
        self.collection = collection
        self.reading = reading
        self.segmentation = segmentation
        self.bulletin = bulletin
        self.logger = logger or logging.getLogger(__name__)

    async def run(self) -> Dict[str, Any]:
        self.logger.info("[1/4] Coletando newsletters…")
        collected_by_source: Dict[str, Any] = await self.collection.collect_intelligent_newsletters(
            sources=list(self.collection.query_by_source.keys())
        )

        # Agrega links para leitura
        links = []
        for items in collected_by_source.values():
            for n in items:
                links.extend(n.links or [])
        self.logger.info("Links a ler: %d", len(links))

        self.logger.info("[2/4] Lendo artigos…")
        articles = await self.reading.read_many(links)

        # Prepara para segmentação
        items_for_seg = [{"id": a.url, "title": a.title, "content": a.text} for a in articles]

        self.logger.info("[3/4] Segmentando…")
        buckets = await self.segmentation.segment_content_intelligently(items_for_seg)

        # Achata para o boletim
        segmented_list = []
        for cat, lst in buckets.items():
            for seg in lst:
                segmented_list.append({
                    "id": seg.id,
                    "title": seg.title,
                    "content": seg.content,
                    "category": seg.category.value,
                    "confidence": seg.confidence_score,
                    "keywords": seg.keywords,
                    "subcategories": seg.subcategories,
                    "sentiment": seg.sentiment,
                    "relevance": seg.relevance_score,
                })

        self.logger.info("[4/4] Gerando boletim…")
        bulletin = await self.bulletin.generate_bulletin(segmented_list)

        return {
            "collected": collected_by_source,
            "read_stats": self.reading.stats,
            "segmentation": buckets,
            "bulletin": bulletin,
        }

# === Runner (exemplo) ===
async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    # 1) Construa/importe seu gmail_service (googleapiclient) e seu ai_service (OpenRouter)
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
