#!/usr/bin/env python3
"""
Script para debugar o SelectionAgent
"""
import json

# Carregar dados do cache
with open('cache/optimized_cache_20250905_161329.json', 'r', encoding='utf-8') as f:
    cache_data = json.load(f)

segmented_data = cache_data['segmented_data']

print('🔍 Investigando dados dos artigos...')

for category, articles in segmented_data.items():
    print(f'\n📂 {category}: {len(articles)} artigos')
    if len(articles) > 0:
        # Analisar alguns artigos
        for i, article in enumerate(articles[:3]):
            title = article.get('title', '')
            content = article.get('content', '')
            print(f'   📄 Artigo {i+1}:')
            print(f'      Título: "{title[:50]}..." (len: {len(title)})')
            print(f'      Conteúdo: "{content[:50]}..." (len: {len(content)})')
            print(f'      Tem URL: {"https://" in content}')
            
        # Testar critérios
        print(f'   🔍 Testando critérios:')
        for i, article in enumerate(articles[:5]):
            title = article.get('title', '').strip()
            content = article.get('content', '').strip()
            
            title_ok = len(title) >= 3
            content_ok = len(content) >= 20
            has_url = "https://" in content
            
            print(f'      Artigo {i+1}: título_ok={title_ok}, content_ok={content_ok}, has_url={has_url}')
            if not title_ok:
                print(f'         ❌ Título muito curto: "{title}"')
            if not content_ok:
                print(f'         ❌ Conteúdo muito curto: "{content[:30]}..."')
