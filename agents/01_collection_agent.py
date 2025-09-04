#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Agent 01: Collection Agent
==========================================

Responsável pela coleta inteligente de newsletters do Gmail usando IA para filtragem.
Funcionalidades:
- Conexão com Gmail API
- Filtragem inteligente de conteúdo relevante
- Extração de links de artigos
- Cálculo de scores de relevância
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
import base64
from bs4 import BeautifulSoup
import re

from config.settings import GMAIL_QUERIES, TIMEOUTS, PROCESSING_CONFIG
from services.gmail_service import GmailService
from services.ai_service import AIService

# ============================================================================
# ESTRUTURAS DE DADOS
# ============================================================================

@dataclass
class NewsletterItem:
    """Representa uma newsletter coletada."""
    id: str
    subject: str
    sender: str
    date: datetime
    content: str
    html_content: str
    links: List[Dict[str, str]]
    source: str
    relevance_score: float = 0.0
    category: str = ""
    extracted_articles: List[Dict] = None

@dataclass
class CollectionResult:
    """Resultado da coleta de newsletters."""
    total_emails_processed: int
    relevant_newsletters: List[NewsletterItem]
    processing_time: float
    success_rate: float
    errors: List[str]

# ============================================================================
# AGENT DE COLETA
# ============================================================================

