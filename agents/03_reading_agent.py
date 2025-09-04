#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 03: Reading Agent
=======================================

Responsável pela leitura completa de artigos extraídos das newsletters.
Funcionalidades:
- Extração de conteúdo de páginas web
- Análise completa com IA
- Geração de resumos executivos
- Identificação de pontos-chave
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass
import aiohttp
import trafilatura
from readability import Document
from bs4 import BeautifulSoup
import re

from config.settings import TIMEOUTS, PROCESSING_CONFIG, SCRAPING_CONFIG
from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

@dataclass
class ArticleContent:
    """Representa o conteúdo de um artigo lido."""
    id: str
    url: str
    title: str
    full_content: str
    summary: str
    key_points: List[str]
    reading_time: int
    word_count: int
    sentiment: str
    relevance_score: float
    extracted_date: datetime
    source_domain: str
    extraction_method: str
    error_message: str = ""

@dataclass
class ReadingResult:
    """Resultado da leitura de artigos."""
    total_articles_processed: int
    successful_reads: int
    failed_reads: int
    articles: List[ArticleContent]
    processing_time: float
    avg_reading_time: float
    errors: List[str]

# ============================================================================
# AGENT DE LEITURA
# ============================================================================

class ReadingAgent:
    """Agent responsável pela leitura completa de artigos."""
    
    def __init__(self, ai_service: AIService, logger: logging.Logger):
        self.ai_service = ai_service
        self.logger = logger
        self.max_content_length = PROCESSING_CONFIG['max_content_length']
        self.timeout = TIMEOUTS['scraping']
        self.max_concurrent = 5
        self.semaphore = asyncio.Semaphore(self.max_concurrent)
    
    async def read_articles_completely(self, links: List[Dict[str, str]]) -> ReadingResult:
        """Lê artigos de forma completa e inteligente."""
        start_time = datetime.now()
        self.logger.info(f"📖 Iniciando leitura de {len(links)} artigos...")
        
        try:
            # Processar artigos com concorrência limitada
            tasks = []
            for link in links:
                task = self._read_single_article(link)
                tasks.append(task)
            
            # Executar todas as tarefas
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Processar resultados
            articles = []
            errors = []
            successful_reads = 0
            failed_reads = 0
            
            for result in results:
                if isinstance(result, Exception):
                    failed_reads += 1
                    errors.append(str(result))
                    self.logger.error(f"Erro ao ler artigo: {result}")
                elif result:
                    articles.append(result)
                    successful_reads += 1
                    self.logger.info(f"✅ Artigo lido com sucesso: {result.title[:50]}...")
                else:
                    failed_reads += 1
            
            # Calcular métricas
            processing_time = (datetime.now() - start_time).total_seconds()
            avg_reading_time = sum(art.reading_time for art in articles) / max(len(articles), 1)
            
            result = ReadingResult(
                total_articles_processed=len(links),
                successful_reads=successful_reads,
                failed_reads=failed_reads,
                articles=articles,
                processing_time=processing_time,
                avg_reading_time=avg_reading_time,
                errors=errors
            )
            
            self.logger.info(f"✅ Leitura concluída: {successful_reads}/{len(links)} artigos lidos com sucesso")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erro durante leitura: {e}")
            return ReadingResult(
                total_articles_processed=len(links),
                successful_reads=0,
                failed_reads=len(links),
                articles=[],
                processing_time=0.0,
                avg_reading_time=0.0,
                errors=[str(e)]
            )
    
    async def _read_single_article(self, link: Dict[str, str]) -> Optional[ArticleContent]:
        """Lê um artigo individual."""
        async with self.semaphore:
            try:
                url = link['url']
                title = link.get('title', '')
                domain = link.get('domain', '')
                
                self.logger.info(f"📄 Lendo artigo: {title[:50]}...")
                
                # Baixar conteúdo da página
                html_content = await self._download_page(url)
                if not html_content:
                    return None
                
                # Extrair conteúdo usando diferentes métodos
                content, extraction_method = await self._extract_content(html_content, url)
                if not content:
                    return None
                
                # Limitar tamanho do conteúdo
                if len(content) > self.max_content_length:
                    content = content[:self.max_content_length] + "..."
                
                # Calcular métricas básicas
                word_count = len(content.split())
                reading_time = max(1, word_count // 200)  # ~200 palavras por minuto
                
                # Analisar com IA
                summary, key_points, sentiment, relevance_score = await self._analyze_with_ai(
                    title, content, domain
                )
                
                # Criar objeto ArticleContent
                article = ArticleContent(
                    id=f"article_{hash(url)}",
                    url=url,
                    title=title,
                    full_content=content,
                    summary=summary,
                    key_points=key_points,
                    reading_time=reading_time,
                    word_count=word_count,
                    sentiment=sentiment,
                    relevance_score=relevance_score,
                    extracted_date=datetime.now(),
                    source_domain=domain,
                    extraction_method=extraction_method
                )
                
                return article
                
            except Exception as e:
                self.logger.error(f"Erro ao ler artigo {link.get('url', '')}: {e}")
                return None
    
    async def _download_page(self, url: str) -> Optional[str]:
        """Baixa o conteúdo HTML de uma página."""
        try:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                headers = SCRAPING_CONFIG['headers']
                headers['User-Agent'] = SCRAPING_CONFIG['user_agent']
                
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        self.logger.warning(f"HTTP {response.status} para {url}")
                        return None
                        
        except asyncio.TimeoutError:
            self.logger.warning(f"Timeout ao baixar {url}")
            return None
        except Exception as e:
            self.logger.error(f"Erro ao baixar {url}: {e}")
            return None
    
    async def _extract_content(self, html_content: str, url: str) -> tuple[Optional[str], str]:
        """Extrai conteúdo usando diferentes métodos."""
        methods = SCRAPING_CONFIG['extractors']
        
        for method in methods:
            try:
                if method == 'trafilatura':
                    content = self._extract_with_trafilatura(html_content)
                    if content:
                        return content, 'trafilatura'
                
                elif method == 'readability':
                    content = self._extract_with_readability(html_content)
                    if content:
                        return content, 'readability'
                
                elif method == 'fallback':
                    content = self._extract_with_fallback(html_content)
                    if content:
                        return content, 'fallback'
                        
            except Exception as e:
                self.logger.warning(f"Erro no método {method}: {e}")
                continue
        
        return None, 'failed'
    
    def _extract_with_trafilatura(self, html_content: str) -> Optional[str]:
        """Extrai conteúdo usando Trafilatura."""
        try:
            extracted = trafilatura.extract(html_content, include_formatting=True)
            if extracted:
                return extracted.strip()
        except Exception as e:
            self.logger.warning(f"Erro no Trafilatura: {e}")
        return None
    
    def _extract_with_readability(self, html_content: str) -> Optional[str]:
        """Extrai conteúdo usando Readability."""
        try:
            doc = Document(html_content)
            content = doc.summary()
            if content:
                # Limpar HTML
                soup = BeautifulSoup(content, 'html.parser')
                return soup.get_text(separator=' ', strip=True)
        except Exception as e:
            self.logger.warning(f"Erro no Readability: {e}")
        return None
    
    def _extract_with_fallback(self, html_content: str) -> Optional[str]:
        """Extrai conteúdo usando método fallback (BeautifulSoup)."""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remover elementos desnecessários
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                element.decompose()
            
            # Tentar encontrar conteúdo principal
            main_content = soup.find('main') or soup.find('article') or soup.find('body')
            
            if main_content:
                # Remover publicidade e navegação
                for element in main_content.find_all(['nav', 'aside', 'div'], 
                                                   class_=lambda x: x and any(word in x.lower() 
                                                   for word in ['nav', 'menu', 'sidebar', 'ad'])):
                    element.decompose()
                
                return main_content.get_text(separator=' ', strip=True)
            
        except Exception as e:
            self.logger.warning(f"Erro no fallback: {e}")
        return None
    
    async def _analyze_with_ai(self, title: str, content: str, domain: str) -> tuple[str, List[str], str, float]:
        """Analisa o artigo com IA para gerar insights."""
        try:
            prompt = f"""
            Analise este artigo e forneça:
            
            TÍTULO: {title}
            CONTEÚDO: {content[:2000]}...
            DOMÍNIO: {domain}
            
            Responda em JSON:
            {{
                "summary": "resumo executivo (200 palavras)",
                "key_points": ["ponto1", "ponto2", "ponto3"],
                "sentiment": "positivo/negativo/neutral",
                "relevance_score": 0.0-1.0
            }}
            """
            
            response = await self.ai_service.analyze_json(prompt, {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "key_points": {"type": "array", "items": {"type": "string"}},
                    "sentiment": {"type": "string", "enum": ["positivo", "negativo", "neutral"]},
                    "relevance_score": {"type": "number", "minimum": 0, "maximum": 1}
                }
            })
            
            return (
                response.get('summary', ''),
                response.get('key_points', []),
                response.get('sentiment', 'neutral'),
                response.get('relevance_score', 0.5)
            )
            
        except Exception as e:
            self.logger.error(f"Erro na análise com IA: {e}")
            return (
                "Análise não disponível",
                [],
                "neutral",
                0.5
            )

# ============================================================================
# TESTE DO AGENT
# ============================================================================

async def test_reading_agent():
    """Função de teste para o Reading Agent."""
    import logging
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Criar serviço AI (mock para teste)
    ai_service = None  # Será implementado
    
    # Criar agent
    agent = ReadingAgent(ai_service, logger)
    
    # Links de teste
    test_links = [
        {
            'url': 'https://example.com/article1',
            'title': 'Artigo de Teste 1',
            'domain': 'example.com'
        }
    ]
    
    # Testar leitura
    result = await agent.read_articles_completely(test_links)
    
    print(f"Resultado: {result}")

if __name__ == "__main__":
    asyncio.run(test_reading_agent())
