#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Filtro Inteligente de Links - Boletins_gmail
============================================

Filtro avançado para remover links não legíveis antes da segmentação:
- Imagens, vídeos, áudios
- Redes sociais
- Downloads (PDF, DOC, etc.)
- Links de marketing/email
- Links de configuração
- Links malformados
"""

import re
from typing import List, Dict, Any
from urllib.parse import urlparse

class LinkFilter:
    """Filtro inteligente para links de artigos"""
    
    def __init__(self):
        """Inicializa o filtro com padrões de exclusão"""
        
        # Padrões de exclusão por categoria
        self.exclude_patterns = {
            # Configurações e utilitários
            'config': [
                'unsubscribe', 'unsub', 'opt-out', 'preferences',
                'settings', 'config', 'profile', 'account',
                'privacy', 'terms', 'contact', 'about',
                'mailto:', 'tel:', 'javascript:', 'data:',
                'view-in-browser', 'view-online', 'web-version'
            ],
            
            # Imagens e mídia visual
            'images': [
                '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.webp', '.ico',
                'cdn-cgi/image', 'media.', 'images?', 'img.', 'static.',
                'assets/', 'uploads/', 'photos/', 'pictures/',
                'image-', 'photo-', 'picture-', 'gallery'
            ],
            
            # Redes sociais
            'social': [
                'facebook.com', 'twitter.com', 'x.com', 'instagram.com',
                'linkedin.com', 'youtube.com', 'spotify.com', 'tiktok.com',
                'pinterest.com', 'reddit.com', 'discord.com', 'telegram.me',
                'whatsapp.com', 'snapchat.com', 'twitch.tv'
            ],
            
            # Email marketing e newsletters
            'email_marketing': [
                'elink', 'email.mg-', 'substack.com/c/', 'mailchimp.com',
                'beehiiv.com/c/', 'convertkit.com', 'mailerlite.com',
                'constantcontact.com', 'aweber.com', 'getresponse.com',
                'campaign-', 'newsletter-', 'email-', 'mail-'
            ],
            
            # Downloads e documentos
            'downloads': [
                '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
                '.zip', '.rar', '.exe', '.dmg', '.iso', '.tar', '.gz',
                'download', 'file-', 'attachment', 'document'
            ],
            
            # Vídeos
            'videos': [
                '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv',
                'youtube.com/watch', 'vimeo.com', 'dailymotion.com',
                'twitch.tv', 'video-', 'stream-', 'play-'
            ],
            
            # Áudio
            'audio': [
                '.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma',
                'spotify.com', 'soundcloud.com', 'podcast', 'audio-'
            ],
            
            # E-commerce e vendas
            'commerce': [
                'shop.', 'store.', 'buy-', 'purchase', 'cart', 'checkout',
                'amazon.com', 'ebay.com', 'etsy.com', 'product-',
                'price-', 'sale-', 'deal-', 'offer-'
            ],
            
            # Tracking e analytics
            'tracking': [
                'utm_', 'tracking', 'analytics', 'pixel', 'beacon',
                'click.', 'redirect.', 'go.', 'link.', 'ref=',
                'affiliate', 'partner', 'referral'
            ],
            
            # Links malformados ou suspeitos
            'malformed': [
                'javascript:', 'data:', 'file:', 'ftp:', 'chrome:',
                'about:', 'chrome-extension:', 'moz-extension:',
                'localhost', '127.0.0.1', '0.0.0.0'
            ]
        }
        
        # Padrões de inclusão (links que DEVEM ser mantidos)
        self.include_patterns = [
            # Sites de notícias conhecidos
            'bbc.com', 'cnn.com', 'reuters.com', 'ap.org', 'bloomberg.com',
            'wsj.com', 'nytimes.com', 'washingtonpost.com', 'guardian.com',
            'techcrunch.com', 'arstechnica.com', 'wired.com', 'theverge.com',
            'engadget.com', 'mashable.com', 'venturebeat.com', 'zdnet.com',
            
            # Blogs e plataformas de conteúdo
            'medium.com', 'substack.com', 'blog.', 'news.', 'article',
            'post/', 'story/', 'content/', 'read/', 'view/'
        ]
    
    def filter_links(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filtra artigos removendo links não legíveis
        
        Args:
            articles: Lista de artigos com URLs
            
        Returns:
            Lista filtrada de artigos
        """
        filtered_articles = []
        
        for article in articles:
            url = article.get('url', '')
            title = article.get('title', '')
            
            if self._is_readable_article(url, title):
                filtered_articles.append(article)
        
        return filtered_articles
    
    def _is_readable_article(self, url: str, title: str) -> bool:
        """
        Verifica se um link é um artigo legível
        
        Args:
            url: URL do artigo
            title: Título do artigo
            
        Returns:
            True se é um artigo legível
        """
        if not url or not url.strip():
            return False
        
        url = url.lower().strip()
        title = title.lower().strip()
        
        # Verificar se é um link válido
        if not self._is_valid_url(url):
            return False
        
        # Verificar padrões de exclusão
        if self._matches_exclude_patterns(url, title):
            return False
        
        # Verificar padrões de inclusão (prioridade alta)
        if self._matches_include_patterns(url):
            return True
        
        # Verificar se parece com um artigo (heurística)
        return self._looks_like_article(url, title)
    
    def _is_valid_url(self, url: str) -> bool:
        """Verifica se a URL é válida"""
        try:
            parsed = urlparse(url)
            return bool(parsed.netloc) and parsed.scheme in ['http', 'https']
        except:
            return False
    
    def _matches_exclude_patterns(self, url: str, title: str) -> bool:
        """Verifica se a URL/título corresponde a padrões de exclusão"""
        text_to_check = f"{url} {title}"
        
        for category, patterns in self.exclude_patterns.items():
            for pattern in patterns:
                if pattern in text_to_check:
                    return True
        
        return False
    
    def _matches_include_patterns(self, url: str) -> bool:
        """Verifica se a URL corresponde a padrões de inclusão"""
        for pattern in self.include_patterns:
            if pattern in url:
                return True
        return False
    
    def _looks_like_article(self, url: str, title: str) -> bool:
        """
        Heurística para determinar se parece com um artigo
        
        Args:
            url: URL do artigo
            title: Título do artigo
            
        Returns:
            True se parece com artigo
        """
        # Critérios positivos
        positive_indicators = [
            # Estrutura de URL que sugere artigo
            '/article/' in url, '/post/' in url, '/story/' in url, '/news/' in url, '/blog/' in url,
            '/2024/' in url, '/2025/' in url, '/jan/' in url, '/feb/' in url, '/mar/' in url, '/apr/' in url,
            '/may/' in url, '/jun/' in url, '/jul/' in url, '/aug/' in url, '/sep/' in url, '/oct/' in url,
            '/nov/' in url, '/dec/' in url,
            
            # Título que sugere artigo
            len(title) > 15,  # Reduzido de 20 para 15
            any(word in title for word in ['how', 'what', 'why', 'when', 'where']),
            any(word in title for word in ['news', 'update', 'report', 'analysis']),
            any(word in title for word in ['ai', 'tech', 'technology', 'business']),
            any(word in title for word in ['startup', 'company', 'industry', 'market']),
            any(word in title for word in ['announces', 'launches', 'releases', 'introduces']),
            any(word in title for word in ['funding', 'investment', 'acquisition', 'merger'])
        ]
        
        # Critérios negativos
        negative_indicators = [
            # URLs muito curtas
            len(url) < 15,  # Reduzido de 20 para 15
            
            # Títulos muito curtos
            len(title) < 5,  # Reduzido de 10 para 5
            
            # URLs com muitos parâmetros (geralmente tracking)
            url.count('?') > 3 or url.count('&') > 8,  # Mais permissivo
            
            # URLs com muitos caracteres especiais
            url.count('/') > 10,  # Mais permissivo
        ]
        
        # Calcular score
        positive_score = sum(positive_indicators)
        negative_score = sum(negative_indicators)
        
        # Decisão mais permissiva
        if positive_score >= 1 and negative_score <= 2:  # Mais permissivo
            return True
        elif positive_score >= 2:
            return True
        elif negative_score >= 4:  # Mais restritivo apenas para casos muito negativos
            return False
        else:
            return positive_score > negative_score
    
    def get_filter_stats(self, original_count: int, filtered_count: int) -> Dict[str, Any]:
        """
        Retorna estatísticas do filtro
        
        Args:
            original_count: Número original de artigos
            filtered_count: Número após filtro
            
        Returns:
            Estatísticas do filtro
        """
        removed_count = original_count - filtered_count
        filter_rate = (removed_count / original_count * 100) if original_count > 0 else 0
        
        return {
            'original_count': original_count,
            'filtered_count': filtered_count,
            'removed_count': removed_count,
            'filter_rate': filter_rate,
            'efficiency': f"{filter_rate:.1f}% dos links não legíveis removidos"
        }


