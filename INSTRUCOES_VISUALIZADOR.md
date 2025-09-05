# 🌐 Visualizador Web - Boletins_gmail

## ✅ Status: SERVIDOR FUNCIONANDO!

O servidor web está rodando perfeitamente em **http://localhost:8080**

## 🚀 Como Usar

1. **Abra seu navegador** (Chrome, Firefox, Edge, etc.)
2. **Digite na barra de endereços**: `http://localhost:8080`
3. **Pressione Enter**

## 🎮 Funcionalidades Disponíveis

### 🚀 Executar Pipeline
- Clique no botão "🚀 Executar Pipeline"
- O sistema irá:
  - Coletar newsletters do Gmail (últimos 5 dias)
  - Segmentar conteúdo por IA
  - Ler artigos selecionados
  - Gerar boletim inteligente
- Tempo estimado: 30-60 segundos

### 📊 Carregar Resultados
- Clique no botão "📊 Carregar Resultados"
- Mostra os últimos resultados salvos
- Não executa o pipeline novamente

## 📋 O que Você Verá

### Status
- ✅ Confirmação de sucesso
- ⏱️ Tempo total de execução
- 📧 Número de newsletters coletadas
- 📄 Número de artigos processados
- 📂 Número de segmentos criados

### Boletim Gerado
- **Resumo Executivo**: Visão geral dos principais temas
- **Segmentos Organizados**: 
  - Marketing/Comunicação/Jornalismo
  - RH/Gestão de Pessoas
  - Tecnologia
  - etc.
- **Itens Destacados**: Artigos importantes com insights
- **Por que importa**: Explicação da relevância de cada item

## 🔧 Solução de Problemas

### Se a página não carregar:
1. Verifique se o servidor está rodando: `netstat -an | findstr :8080`
2. Tente acessar: `http://127.0.0.1:8080`
3. Limpe o cache do navegador (Ctrl+F5)

### Se der erro de conexão:
1. Verifique se o Python está rodando
2. Reinicie o servidor: `python quick_web_server.py`

### Se não aparecer resultados:
1. Clique em "📊 Carregar Resultados" primeiro
2. Se não houver resultados, execute o pipeline
3. Verifique se há arquivos em `outputs/`

## 📁 Arquivos Gerados

Os resultados são salvos automaticamente em:
- `outputs/web_pipeline_YYYYMMDD_HHMMSS.json`
- `outputs/boletim_simples_YYYYMMDD_HHMMSS.json`

## 🛑 Para Parar o Servidor

No terminal onde o servidor está rodando, pressione **Ctrl+C**

---

## 🎯 RESUMO RÁPIDO

1. **Acesse**: http://localhost:8080
2. **Clique**: "🚀 Executar Pipeline"
3. **Aguarde**: 30-60 segundos
4. **Visualize**: Seus boletins inteligentes!

**O sistema está funcionando perfeitamente!** 🚀
