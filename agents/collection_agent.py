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
    
    def collect_all_newsletters(self) -> CollectionResult:
        """Coleta TODAS as newsletters dos últimos 5 dias sem filtragem inicial."""
        start_time = datetime.now()
        self.logger.info("🔄 Iniciando coleta de TODAS as newsletters dos últimos 5 dias...")
        
        try:
            # Buscar TODOS os emails dos últimos 5 dias
            query = "newer_than:5d"
            self.logger.info(f"📧 Buscando emails com query: {query}")
            
            emails = self._search_emails(query)
            self.logger.info(f"📧 Encontrados {len(emails)} emails para processar")
            
            # Processar cada email
            all_newsletters = []
            errors = []
            
            for i, email in enumerate(emails, 1):
                try:
                    self.logger.info(f"📧 Processando email {i}/{len(emails)}")
                    newsletter = self._process_email_complete(email)
                    if newsletter:
                        all_newsletters.append(newsletter)
                        self.logger.info(f"✅ Newsletter processada: {newsletter.subject[:50]}... ({len(newsletter.extracted_articles)} artigos)")
                except Exception as e:
                    error_msg = f"Erro ao processar email {i}: {e}"
                    self.logger.error(error_msg)
                    errors.append(error_msg)
            
            # Calcular métricas
            processing_time = (datetime.now() - start_time).total_seconds()
            success_rate = len(all_newsletters) / max(len(emails), 1)
            
            # Gerar estatísticas
            statistics = self._generate_statistics(all_newsletters)
            
            result = CollectionResult(
                total_emails_processed=len(emails),
                relevant_newsletters=all_newsletters,  # Mantendo compatibilidade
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
    
    def _search_emails(self, query: str) -> List[Dict]:
        """Busca emails usando a query fornecida."""
        try:
            # Usar o serviço Gmail para buscar emails
            message_ids = self.gmail_service.search_messages(query, max_results=100)  # Aumentado para 100
            
            # Obter conteúdo completo de cada email
            full_messages = []
            for msg_id in message_ids:
                try:
                    full_message = self.gmail_service.get_message(msg_id['id'])
                    full_messages.append(full_message)
                except Exception as e:
                    self.logger.warning(f"Erro ao obter email {msg_id['id']}: {e}")
                    continue
            
            return full_messages
        except Exception as e:
            self.logger.error(f"Erro ao buscar emails com query '{query}': {e}")
            return []
    
    def _process_email_complete(self, email_data: Dict) -> Optional[NewsletterItem]:
        """Processa um email individual e extrai TODAS as informações."""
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
            
            # Extrair TODOS os artigos (não apenas links)
            extracted_articles = self._extract_all_articles(html_content, content)
            
            # Criar objeto NewsletterItem
            newsletter = NewsletterItem(
                id=email_id,
                subject=subject,
                sender=sender,
                date=date,
                content=content,
                html_content=html_content,
                links=[],  # Mantendo compatibilidade
                source="gmail_inbox",
                extracted_articles=extracted_articles
            )
            
            return newsletter
            
        except Exception as e:
            self.logger.error(f"Erro ao processar email: {e}")
            return None
    
    def _extract_all_articles(self, html_content: str, text_content: str) -> List[Dict[str, str]]:
        """Extrai TODOS os artigos do email, incluindo títulos, subtítulos e links."""
        articles = []
        
        if not html_content and not text_content:
            return articles
        
        try:
            # Extrair artigos do HTML
            if html_content:
                articles.extend(self._extract_articles_from_html(html_content))
            
            # Extrair artigos do texto (fallback)
            if text_content and not articles:
                articles.extend(self._extract_articles_from_text(text_content))
            
            # Limitar número de artigos por newsletter
            articles = articles[:self.max_links_per_newsletter]
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair artigos: {e}")
        
        return articles
    
    def _extract_articles_from_html(self, html_content: str) -> List[Dict[str, str]]:
        """Extrai artigos do conteúdo HTML."""
        articles = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Buscar por diferentes padrões de artigos
            article_selectors = [
                'a[href*="/article/"]',
                'a[href*="/news/"]',
                'a[href*="/post/"]',
                'a[href*="/blog/"]',
                'a[href*="/story/"]',
                'a[href*="/report/"]',
                'a[href*="/analysis/"]',
                'a[href*="/insight/"]',
                'a[href*="http"]'  # Qualquer link externo
            ]
            
            for selector in article_selectors:
                links = soup.select(selector)
                for link in links:
                    url = link.get('href', '')
                    title = link.get_text(strip=True)
                    
                    # Filtrar links válidos
                    if self._is_valid_article_link(url, title):
                        # Tentar extrair subtítulo/descrição
                        subtitle = self._extract_subtitle(link, soup)
                        
                        article = {
                            'url': url,
                            'title': title,
                            'subtitle': subtitle,
                            'domain': self._extract_domain(url),
                            'source': 'html_extraction'
                        }
                        
                        # Evitar duplicatas
                        if not any(a['url'] == url for a in articles):
                            articles.append(article)
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair artigos do HTML: {e}")
        
        return articles
    
    def _extract_articles_from_text(self, text_content: str) -> List[Dict[str, str]]:
        """Extrai artigos do conteúdo textual (fallback)."""
        articles = []
        
        try:
            # Buscar URLs no texto
            url_pattern = r'https?://[^\s]+'
            urls = re.findall(url_pattern, text_content)
            
            for url in urls:
                # Tentar extrair título próximo à URL
                title = self._extract_title_near_url(text_content, url)
                
                if self._is_valid_article_link(url, title):
                    article = {
                        'url': url,
                        'title': title,
                        'subtitle': '',
                        'domain': self._extract_domain(url),
                        'source': 'text_extraction'
                    }
                    articles.append(article)
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair artigos do texto: {e}")
        
        return articles
    
    def _extract_subtitle(self, link_element, soup) -> str:
        """Extrai subtítulo/descrição de um link."""
        try:
            # Buscar por elementos próximos que podem ser subtítulos
            parent = link_element.parent
            if parent:
                # Buscar por parágrafos próximos
                next_sibling = parent.find_next_sibling()
                if next_sibling and next_sibling.name == 'p':
                    return next_sibling.get_text(strip=True)
                
                # Buscar dentro do mesmo container
                p_elements = parent.find_all('p')
                if p_elements:
                    for p in p_elements:
                        text = p.get_text(strip=True)
                        if text and text != link_element.get_text(strip=True):
                            return text
        except:
            pass
        return ""
    
    def _extract_title_near_url(self, text: str, url: str) -> str:
        """Extrai título próximo a uma URL no texto."""
        try:
            # Buscar por linhas próximas à URL
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if url in line:
                    # Tentar linha anterior
                    if i > 0 and lines[i-1].strip():
                        return lines[i-1].strip()
                    # Tentar linha atual (sem a URL)
                    current_line = line.replace(url, '').strip()
                    if current_line:
                        return current_line
        except:
            pass
        return "Artigo sem título"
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
            relevance_score = self._calculate_relevance_score(subject, content, segment_name)
            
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
    
    def _is_valid_article_link(self, url: str, title: str) -> bool:
        """Verifica se um link é válido para artigo."""
        # Filtrar links de unsubscribe, configurações, etc.
        exclude_patterns = [
            'unsubscribe', 'unsub', 'opt-out', 'preferences',
            'settings', 'config', 'profile', 'account',
            'privacy', 'terms', 'contact', 'about',
            'mailto:', 'tel:', 'javascript:',
            
            # Imagens
            '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.webp', '.ico',
            'cdn-cgi/image', 'media.', 'images?', 'img.',
            
            # Redes sociais
            'facebook.com', 'twitter.com', 'x.com', 'instagram.com',
            'linkedin.com', 'youtube.com', 'spotify.com', 'tiktok.com',
            
            # Email marketing
            'elink', 'email.mg-', 'substack.com/c/', 'mailchimp.com',
            'beehiiv.com/c/',
            
            # Downloads
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
            '.zip', '.rar', '.exe', '.dmg',
            
            # Vídeos
            '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm',
            'youtube.com/watch', 'vimeo.com',
            
            # Áudio
            '.mp3', '.wav', '.flac', '.aac', '.ogg',
            'spotify.com/track', 'soundcloud.com'
        ]
        
        url_lower = url.lower()
        title_lower = title.lower()
        
        # Verificar padrões de exclusão
        for pattern in exclude_patterns:
            if pattern in url_lower or pattern in title_lower:
                return False
        
        # Verificar se é uma URL válida
        return url.startswith('http') and len(title) > 5
    
    def _generate_statistics(self, newsletters: List[NewsletterItem]) -> Dict[str, any]:
        """Gera estatísticas detalhadas da coleta."""
        stats = {
            'total_newsletters': len(newsletters),
            'total_articles': sum(len(n.extracted_articles or []) for n in newsletters),
            'sources': {},
            'domains': {},
            'date_range': {},
            'articles_with_subtitles': 0,
            'articles_without_subtitles': 0
        }
        
        if newsletters:
            # Estatísticas de fontes
            for newsletter in newsletters:
                source = newsletter.sender
                stats['sources'][source] = stats['sources'].get(source, 0) + 1
            
            # Estatísticas de domínios
            for newsletter in newsletters:
                for article in newsletter.extracted_articles or []:
                    domain = article.get('domain', 'unknown')
                    stats['domains'][domain] = stats['domains'].get(domain, 0) + 1
                    
                    if article.get('subtitle'):
                        stats['articles_with_subtitles'] += 1
                    else:
                        stats['articles_without_subtitles'] += 1
            
            # Range de datas
            dates = [n.date for n in newsletters]
            stats['date_range'] = {
                'earliest': min(dates).isoformat(),
                'latest': max(dates).isoformat()
            }
        
        return stats
    
    def _extract_domain(self, url: str) -> str:
        """Extrai o domínio de uma URL."""
        try:
            import urllib.parse
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc
        except:
            return ""
    
    def _calculate_relevance_score(self, subject: str, content: str, segment_name: str) -> float:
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
            
            response = self.ai_service.analyze_json(prompt, {"type": "object", "properties": {"score": {"type": "number"}}, "required": ["score"]})
            
            # Tentar extrair número da resposta
            try:
                score = response.get("score", 0.5)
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
