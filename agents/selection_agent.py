#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SelectionAgent - Seleção Inteligente de Artigos
===============================================

Agent especializado em selecionar os artigos mais relevantes e com mais conteúdo
de cada categoria antes da leitura completa.

Funcionalidades:
- Analisa título e conteúdo resumido de cada artigo
- Seleciona os 10 mais relevantes por categoria
- Considera relevância, qualidade e quantidade de conteúdo
- Usa IA para fazer a seleção inteligente
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ai_service import AIService
from config.settings import OPENROUTER_API_KEY, OPENROUTER_MODEL


@dataclass
class ArticleSelection:
    """Resultado da seleção de um artigo"""
    title: str
    content_preview: str
    url: str
    relevance_score: float
    content_score: float
    category: str
    selected: bool = False


@dataclass
class SelectionResult:
    """Resultado da seleção de artigos por categoria"""
    category: str
    total_articles: int
    selected_articles: List[ArticleSelection]
    selection_criteria: str
    processing_time: float
    success: bool = True
    error_message: str = ""


class SelectionAgent:
    """Agent para seleção inteligente de artigos"""
    
    def __init__(self):
        """Inicializa o SelectionAgent"""
        self.ai_service = AIService()
        self.max_articles_per_category = 15
        self.min_content_length = 20   # Reduzido de 30 para 20
        self.min_title_length = 3      # Mantido
        
    def select_top_articles(self, segmentation_result: Dict[str, List[Any]]) -> Dict[str, SelectionResult]:
        """
        Seleciona os artigos mais relevantes de cada categoria
        
        Args:
            segmentation_result: Resultado da segmentação por categoria (pode ser Dict ou SegmentedContent)
            
        Returns:
            Dict com SelectionResult por categoria
        """
        print("🎯 Iniciando seleção inteligente de artigos...")
        start_time = time.time()
        
        selection_results = {}
        
        for category, articles in segmentation_result.items():
            print(f"\n📊 Processando categoria: {category}")
            print(f"   Total de artigos: {len(articles)}")
            
            try:
                # Converter SegmentedContent para dict se necessário
                articles_dict = []
                for article in articles:
                    if hasattr(article, 'title'):  # É um objeto SegmentedContent
                        articles_dict.append({
                            'title': article.title,
                            'content': article.content,
                            'url': getattr(article, 'url', ''),
                            'category': article.category.value if hasattr(article.category, 'value') else str(article.category)
                        })
                    else:  # Já é um dict
                        articles_dict.append(article)
                
                # Selecionar artigos desta categoria
                result = self._select_articles_for_category(category, articles_dict)
                selection_results[category] = result
                
                print(f"   ✅ Selecionados: {len(result.selected_articles)} artigos")
                print(f"   ⏱️ Tempo: {result.processing_time:.2f}s")
                
            except Exception as e:
                print(f"   ❌ Erro na categoria {category}: {str(e)}")
                selection_results[category] = SelectionResult(
                    category=category,
                    total_articles=len(articles),
                    selected_articles=[],
                    selection_criteria="Erro na seleção",
                    processing_time=0,
                    success=False,
                    error_message=str(e)
                )
        
        total_time = time.time() - start_time
        print(f"\n✅ Seleção concluída em {total_time:.2f}s")
        
        return selection_results
    
    def _select_articles_for_category(self, category: str, articles: List[Dict]) -> SelectionResult:
        """
        Seleciona artigos para uma categoria específica
        
        Args:
            category: Nome da categoria
            articles: Lista de artigos da categoria
            
        Returns:
            SelectionResult com artigos selecionados
        """
        start_time = time.time()
        
        # FASE 1: Filtrar artigos por qualidade básica
        filtered_articles = self._filter_by_quality(articles)
        print(f"   📊 Após filtro de qualidade: {len(filtered_articles)}/{len(articles)} artigos")
        
        # Se há poucos artigos após filtro, selecionar todos
        if len(filtered_articles) <= self.max_articles_per_category:
            selected_articles = []
            for article in filtered_articles:
                selected_articles.append(ArticleSelection(
                    title=article.get('title', 'Sem título'),
                    content_preview=article.get('content', '')[:500] + '...',
                    url=self._extract_url_from_content(article.get('content', '')),
                    relevance_score=1.0,
                    content_score=1.0,
                    category=category,
                    selected=True
                ))
            
            return SelectionResult(
                category=category,
                total_articles=len(filtered_articles),
                selected_articles=selected_articles,
                selection_criteria="Todos os artigos selecionados (poucos após filtro de qualidade)",
                processing_time=time.time() - start_time
            )
        
        # Usar IA para seleção inteligente
        return self._ai_select_articles(category, filtered_articles, start_time)
    
    def _ai_select_articles(self, category: str, articles: List[Dict], start_time: float) -> SelectionResult:
        """
        Usa IA para seleção inteligente de artigos
        
        Args:
            category: Nome da categoria
            articles: Lista de artigos
            start_time: Tempo de início
            
        Returns:
            SelectionResult com artigos selecionados pela IA
        """
        try:
            # Preparar dados para IA
            articles_data = []
            for i, article in enumerate(articles):
                articles_data.append({
                    'id': i,
                    'title': article.get('title', 'Sem título'),
                    'content_preview': article.get('content', '')[:800],  # Primeiros 800 chars
                    'url': self._extract_url_from_content(article.get('content', ''))
                })
            
            # Prompt para seleção
            prompt = self._create_selection_prompt(category, articles_data)
            
            # Chamar IA
            response = self.ai_service.generate_response(prompt)
            
            # Processar resposta da IA
            selected_indices = self._parse_ai_response(response, len(articles))
            
            # Criar artigos selecionados
            selected_articles = []
            for idx in selected_indices:
                if 0 <= idx < len(articles):
                    article = articles[idx]
                    selected_articles.append(ArticleSelection(
                        title=article.get('title', 'Sem título'),
                        content_preview=article.get('content', '')[:500] + '...',
                        url=self._extract_url_from_content(article.get('content', '')),
                        relevance_score=0.9,  # Score baseado na seleção da IA
                        content_score=0.8,
                        category=category,
                        selected=True
                    ))
            
            return SelectionResult(
                category=category,
                total_articles=len(articles),
                selected_articles=selected_articles,
                selection_criteria="Seleção por IA baseada em relevância e conteúdo",
                processing_time=time.time() - start_time
            )
            
        except Exception as e:
            # Fallback: selecionar os primeiros artigos
            print(f"   ⚠️ Erro na IA, usando seleção por ordem: {str(e)}")
            selected_articles = []
            for i, article in enumerate(articles[:self.max_articles_per_category]):
                selected_articles.append(ArticleSelection(
                    title=article.get('title', 'Sem título'),
                    content_preview=article.get('content', '')[:500] + '...',
                    url=self._extract_url_from_content(article.get('content', '')),
                    relevance_score=0.7,
                    content_score=0.7,
                    category=category,
                    selected=True
                ))
            
            return SelectionResult(
                category=category,
                total_articles=len(articles),
                selected_articles=selected_articles,
                selection_criteria="Seleção por ordem (fallback)",
                processing_time=time.time() - start_time
            )
    
    def _create_selection_prompt(self, category: str, articles_data: List[Dict]) -> str:
        """
        Cria prompt para seleção de artigos pela IA
        
        Args:
            category: Nome da categoria
            articles_data: Dados dos artigos
            
        Returns:
            Prompt formatado para IA
        """
        articles_text = ""
        for article in articles_data:
            articles_text += f"""
ID: {article['id']}
Título: {article['title']}
Conteúdo: {article['content_preview']}
URL: {article['url']}
---
"""
        
        prompt = f"""
Você é um especialista em curadoria de conteúdo sobre INTELIGÊNCIA ARTIFICIAL. Sua tarefa é selecionar os 15 artigos mais relevantes e com melhor qualidade da categoria "{category}".

CRITÉRIOS DE SELEÇÃO (em ordem de prioridade):
1. **ADERÊNCIA AO TEMA DE IA**: O artigo deve estar relacionado a Inteligência Artificial, Machine Learning, ou tecnologias emergentes
2. **RELEVÂNCIA PARA A CATEGORIA**: Deve ser específico para "{category}"
3. **QUALIDADE TEXTUAL**: Conteúdo substancial, não apenas links ou texto superficial
4. **ATUALIDADE**: Assuntos recentes e importantes
5. **DIVERSIDADE**: Variedade de subtemas dentro da categoria

IMPORTANTE: 
- Priorize artigos que combinam IA + {category}
- Rejeite artigos que não tenham relação clara com IA
- Prefira artigos com conteúdo detalhado e informativo

ARTIGOS DISPONÍVEIS:
{articles_text}

INSTRUÇÕES:
- Selecione exatamente 15 artigos (ou menos se houver menos de 15)
- Responda APENAS com os IDs dos artigos selecionados, separados por vírgula
- Exemplo: 0,3,7,12,15,18,22,25,28,31,35,38,42,45,48
- Não inclua explicações ou texto adicional
- Priorize QUALIDADE sobre quantidade

IDs dos artigos selecionados:
"""
        return prompt
    
    def _parse_ai_response(self, response: str, total_articles: int) -> List[int]:
        """
        Processa resposta da IA e extrai IDs dos artigos selecionados
        
        Args:
            response: Resposta da IA
            total_articles: Total de artigos disponíveis
            
        Returns:
            Lista de IDs selecionados
        """
        try:
            # Limpar resposta
            response = response.strip()
            
            # Procurar por números na resposta
            import re
            numbers = re.findall(r'\d+', response)
            
            # Converter para inteiros e filtrar IDs válidos
            selected_ids = []
            for num_str in numbers:
                try:
                    idx = int(num_str)
                    if 0 <= idx < total_articles:
                        selected_ids.append(idx)
                except ValueError:
                    continue
            
            # Limitar a 15 artigos
            return selected_ids[:self.max_articles_per_category]
            
        except Exception as e:
            print(f"   ⚠️ Erro ao processar resposta da IA: {str(e)}")
            # Fallback: selecionar os primeiros artigos
            return list(range(min(15, total_articles)))
    
    def _extract_url_from_content(self, content: str) -> str:
        """
        Extrai URL do conteúdo do artigo
        
        Args:
            content: Conteúdo do artigo
            
        Returns:
            URL extraída ou string vazia
        """
        if not content:
            return ""
        
        import re
        url_match = re.search(r'https?://[^\s]+', content)
        return url_match.group(0) if url_match else ""
    
    def get_selection_summary(self, selection_results: Dict[str, SelectionResult]) -> str:
        """
        Gera resumo da seleção realizada
        
        Args:
            selection_results: Resultados da seleção
            
        Returns:
            Resumo formatado
        """
        summary = "📊 RESUMO DA SELEÇÃO DE ARTIGOS\n"
        summary += "=" * 50 + "\n\n"
        
        total_articles = 0
        total_selected = 0
        
        for category, result in selection_results.items():
            summary += f"📁 {category.upper()}:\n"
            summary += f"   • Total de artigos: {result.total_articles}\n"
            summary += f"   • Selecionados: {len(result.selected_articles)}\n"
            summary += f"   • Critério: {result.selection_criteria}\n"
            summary += f"   • Tempo: {result.processing_time:.2f}s\n\n"
            
            total_articles += result.total_articles
            total_selected += len(result.selected_articles)
        
        summary += f"📈 TOTAIS:\n"
        summary += f"   • Artigos analisados: {total_articles}\n"
        summary += f"   • Artigos selecionados: {total_selected}\n"
        if total_articles > 0:
            summary += f"   • Taxa de seleção: {(total_selected/total_articles*100):.1f}%\n"
        else:
            summary += f"   • Taxa de seleção: 0.0%\n"
        
        return summary
    
    def _filter_by_quality(self, articles: List[Dict]) -> List[Dict]:
        """
        Filtra artigos por qualidade básica (tamanho, conteúdo, etc.)
        
        Args:
            articles: Lista de artigos para filtrar
            
        Returns:
            Lista de artigos filtrados
        """
        filtered = []
        
        for article in articles:
            title = article.get('title', '').strip()
            content = article.get('content', '').strip()
            
            # Verificar tamanho mínimo do título (mais permissivo)
            if len(title) < self.min_title_length:
                continue
                
            # Verificar tamanho mínimo do conteúdo (mais permissivo)
            if len(content) < self.min_content_length:
                continue
                
            # Verificar se tem conteúdo substancial (não apenas links)
            if self._has_substantial_content(content):
                filtered.append(article)
        
        # Se muito poucos artigos passaram no filtro, ser mais permissivo
        if len(filtered) < 3 and len(articles) > 0:
            print(f"   ⚠️ Apenas {len(filtered)} artigos passaram no filtro de qualidade. Relaxando critérios...")
            filtered = []
            for article in articles:
                title = article.get('title', '').strip()
                content = article.get('content', '').strip()
                
                # Critérios mais relaxados
                if len(title) >= 3 and len(content) >= 20:  # Muito mais permissivo
                    filtered.append(article)
        
        return filtered
    
    def _has_substantial_content(self, content: str) -> bool:
        """
        Verifica se o conteúdo tem substância (não é apenas links ou texto muito curto)
        
        Args:
            content: Conteúdo do artigo
            
        Returns:
            True se tem conteúdo substancial
        """
        # Para dados do cache que são principalmente URLs, ser mais permissivo
        # Verificar se tem pelo menos uma URL válida OU conteúdo mínimo
        import re
        urls = re.findall(r'https?://[^\s]+', content)
        
        # Aceitar se tiver pelo menos uma URL OU conteúdo com mais de 10 caracteres
        return len(urls) > 0 or len(content.strip()) >= 10


def main():
    """Função principal para teste do SelectionAgent"""
    print("🎯 Testando SelectionAgent...")
    
    # Dados de exemplo
    sample_data = {
        "recursos_humanos": [
            {"title": "Gestão de Equipes Remotas", "content": "Artigo sobre gestão..."},
            {"title": "Recrutamento Digital", "content": "Tendências em recrutamento..."},
        ],
        "marketing": [
            {"title": "Marketing Digital 2024", "content": "Estratégias de marketing..."},
            {"title": "SEO Avançado", "content": "Técnicas de SEO..."},
        ]
    }
    
    agent = SelectionAgent()
    results = agent.select_top_articles(sample_data)
    
    print("\n" + agent.get_selection_summary(results))


if __name__ == "__main__":
    main()
