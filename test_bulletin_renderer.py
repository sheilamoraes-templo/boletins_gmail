#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste do Bulletin Renderer
==========================

Script para testar o renderizador de boletins com dados de exemplo.
"""

import os
import sys
from datetime import datetime
from utils.bulletin_renderer import render_bulletin_html, render_bulletin_text

def create_sample_bulletin_data():
    """Cria dados de exemplo para testar o renderizador."""
    
    sample_bulletin = {
        "executive_summary": "Esta semana foi marcada por avanços significativos em tecnologia, com destaque para o lançamento de novas ferramentas de IA e atualizações importantes em plataformas de marketing digital. Principais destaques incluem o anúncio do Gemini 2.0 do Google e novas regulamentações de IA no setor financeiro.",
        "segments": {
            "technology": {
                "executive_summary": "Tecnologia em alta com novos lançamentos e inovações",
                "weekly_summary": "Esta semana foi marcada por avanços significativos em inteligência artificial, com o Google e Meta liderando inovações em ferramentas multimodais e automação de marketing. O setor demonstra forte crescimento em investimentos e adoção de novas tecnologias.",
                "items": [
                    {
                        "title": "Google lança Gemini 2.0 com capacidades multimodais revolucionárias",
                        "insight": "Nova versão do modelo de IA do Google apresenta avanços significativos em processamento de texto, imagem e áudio simultaneamente.",
                        "why_it_matters": "Representa um salto tecnológico que pode revolucionar a forma como interagimos com IA, impactando diversos setores.",
                        "link": "https://techcrunch.com/gemini-2.0-launch"
                    },
                    {
                        "title": "Meta anuncia ferramentas de IA para otimização de campanhas",
                        "insight": "Nova suite de ferramentas promete revolucionar a forma como empresas gerenciam campanhas publicitárias.",
                        "why_it_matters": "Automação de campanhas e otimização em tempo real podem reduzir custos e aumentar ROI significativamente.",
                        "link": "https://marketingweek.com/meta-ai-tools"
                    }
                ],
                "selected_links": [
                    {"title": "Google lança Gemini 2.0 com capacidades multimodais", "url": "https://techcrunch.com/gemini-2.0-launch"},
                    {"title": "Meta anuncia ferramentas de IA para campanhas", "url": "https://marketingweek.com/meta-ai-tools"},
                    {"title": "Microsoft atualiza Azure com novos recursos de IA", "url": "https://microsoft.com/azure-ai-update"},
                    {"title": "Startup brasileira desenvolve IA para análise de dados", "url": "https://startup.com.br/ai-analytics"}
                ]
            },
            "marketing": {
                "executive_summary": "Marketing digital evolui com novas estratégias e ferramentas",
                "weekly_summary": "O marketing digital continua sua evolução acelerada, com foco crescente em personalização e automação. As empresas estão investindo pesadamente em ferramentas de análise de dados e estratégias de engajamento multicanal.",
                "items": [
                    {
                        "title": "Tendências de marketing digital para 2024",
                        "insight": "Análise completa das principais tendências que moldarão o marketing digital no próximo ano.",
                        "why_it_matters": "Personalização avançada e automação inteligente serão diferenciais competitivos essenciais.",
                        "link": "https://marketinginsights.com/trends-2024"
                    },
                    {
                        "title": "Como otimizar campanhas de email marketing",
                        "insight": "Guia prático com estratégias comprovadas para melhorar o desempenho de campanhas de email.",
                        "why_it_matters": "Segmentação inteligente e testes A/B podem dobrar as taxas de conversão.",
                        "link": "https://emailmarketing.com/optimization-guide"
                    }
                ],
                "selected_links": [
                    {"title": "Tendências de marketing digital para 2024", "url": "https://marketinginsights.com/trends-2024"},
                    {"title": "Como otimizar campanhas de email marketing", "url": "https://emailmarketing.com/optimization-guide"},
                    {"title": "Nova ferramenta de análise de dados para marketing", "url": "https://analytics.com/marketing-tool"},
                    {"title": "Estratégias de marketing em redes sociais", "url": "https://socialmedia.com/strategies"}
                ]
            },
            "corporate_law": {
                "executive_summary": "Direito corporativo enfrenta novos desafios tecnológicos",
                "weekly_summary": "A semana foi marcada por importantes decisões regulatórias sobre tecnologia e inovação. O STF e outros órgãos reguladores estão estabelecendo novos parâmetros para o uso de IA e proteção de dados no setor corporativo.",
                "items": [
                    {
                        "title": "STF decide sobre regulamentação de IA no setor financeiro",
                        "insight": "Decisão histórica estabelece parâmetros para uso de inteligência artificial em instituições financeiras.",
                        "why_it_matters": "Regulamentação específica e responsabilidade civil definem o futuro do uso de IA no setor.",
                        "link": "https://juridico.com/stf-ai-financeiro"
                    },
                    {
                        "title": "Novas diretrizes para compliance digital",
                        "insight": "Atualizações importantes nas diretrizes de compliance para empresas digitais.",
                        "why_it_matters": "LGPD atualizada e cybersecurity são fundamentais para evitar multas e proteger dados.",
                        "link": "https://compliance.com/digital-guidelines"
                    }
                ],
                "selected_links": [
                    {"title": "STF decide sobre regulamentação de IA no setor financeiro", "url": "https://juridico.com/stf-ai-financeiro"},
                    {"title": "Novas diretrizes para compliance digital", "url": "https://compliance.com/digital-guidelines"},
                    {"title": "ANPD publica novas regras de proteção de dados", "url": "https://anpd.gov.br/novas-regras"},
                    {"title": "CVM atualiza regulamentação para fintechs", "url": "https://cvm.gov.br/fintech-regulacao"}
                ]
            }
        },
        "highlights": [
            "Inteligência Artificial revoluciona automação de marketing",
            "Compliance digital se torna prioridade para empresas",
            "Regulamentação de IA avança no Brasil",
            "Ferramentas de produtividade crescem 60% no mercado",
            "Marketing personalizado baseado em dados é tendência"
        ]
    }
    
    return sample_bulletin

def test_html_renderer():
    """Testa o renderizador HTML."""
    print("🔍 Testando renderizador HTML...")
    
    sample_data = create_sample_bulletin_data()
    
    try:
        html_content = render_bulletin_html(sample_data)
        
        # Salvar arquivo HTML para visualização
        output_file = "outputs/sample_bulletin.html"
        os.makedirs("outputs", exist_ok=True)
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"✅ HTML gerado com sucesso!")
        print(f"   Arquivo salvo: {output_file}")
        print(f"   Tamanho: {len(html_content)} caracteres")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao gerar HTML: {e}")
        return False

def test_text_renderer():
    """Testa o renderizador de texto."""
    print("\n🔍 Testando renderizador de texto...")
    
    sample_data = create_sample_bulletin_data()
    
    try:
        text_content = render_bulletin_text(sample_data)
        
        # Salvar arquivo de texto
        output_file = "outputs/sample_bulletin.txt"
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text_content)
        
        print(f"✅ Texto gerado com sucesso!")
        print(f"   Arquivo salvo: {output_file}")
        print(f"   Tamanho: {len(text_content)} caracteres")
        
        # Mostrar preview
        print("\n📄 Preview do texto:")
        print("-" * 50)
        print(text_content[:500] + "..." if len(text_content) > 500 else text_content)
        print("-" * 50)
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao gerar texto: {e}")
        return False

def open_html_in_browser():
    """Tenta abrir o HTML no navegador."""
    import webbrowser
    
    html_file = "outputs/sample_bulletin.html"
    
    if os.path.exists(html_file):
        try:
            # Converter para URL file://
            file_url = f"file:///{os.path.abspath(html_file).replace(os.sep, '/')}"
            webbrowser.open(file_url)
            print(f"🌐 Abrindo {html_file} no navegador...")
            return True
        except Exception as e:
            print(f"❌ Erro ao abrir no navegador: {e}")
            return False
    else:
        print(f"❌ Arquivo {html_file} não encontrado")
        return False

def main():
    """Função principal de teste."""
    print("🚀 Teste do Bulletin Renderer")
    print("=" * 50)
    
    # Testar renderizador HTML
    html_success = test_html_renderer()
    
    # Testar renderizador de texto
    text_success = test_text_renderer()
    
    # Tentar abrir no navegador
    if html_success:
        print("\n🌐 Tentando abrir no navegador...")
        open_html_in_browser()
    
    # Resumo
    print("\n📊 Resumo dos testes:")
    print(f"   HTML: {'✅ Sucesso' if html_success else '❌ Falha'}")
    print(f"   Texto: {'✅ Sucesso' if text_success else '❌ Falha'}")
    
    if html_success and text_success:
        print("\n🎉 Todos os testes passaram!")
        print("   Você pode visualizar o boletim em:")
        print(f"   - HTML: outputs/sample_bulletin.html")
        print(f"   - Texto: outputs/sample_bulletin.txt")
    else:
        print("\n⚠️ Alguns testes falharam. Verifique os erros acima.")

if __name__ == "__main__":
    main()
