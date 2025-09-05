#!/usr/bin/env python3
"""
Script para testar filtros sem AIService
"""
import json
import re

# Carregar dados do cache
with open('cache/optimized_cache_20250905_161329.json', 'r', encoding='utf-8') as f:
    cache_data = json.load(f)

# Simular dados corrigidos (com conteúdo)
segmented_data = cache_data['segmented_data']

print('🔧 Testando com dados corrigidos...')

# Corrigir dados simulando que agora têm conteúdo
for category, articles in segmented_data.items():
    for article in articles:
        if not article.get('content') or len(article.get('content', '')) < 10:
            article['content'] = article.get('title', '') + ' - Artigo sobre tecnologia e inovação.'

# Critérios ajustados
min_title_length = 3
min_content_length = 20

def has_substantial_content(content):
    urls = re.findall(r'https?://[^\s]+', content)
    return len(urls) > 0 or len(content.strip()) >= 10

def filter_by_quality(articles):
    filtered = []
    for article in articles:
        title = article.get('title', '').strip()
        content = article.get('content', '').strip()
        
        if len(title) < min_title_length:
            continue
        if len(content) < min_content_length:
            continue
        if has_substantial_content(content):
            filtered.append(article)
    
    # Se muito poucos artigos passaram no filtro, ser mais permissivo
    if len(filtered) < 3 and len(articles) > 0:
        print(f'   ⚠️ Apenas {len(filtered)} artigos passaram no filtro. Relaxando critérios...')
        filtered = []
        for article in articles:
            title = article.get('title', '').strip()
            content = article.get('content', '').strip()
            
            if len(title) >= 3 and len(content) >= 20:
                filtered.append(article)
    
    return filtered

print('🎯 Testando filtros com dados corrigidos...')
total_selected = 0

for category, articles in segmented_data.items():
    print(f'\n📂 {category}: {len(articles)} artigos')
    if len(articles) > 0:
        # Testar filtro de qualidade
        filtered = filter_by_quality(articles)
        print(f'   ✅ Após filtro de qualidade: {len(filtered)} artigos')
        
        # Testar conteúdo substancial
        substantial = [a for a in filtered if has_substantial_content(a.get('content', ''))]
        print(f'   ✅ Com conteúdo substancial: {len(substantial)} artigos')
        
        total_selected += len(substantial)
        
        if len(substantial) > 0:
            title = substantial[0].get('title', 'Sem título')
            print(f'   📄 Exemplo: {title[:50]}...')

print(f'\n🎉 TOTAL SELECIONADO: {total_selected} artigos')
