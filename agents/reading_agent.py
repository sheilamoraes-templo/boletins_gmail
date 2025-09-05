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
    
    def read_articles_completely(self, links: List[Dict[str, str]]) -> ReadingResult:
        """Lê artigos de forma completa e inteligente."""
        start_time = datetime.now()
        self.logger.info(f"📖 Iniciando leitura de {len(links)} artigos...")
        
        try:
            # Processar artigos sequencialmente
            articles = []
            errors = []
            successful_reads = 0
            failed_reads = 0
            
            for link in links:
                try:
                    result = self._read_single_article(link)
                    if result:
                        articles.append(result)
                        successful_reads += 1
                        self.logger.info(f"✅ Artigo lido com sucesso: {result.title[:50]}...")
                    else:
                        failed_reads += 1
                except Exception as e:
                    failed_reads += 1
                    errors.append(str(e))
                    self.logger.error(f"Erro ao ler artigo: {e}")
            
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
    
    def _read_single_article(self, link: Dict[str, str]) -> Optional[ArticleContent]:
        """Lê um artigo individual."""
        try:
            url = link['url']
            title = link.get('title', '')
            domain = link.get('domain', '')
            
            self.logger.info(f"📄 Lendo artigo: {title[:50]}...")
            
            # Verificar se deve pular o artigo
            if self._should_skip_article(url, title):
                self.logger.debug(f"⏭️ Pulando artigo {title} por filtro inteligente.")
                return None
            
            # Baixar conteúdo da página
            html_content = self._download_page(url)
            if not html_content:
                return None
            
            # Extrair conteúdo usando diferentes métodos
            content, extraction_method = self._extract_content(html_content, url)
            if not content:
                return None
            
            # Limitar tamanho do conteúdo
            if len(content) > self.max_content_length:
                content = content[:self.max_content_length] + "..."
            
            # Calcular métricas básicas
            word_count = len(content.split())
            reading_time = max(1, word_count // 200)  # ~200 palavras por minuto
            
            # Analisar com IA
            summary, key_points, sentiment, relevance_score = self._analyze_with_ai(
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
    
    def _download_page(self, url: str) -> Optional[str]:
        """Baixa o conteúdo HTML de uma página."""
        try:
            import requests
            
            # Headers simplificados
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }
            
            response = requests.get(url, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200:
                # Verificar Content-Type
                content_type = response.headers.get('content-type', '').lower()
                
                # Pular se não for texto/HTML
                if not any(text_type in content_type for text_type in ['text/html', 'text/plain', 'application/json']):
                    self.logger.debug(f"⏭️ Pulando {url} - Content-Type: {content_type}")
                    return None
                
                # Tentar diferentes codificações
                try:
                    return response.text
                except UnicodeDecodeError:
                    # Tentar com encoding específico
                    try:
                        return response.content.decode('latin-1')
                    except:
                        self.logger.warning(f"❌ Erro de codificação para {url}")
                        return None
            else:
                self.logger.warning(f"HTTP {response.status_code} para {url}")
                return None
                
        except requests.exceptions.Timeout:
            self.logger.warning(f"Timeout ao baixar {url}")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.warning(f"Erro de requisição para {url}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Erro ao baixar {url}: {e}")
            return None
    
    def _extract_content(self, html_content: str, url: str) -> tuple[Optional[str], str]:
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
    
    def _analyze_with_ai(self, title: str, content: str, domain: str) -> tuple[str, List[str], str, float]:
        """Analisa o artigo com IA para gerar insights."""
        try:
            prompt = f"""
            Analyze this article and provide:
            
            TITLE: {title}
            CONTENT: {content[:2000]}...
            DOMAIN: {domain}
            
            Respond in JSON:
            {{
                "summary": "executive summary (200 words)",
                "key_points": ["point1", "point2", "point3"],
                "sentiment": "positive/negative/neutral",
                "relevance_score": 0.0-1.0
            }}
            """
            
            response = self.ai_service.analyze_json(prompt, {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "key_points": {"type": "array", "items": {"type": "string"}},
                    "sentiment": {"type": "string", "enum": ["positive", "negative", "neutral"]},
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

    def _should_skip_article(self, url: str, title: str) -> bool:
        """Verifica se deve pular um artigo baseado em URL e título."""
        
        # Padrões de URLs para pular
        skip_patterns = [
            # Imagens
            r'\.(png|jpg|jpeg|gif|bmp|svg|webp|ico)$',
            r'cdn-cgi/image',
            r'media\.',
            r'images?\.',
            r'img\.',
            
            # Redes sociais
            r'facebook\.com',
            r'twitter\.com',
            r'x\.com',
            r'instagram\.com',
            r'linkedin\.com',
            r'youtube\.com',
            r'spotify\.com',
            r'tiktok\.com',
            
            # Email marketing
            r'elink\d+\.',
            r'email\.mg-',
            r'substack\.com/c/',
            r'mailchimp\.com',
            r'beehiiv\.com/c/',
            
            # Links de ação (não artigos)
            r'unsubscribe',
            r'preferences',
            r'settings',
            r'profile',
            r'account',
            r'login',
            r'signup',
            r'register',
            
            # Links de download
            r'\.(pdf|doc|docx|xls|xlsx|ppt|pptx|zip|rar|exe|dmg)$',
            
            # Links de vídeo
            r'\.(mp4|avi|mov|wmv|flv|webm)$',
            r'youtube\.com/watch',
            r'vimeo\.com',
            
            # Links de áudio
            r'\.(mp3|wav|flac|aac|ogg)$',
            r'spotify\.com/track',
            r'soundcloud\.com',
        ]
        
        url_lower = url.lower()
        title_lower = title.lower()
        
        # Verificar padrões de exclusão
        for pattern in skip_patterns:
            if re.search(pattern, url_lower, re.IGNORECASE):
                self.logger.debug(f"⏭️ Pulando {url} - padrão: {pattern}")
                return True
        
        # Verificar títulos que indicam não-artigos
        skip_titles = [
            'view image',
            'spotify',
            'refer a friend',
            'unsubscribe',
            'preferences',
            'settings',
            'login',
            'signup',
            'download',
            'play',
            'watch',
            'listen'
        ]
        
        for skip_title in skip_titles:
            if skip_title.lower() in title_lower:
                self.logger.debug(f"⏭️ Pulando {title} - título: {skip_title}")
                return True
        
        return False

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
