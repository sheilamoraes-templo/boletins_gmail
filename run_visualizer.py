#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Execução Rápida do Visualizador - Boletins_gmail
===============================================

Script para executar rapidamente o visualizador intermediário
e gerar relatórios dos dados coletados.
"""

import os
import sys
import time
from datetime import datetime

def main():
    """Função principal de execução rápida."""
    print("🚀 Execução Rápida do Visualizador - Boletins_gmail")
    print("=" * 60)
    
    start_time = time.time()
    
    try:
        # Verificar se o arquivo existe
        if not os.path.exists("intermediate_visualizer.py"):
            print("❌ Arquivo intermediate_visualizer.py não encontrado")
            print("💡 Execute primeiro: python setup_test_environment.py")
            return False
        
        # Importar visualizador
        print("📦 Importando visualizador...")
        from intermediate_visualizer import IntermediateVisualizer
        
        # Criar visualizador
        print("🔧 Criando visualizador...")
        visualizer = IntermediateVisualizer()
        
        # Coletar dados
        print("📊 Coletando dados do Gmail...")
        data = visualizer.collect_data_only()
        
        # Verificar se os dados foram coletados
        if not data or not data.get('newsletters'):
            print("⚠️ Nenhum dado coletado")
            print("💡 Verifique suas credenciais do Gmail")
            return False
        
        # Gerar relatório HTML
        print("📄 Gerando relatório HTML...")
        html_file = visualizer.save_report(data)
        
        # Gerar dados JSON
        print("💾 Salvando dados JSON...")
        json_file = visualizer.save_json_data(data)
        
        # Calcular tempo total
        total_time = time.time() - start_time
        
        # Mostrar resumo
        print("\n📈 RESUMO DA EXECUÇÃO:")
        print("=" * 30)
        
        stats = data.get('collection_stats', {})
        articles_summary = data.get('articles_summary', {})
        
        print(f"📧 Newsletters coletadas: {stats.get('newsletters_collected', 0)}")
        print(f"📄 Artigos extraídos: {articles_summary.get('total_articles', 0)}")
        print(f"⏱️ Tempo de execução: {total_time:.2f}s")
        print(f"✅ Taxa de sucesso: {stats.get('success_rate', 0):.1%}")
        
        print(f"\n📂 Arquivos gerados:")
        print(f"  🌐 Relatório HTML: {html_file}")
        print(f"  📊 Dados JSON: {json_file}")
        
        # Mostrar estatísticas detalhadas
        if articles_summary.get('sources'):
            print(f"\n📈 Fontes principais:")
            sorted_sources = sorted(articles_summary['sources'].items(), key=lambda x: x[1], reverse=True)
            for source, count in sorted_sources[:5]:
                print(f"  - {source}: {count} newsletters")
        
        if articles_summary.get('domains'):
            print(f"\n🌐 Domínios principais:")
            sorted_domains = sorted(articles_summary['domains'].items(), key=lambda x: x[1], reverse=True)
            for domain, count in sorted_domains[:5]:
                print(f"  - {domain}: {count} artigos")
        
        print(f"\n🎉 Execução concluída com sucesso!")
        print(f"💡 Abra o arquivo HTML no navegador para visualizar os dados")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante execução: {e}")
        print(f"💡 Verifique as configurações e tente novamente")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
