#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orquestrador Simplificado - Boletins_gmail
==========================================

Versão simplificada que executa apenas a coleta de dados,
sem processamento de IA, para testar o pipeline básico.
"""

import time
import logging
from datetime import datetime
from typing import Dict, List, Any
from dataclasses import dataclass

from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent, CollectionResult
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class SimpleOrchestrationResult:
    """Resultado simplificado da orquestração."""
    collection_result: CollectionResult
    total_processing_time: float
    success: bool
    errors: List[str]
    data_summary: Dict[str, Any]

class SimpleOrchestrator:
    """Orquestrador simplificado para teste."""
    
    def __init__(self):
        self.gmail_service = GmailService()
        self.ai_service = AIService()
        self.logger = setup_logger(__name__)
        self.collection_agent = CollectionAgent(self.gmail_service, self.ai_service, self.logger)
    
    def run_collection_only(self) -> SimpleOrchestrationResult:
        """Executa apenas a coleta de dados."""
        start_time = time.time()
        errors = []
        
        try:
            self.logger.info("🚀 Iniciando orquestração simplificada...")
            
            # Fase 1: Coleta de newsletters
            self.logger.info("📧 Fase 1: Coleta de newsletters...")
            collection_result = self.collection_agent.collect_all_newsletters()
            self.logger.info(f"✅ Coleta concluída: {len(collection_result.relevant_newsletters)} newsletters coletadas")
            
            # Preparar resumo dos dados
            data_summary = self._generate_data_summary(collection_result)
            
            # Calcular tempo total
            total_time = time.time() - start_time
            
            result = SimpleOrchestrationResult(
                collection_result=collection_result,
                total_processing_time=total_time,
                success=True,
                errors=errors,
                data_summary=data_summary
            )
            
            self.logger.info(f"🎉 Orquestração simplificada concluída em {total_time:.2f}s")
            return result
            
        except Exception as e:
            error_msg = f"Erro na orquestração simplificada: {str(e)}"
            self.logger.error(error_msg)
            errors.append(error_msg)
            
            total_time = time.time() - start_time
            return SimpleOrchestrationResult(
                collection_result=CollectionResult(
                    total_emails_processed=0,
                    relevant_newsletters=[],
                    processing_time=0.0,
                    success_rate=0.0,
                    errors=[error_msg]
                ),
                total_processing_time=total_time,
                success=False,
                errors=errors,
                data_summary={}
            )
    
    def _generate_data_summary(self, collection_result: CollectionResult) -> Dict[str, Any]:
        """Gera resumo dos dados coletados."""
        summary = {
            "total_newsletters": len(collection_result.relevant_newsletters),
            "total_articles": 0,
            "sources": {},
            "domains": {},
            "date_range": {},
            "articles_with_subtitles": 0,
            "articles_without_subtitles": 0
        }
        
        if collection_result.relevant_newsletters:
            # Calcular estatísticas
            all_articles = []
            dates = []
            
            for newsletter in collection_result.relevant_newsletters:
                # Estatísticas de fontes
                source = newsletter.sender
                summary["sources"][source] = summary["sources"].get(source, 0) + 1
                
                # Coletar artigos
                if newsletter.extracted_articles:
                    all_articles.extend(newsletter.extracted_articles)
                    summary["total_articles"] += len(newsletter.extracted_articles)
                
                # Coletar datas
                if newsletter.date:
                    dates.append(newsletter.date)
            
            # Estatísticas de domínios
            for article in all_articles:
                domain = article.get('domain', 'unknown')
                summary["domains"][domain] = summary["domains"].get(domain, 0) + 1
                
                if article.get('subtitle'):
                    summary["articles_with_subtitles"] += 1
                else:
                    summary["articles_without_subtitles"] += 1
            
            # Range de datas
            if dates:
                summary["date_range"] = {
                    "earliest": min(dates).isoformat(),
                    "latest": max(dates).isoformat()
                }
        
        return summary
    
    def log_summary(self, result: SimpleOrchestrationResult):
        """Loga resumo detalhado."""
        self.logger.info("📊 RESUMO DA ORQUESTRAÇÃO SIMPLIFICADA:")
        self.logger.info(f"  📧 Newsletters coletadas: {result.data_summary.get('total_newsletters', 0)}")
        self.logger.info(f"  📄 Artigos extraídos: {result.data_summary.get('total_articles', 0)}")
        self.logger.info(f"  ⏱️ Tempo total: {result.total_processing_time:.2f}s")
        self.logger.info(f"  ✅ Sucesso: {'Sim' if result.success else 'Não'}")
        
        if result.data_summary.get('sources'):
            self.logger.info("  📈 Fontes principais:")
            sorted_sources = sorted(result.data_summary['sources'].items(), key=lambda x: x[1], reverse=True)
            for source, count in sorted_sources[:5]:  # Top 5
                self.logger.info(f"    - {source}: {count} newsletters")
        
        if result.data_summary.get('domains'):
            self.logger.info("  🌐 Domínios principais:")
            sorted_domains = sorted(result.data_summary['domains'].items(), key=lambda x: x[1], reverse=True)
            for domain, count in sorted_domains[:5]:  # Top 5
                self.logger.info(f"    - {domain}: {count} artigos")
        
        if result.errors:
            self.logger.warning(f"  ⚠️ Erros: {len(result.errors)}")
            for error in result.errors[:3]:  # Mostrar apenas os primeiros 3
                self.logger.warning(f"    - {error}")

def main():
    """Função principal de teste."""
    print("🚀 Orquestrador Simplificado - Boletins_gmail")
    print("=" * 50)
    
    try:
        # Criar orquestrador
        orchestrator = SimpleOrchestrator()
        
        # Executar coleta
        print("📊 Executando coleta de dados...")
        result = orchestrator.run_collection_only()
        
        # Mostrar resumo
        orchestrator.log_summary(result)
        
        # Mostrar resultado final
        if result.success:
            print("\n🎉 Orquestração simplificada executada com sucesso!")
            print(f"📊 Dados coletados:")
            print(f"  - Newsletters: {result.data_summary.get('total_newsletters', 0)}")
            print(f"  - Artigos: {result.data_summary.get('total_articles', 0)}")
            print(f"  - Tempo: {result.total_processing_time:.2f}s")
        else:
            print("\n❌ Orquestração falhou")
            print("Erros encontrados:")
            for error in result.errors:
                print(f"  - {error}")
        
        return result.success
        
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        return False

if __name__ == "__main__":
    main()
