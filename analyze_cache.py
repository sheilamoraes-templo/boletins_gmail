#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para analisar dados do cache
"""

import json
import os

def analyze_cache():
    cache_file = "cache/smart_cache_20250905_143058.json"
    
    try:
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("📊 ANÁLISE DO CACHE")
        print("=" * 50)
        
        for category, articles in data['segmented_data'].items():
            print(f"\n📁 {category.upper()}:")
            print(f"   Total de artigos: {len(articles)}")
            
            if articles:
                # Analisar primeiro artigo
                first_article = articles[0]
                title = first_article.get('title', '')
                content = first_article.get('content', '')
                
                print(f"   Exemplo - Título: '{title[:50]}...'")
                print(f"   Exemplo - Título length: {len(title)}")
                print(f"   Exemplo - Content length: {len(content)}")
                print(f"   Exemplo - Content preview: '{content[:100]}...'")
                
                # Contar palavras no conteúdo
                words = content.split()
                print(f"   Exemplo - Word count: {len(words)}")
                
                # Verificar se tem URLs
                import re
                urls = re.findall(r'https?://[^\s]+', content)
                print(f"   Exemplo - URLs encontradas: {len(urls)}")
                
    except Exception as e:
        print(f"❌ Erro ao analisar cache: {str(e)}")

if __name__ == "__main__":
    analyze_cache()
