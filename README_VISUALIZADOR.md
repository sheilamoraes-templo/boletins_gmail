# 📊 Visualizador Intermediário - Boletins_gmail

## 🎯 **OBJETIVO**

Criar um visualizador que mostra os dados coletados **ANTES** da geração dos boletins, permitindo visualizar:
- Newsletters coletadas do Gmail
- Artigos extraídos
- Links encontrados
- Estatísticas de coleta
- Tentativas de segmentação (mesmo com falhas)

## 🚀 **COMO USAR**

### **1. Configuração Rápida**
```bash
# Configurar ambiente
python setup_test_environment.py

# Instalar dependências (se necessário)
pip install -r requirements.txt
```

### **2. Executar Visualizador**
```bash
# Teste completo do visualizador
python test_intermediate_visualizer.py

# Ou apenas o visualizador
python intermediate_visualizer.py
```

### **3. Verificar Resultados**
- **Relatório HTML**: `outputs/relatorio_intermediario_YYYYMMDD_HHMMSS.html`
- **Dados JSON**: `outputs/dados_coleta_YYYYMMDD_HHMMSS.json`

## 📁 **ARQUIVOS CRIADOS**

### **Scripts Principais:**
- `intermediate_visualizer.py` - Visualizador principal
- `simple_orchestrator.py` - Orquestrador simplificado
- `test_intermediate_visualizer.py` - Testes do visualizador
- `setup_test_environment.py` - Configuração do ambiente

### **Scripts de Teste:**
- `test_collection_only.py` - Teste apenas de coleta
- `test_collection.py` - Teste completo de coleta

## 🔧 **FUNCIONALIDADES**

### **Visualizador Intermediário:**
- ✅ Coleta newsletters do Gmail
- ✅ Extrai artigos e links
- ✅ Gera estatísticas detalhadas
- ✅ Cria relatório HTML visual
- ✅ Salva dados em JSON
- ✅ Funciona sem IA (modo offline)

### **Relatório HTML Inclui:**
- 📊 Estatísticas gerais (newsletters, artigos, tempo)
- 📧 Lista de newsletters coletadas
- 📄 Artigos extraídos com links
- 🌐 Estatísticas por fonte e domínio
- ⚠️ Erros encontrados (se houver)

## 📊 **EXEMPLO DE SAÍDA**

```
🚀 Boletins_gmail - Visualizador Intermediário
============================================================
📊 Coletando dados...
✅ Dados coletados: 15 newsletters, 127 artigos
📄 Gerando relatório HTML...
✅ Relatório salvo: outputs/relatorio_intermediario_20241220_143022.html
💾 Salvando dados JSON...
✅ Dados JSON salvos: outputs/dados_coleta_20241220_143022.json

📈 RESUMO:
  📧 Newsletters: 15
  📄 Artigos: 127
  ⏱️ Tempo: 45.32s
  ✅ Taxa de sucesso: 100.0%

📂 Arquivos gerados:
  🌐 Relatório HTML: outputs/relatorio_intermediario_20241220_143022.html
  📊 Dados JSON: outputs/dados_coleta_20241220_143022.json

🎉 Visualizador intermediário concluído!
```

## 🛠️ **RESOLUÇÃO DE PROBLEMAS**

### **Erro: "Arquivo de credenciais não encontrado"**
```bash
# Solução: Configure as credenciais do Gmail
export GMAIL_CREDENTIALS_JSON=/caminho/para/credentials.json
```

### **Erro: "401 Unauthorized" (OpenRouter)**
```bash
# Solução: Configure a chave da API
export OPENROUTER_API_KEY=sua_chave_aqui
```

### **Erro: "Nenhuma newsletter coletada"**
- Verifique se há emails recentes no Gmail
- Confirme se as credenciais estão corretas
- Verifique se a API do Gmail está habilitada

## 📈 **PRÓXIMOS PASSOS**

1. **✅ Concluído**: Visualizador intermediário funcionando
2. **🔄 Em andamento**: Testes individuais dos agents
3. **⏳ Pendente**: Correção dos problemas de API
4. **⏳ Pendente**: Implementação do modo fallback
5. **⏳ Pendente**: Integração completa do pipeline

## 💡 **VANTAGENS DO VISUALIZADOR**

- **Modo Offline**: Funciona sem IA, apenas coleta dados
- **Visualização Imediata**: Vê os dados coletados antes do processamento
- **Debugging Fácil**: Identifica problemas na coleta
- **Relatórios Bonitos**: HTML visual com estatísticas
- **Dados Estruturados**: JSON para análise posterior

## 🎯 **RESULTADO ESPERADO**

O visualizador deve mostrar:
- ✅ Newsletters coletadas do Gmail
- ✅ Artigos extraídos com títulos e links
- ✅ Estatísticas por fonte e domínio
- ✅ Relatório HTML visual
- ✅ Dados JSON estruturados

Isso permite verificar se a coleta está funcionando corretamente antes de tentar resolver os problemas de IA e segmentação.
