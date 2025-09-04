#!/usr/bin/env python3
"""
Run Pipeline — end-to-end sample runner for Sheila
--------------------------------------------------
How to use:
1) pip install -U google-api-python-client google-auth-httplib2 google-auth-oauthlib \
                  requests bs4 lxml trafilatura readability-lxml aiohttp
2) export OPENROUTER_API_KEY=... ; export OPENROUTER_MODEL=openai/gpt-4o-mini-2024-07-18
3) export GMAIL_CREDENTIALS_JSON=/path/to/credentials.json ; optional GMAIL_TOKEN_PICKLE=./token.pickle
4) python run_pipeline.py
"""
from __future__ import annotations

import asyncio
import logging

from gmail_service_factory import build_gmail_service
from openrouter_ai_service import OpenRouterAIService

from 01_collection_agent_improved import NewsletterCollectionAgent
from 03_reading_and_05_orchestrator_improved import ReadingAgentImproved
from 02_segmentation_agent_improved import SegmentationAgent
from 04_bulletin_agent_improved import BulletinAgentImproved
from 05_orchestrator_agent_final import OrchestratorAgentFinal


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    # 1) Build services
    gmail_service = build_gmail_service()
    ai_service = OpenRouterAIService()

    # 2) Agents
    collection = NewsletterCollectionAgent(gmail_service=gmail_service, ai_service=ai_service)
    reading = ReadingAgentImproved()
    segmentation = SegmentationAgent(ai_service=ai_service)
    bulletin = BulletinAgentImproved(ai_service)

    # 3) Orchestrator
    orch = OrchestratorAgentFinal(collection, reading, segmentation, bulletin)
    result = await orch.run()

    # 4) Print quick digest
    print("\n=== EXECUTIVE SUMMARY ===\n", result.get("bulletin", {}).get("executive_summary", "(sem resumo)"))
    print("\n=== READ STATS ===\n", result.get("read_stats"))

if __name__ == "__main__":
    asyncio.run(main())