def main():
    """Teste do filtro"""
    filter_obj = LinkFilter()
    
    # Exemplos de URLs para teste
    test_articles = [
        {'url': 'https://techcrunch.com/2024/01/15/ai-breakthrough', 'title': 'AI Breakthrough Changes Everything'},
        {'url': 'https://facebook.com/share/123', 'title': 'Share on Facebook'},
        {'url': 'https://example.com/image.png', 'title': 'Image'},
        {'url': 'https://medium.com/@user/article-title', 'title': 'How to Build AI Apps'},
        {'url': 'https://youtube.com/watch?v=123', 'title': 'Video Tutorial'},
        {'url': 'https://news.bbc.com/technology/ai-update', 'title': 'AI Technology Update'},
    ]
    
    print("🧪 Testando Filtro de Links...")
    print("=" * 50)
    
    for article in test_articles:
        is_valid = filter_obj._is_readable_article(article['url'], article['title'])
        status = "✅ MANTIDO" if is_valid else "❌ REMOVIDO"
        print(f"{status}: {article['title']}")
        print(f"   URL: {article['url']}")
        print()
    
    # Testar filtro completo
    filtered = filter_obj.filter_links(test_articles)
    stats = filter_obj.get_filter_stats(len(test_articles), len(filtered))
    
    print(f"📊 Estatísticas:")
    print(f"   Original: {stats['original_count']}")
    print(f"   Filtrado: {stats['filtered_count']}")
    print(f"   Removidos: {stats['removed_count']}")
    print(f"   Taxa: {stats['filter_rate']:.1f}%")


if __name__ == "__main__":
    main()
