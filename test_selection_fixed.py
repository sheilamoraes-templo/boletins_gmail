#!/usr/bin/env python3
"""
Script para testar SelectionAgent com dados corrigidos
"""
import json
from agents.selection_agent import SelectionAgent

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

# Testar SelectionAgent
sa = SelectionAgent()

print('🎯 Testando SelectionAgent com dados corrigidos...')
for category, articles in segmented_data.items():
    print(f'\n📂 {category}: {len(articles)} artigos')
    if len(articles) > 0:
        # Testar filtro de qualidade
        filtered = sa._filter_by_quality(articles)
        print(f'   ✅ Após filtro de qualidade: {len(filtered)} artigos')
        
        # Testar conteúdo substancial
        substantial = [a for a in filtered if sa._has_substantial_content(a.get('content', ''))]
        print(f'   ✅ Com conteúdo substancial: {len(substantial)} artigos')
        
        if len(substantial) > 0:
            title = substantial[0].get('title', 'Sem título')
            print(f'   📄 Exemplo: {title[:50]}...')