class CollectionAgent:
    """Agent responsável pela coleta inteligente de newsletters."""
    
    def __init__(self, gmail_service: GmailService, ai_service: AIService, logger: logging.Logger):
        self.gmail_service = gmail_service
        self.ai_service = ai_service
        self.logger = logger
        self.max_articles_per_segment = PROCESSING_CONFIG['max_articles_per_segment']
        self.max_links_per_newsletter = PROCESSING_CONFIG['max_links_per_newsletter']
    
    async def collect_intelligent_newsletters(self) -> CollectionResult:
        """Coleta newsletters de forma inteligente usando IA para filtragem."""
        start_time = datetime.now()
        self.logger.info("🔄 Iniciando coleta inteligente de newsletters...")
        
        try:
            # Buscar emails de todos os segmentos
            all_newsletters = []
            total_processed = 0
            
            for segment_name, query in GMAIL_QUERIES.items():
                self.logger.info(f"📧 Buscando newsletters do segmento: {segment_name}")
                
                # Buscar emails do segmento
                emails = await self._search_emails(query)
                total_processed += len(emails)
                
                # Processar cada email
                for email in emails:
                    newsletter = await self._process_email(email, segment_name)
                    if newsletter and newsletter.relevance_score > 0.6:
                        all_newsletters.append(newsletter)
                        self.logger.info(f"✅ Newsletter relevante encontrada: {newsletter.subject[:50]}...")
            
            # Calcular métricas
            processing_time = (datetime.now() - start_time).total_seconds()
            success_rate = len(all_newsletters) / max(total_processed, 1)
            
            result = CollectionResult(
                total_emails_processed=total_processed,
                relevant_newsletters=all_newsletters,
                processing_time=processing_time,
                success_rate=success_rate,
                errors=[]
            )
            
            self.logger.info(f"✅ Coleta concluída: {len(all_newsletters)} newsletters relevantes encontradas")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erro durante coleta: {e}")
            return CollectionResult(
                total_emails_processed=0,
                relevant_newsletters=[],
                processing_time=0.0,
                success_rate=0.0,
                errors=[str(e)]
            )
    
    async def _search_emails(self, query: str) -> List[Dict]:
        """Busca emails usando a query fornecida."""
        try:
            # Usar o serviço Gmail para buscar emails
            messages = await self.gmail_service.search_messages(query, max_results=50)
            return messages
        except Exception as e:
            self.logger.error(f"Erro ao buscar emails com query '{query}': {e}")
            return []
    
    async def _process_email(self, email_data: Dict, segment_name: str) -> Optional[NewsletterItem]:
        """Processa um email individual e extrai informações relevantes."""
        try:
            # Extrair dados básicos do email
            email_id = email_data.get('id')
            headers = email_data.get('payload', {}).get('headers', [])
            
            subject = self._extract_header(headers, 'Subject', 'Sem assunto')
            sender = self._extract_header(headers, 'From', 'Remetente desconhecido')
            date_str = self._extract_header(headers, 'Date', '')
            
            # Converter data
            try:
                date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            except:
                date = datetime.now()
            
            # Extrair conteúdo
            content, html_content = self._extract_email_content(email_data)
            
            # Extrair links
            links = self._extract_article_links(html_content)
            
            # Calcular relevância com IA
            relevance_score = await self._calculate_relevance_score(subject, content, segment_name)
            
            # Criar objeto NewsletterItem
            newsletter = NewsletterItem(
                id=email_id,
                subject=subject,
                sender=sender,
                date=date,
                content=content,
                html_content=html_content,
                links=links,
                source=segment_name,
                relevance_score=relevance_score
            )
            
            return newsletter
            
        except Exception as e:
            self.logger.error(f"Erro ao processar email: {e}")
            return None
    
    def _extract_header(self, headers: List[Dict], name: str, default: str) -> str:
        """Extrai um cabeçalho específico do email."""
        for header in headers:
            if header.get('name') == name:
                return header.get('value', default)
        return default
    
    def _extract_email_content(self, email_data: Dict) -> tuple[str, str]:
        """Extrai o conteúdo textual e HTML do email."""
        try:
            payload = email_data.get('payload', {})
            
            # Verificar se há partes
            parts = payload.get('parts', [])
            if parts:
                for part in parts:
                    mime_type = part.get('mimeType', '')
                    body = part.get('body', {})
                    
                    if mime_type == 'text/plain' and body.get('data'):
                        text_content = base64.urlsafe_b64decode(body['data']).decode('utf-8', errors='ignore')
                        return text_content, ""
                    
                    elif mime_type == 'text/html' and body.get('data'):
                        html_content = base64.urlsafe_b64decode(body['data']).decode('utf-8', errors='ignore')
                        # Extrair texto do HTML
                        soup = BeautifulSoup(html_content, 'html.parser')
                        text_content = soup.get_text(separator=' ', strip=True)
                        return text_content, html_content
            
            # Se não há partes, verificar o corpo principal
            body = payload.get('body', {})
            if body.get('data'):
                content = base64.urlsafe_b64decode(body['data']).decode('utf-8', errors='ignore')
                if payload.get('mimeType') == 'text/html':
                    soup = BeautifulSoup(content, 'html.parser')
                    return soup.get_text(separator=' ', strip=True), content
                else:
                    return content, ""
            
            return "", ""
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair conteúdo do email: {e}")
            return "", ""
    
    def _extract_article_links(self, html_content: str) -> List[Dict[str, str]]:
        """Extrai links de artigos do conteúdo HTML."""
        links = []
        
        if not html_content:
            return links
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                url = link['href']
                title = link.get_text(strip=True)
                
                # Filtrar links que parecem ser de artigos
                if self._is_article_link(url, title):
                    links.append({
                        'url': url,
                        'title': title,
                        'domain': self._extract_domain(url)
                    })
                
                # Limitar número de links
                if len(links) >= self.max_links_per_newsletter:
                    break
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair links: {e}")
        
        return links
    
    def _is_article_link(self, url: str, title: str) -> bool:
        """Verifica se um link parece ser de um artigo."""
        # Filtrar links de unsubscribe, configurações, etc.
        exclude_patterns = [
            'unsubscribe', 'unsub', 'opt-out', 'preferences',
            'settings', 'config', 'profile', 'account',
            'privacy', 'terms', 'contact', 'about'
        ]
        
        url_lower = url.lower()
        title_lower = title.lower()
        
        # Verificar padrões de exclusão
        for pattern in exclude_patterns:
            if pattern in url_lower or pattern in title_lower:
                return False
        
        # Verificar se parece ser um link de artigo
        article_patterns = [
            '/article/', '/news/', '/post/', '/blog/',
            '/story/', '/report/', '/analysis/', '/insight/'
        ]
        
        for pattern in article_patterns:
            if pattern in url_lower:
                return True
        
        # Se o título tem mais de 10 caracteres e a URL é válida
        return len(title) > 10 and url.startswith('http')
    
    def _extract_domain(self, url: str) -> str:
        """Extrai o domínio de uma URL."""
        try:
            import urllib.parse
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc
        except:
            return ""
    
    async def _calculate_relevance_score(self, subject: str, content: str, segment_name: str) -> float:
        """Calcula score de relevância usando IA."""
        try:
            prompt = f"""
            Analise esta newsletter e calcule relevância (0-1):
            
            Assunto: {subject}
            Segmento: {segment_name}
            Conteúdo: {content[:500]}...
            
            Considere:
            - Relevância para negócios
            - Qualidade da informação
            - Atualidade do conteúdo
            - Credibilidade da fonte
            
            Responda apenas com número entre 0 e 1.
            """
            
            response = await self.ai_service.analyze(prompt)
            
            # Tentar extrair número da resposta
            try:
                score = float(response.strip())
                return max(0.0, min(1.0, score))  # Garantir entre 0 e 1
            except:
                return 0.5  # Score padrão se não conseguir extrair
            
        except Exception as e:
            self.logger.error(f"Erro ao calcular relevância: {e}")
            return 0.5

# ============================================================================
# TESTE DO AGENT
# ============================================================================

async def test_collection_agent():
    """Função de teste para o Collection Agent."""
    import logging
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Criar serviços (mock para teste)
    gmail_service = None  # Será implementado
    ai_service = None    # Será implementado
    
    # Criar agent
    agent = CollectionAgent(gmail_service, ai_service, logger)
    
    # Testar coleta
    result = await agent.collect_intelligent_newsletters()
    
    print(f"Resultado: {result}")

if __name__ == "__main__":
    asyncio.run(test_collection_agent())
