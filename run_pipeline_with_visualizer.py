#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Executa o pipeline e gera relatório visual
=========================================

Executa o pipeline completo e gera um relatório HTML com os dados coletados.
"""

import os
import sys
import asyncio
import time
from datetime import datetime

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator_agent import OrchestratorAgent
from visualizer import extract_pipeline_data, create_html_report

async def run_pipeline_with_timeout():
    """Executa o pipeline com timeout global."""
    print("🚀 INICIANDO PIPELINE COM VISUALIZADOR")
    print("=" * 50)
    
    # Configurar timeout global (30 minutos)
    timeout_seconds = 1800
    
    async def timeout_watcher():
        """Monitora o tempo total de execução."""
        await asyncio.sleep(timeout_seconds)
        print(f"⏰ TIMEOUT: Pipeline executando há mais de {timeout_seconds} segundos")
        return None
    
    async def run_pipeline():
        """Executa o pipeline principal."""
        try:
            print("🔧 Inicializando orquestrador...")
            orchestrator = OrchestratorAgent()
            
            print("🚀 Executando pipeline...")
            result = orchestrator.run()
            
            print("✅ Pipeline concluído!")
            return result
            
        except Exception as e:
            print(f"❌ Erro no pipeline: {e}")
            return None
    
    # Executar pipeline com timeout
    try:
        result = await asyncio.wait_for(
            asyncio.create_task(run_pipeline()),
            timeout=timeout_seconds
        )
        
        if result:
            print("\n📊 Gerando relatório visual...")
            
            # Extrair dados do resultado
            data = extract_pipeline_data(result)
            
            # Gerar relatório HTML
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"relatorio_pipeline_{timestamp}.html"
            
            create_html_report(data, report_file)
            
            print(f"✅ Relatório gerado: {report_file}")
            print(f"📂 Abra o arquivo no seu navegador para visualizar os dados")
            
            # Mostrar resumo no terminal
            print("\n📈 RESUMO DOS DADOS:")
            print(f"  📧 Newsletters: {data['collection_stats'].get('total_newsletters', 0)}")
            print(f"  📄 Artigos extraídos: {data['collection_stats'].get('total_articles', 0)}")
            print(f"  🧠 Categorias: {data['segmentation_stats'].get('categories_found', 0)}")
            print(f"  📖 Artigos lidos: {data['reading_stats'].get('successful_reads', 0)}")
            
            if data['errors']:
                print(f"  ⚠️ Erros: {len(data['errors'])}")
                for error in data['errors'][:3]:  # Mostrar apenas os primeiros 3
                    print(f"    - {error}")
            
            return result
        else:
            print("❌ Pipeline falhou - nenhum resultado disponível")
            return None
            
    except asyncio.TimeoutError:
        print(f"⏰ TIMEOUT: Pipeline excedeu {timeout_seconds} segundos")
        return None
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        return None

def main():
    """Função principal."""
    start_time = time.time()
    
    try:
        # Executar pipeline
        result = asyncio.run(run_pipeline_with_timeout())
        
        total_time = time.time() - start_time
        print(f"\n⏱️ Tempo total de execução: {total_time:.2f} segundos")
        
        if result:
            print("🎉 Execução concluída com sucesso!")
        else:
            print("❌ Execução falhou")
            
    except KeyboardInterrupt:
        print("\n⏹️ Execução interrompida pelo usuário")
    except Exception as e:
        print(f"❌ Erro crítico: {e}")

if __name__ == "__main__":
    main()
