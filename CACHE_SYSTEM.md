# 🚀 Sistema de Cache Inteligente - Boletins_gmail

## 🎯 **OBJETIVO**

O sistema de cache permite **evitar reprocessamento** desnecessário da coleta e segmentação, permitindo que você:

1. **Crie o cache uma vez** (coleta + segmentação)
2. **Gere quantos boletins quiser** rapidamente
3. **Teste melhorias** nos boletins sem perder tempo
4. **Desenvolva iterativamente** sem reprocessar dados

## 📋 **COMO USAR**

### **1. Criar Cache (Primeira vez)**
```bash
python smart_cache.py cache
```

**O que faz:**
- Coleta newsletters dos últimos 5 dias
- Extrai artigos de cada newsletter
- Segmenta artigos com IA em categorias
- Salva tudo em cache para uso futuro

**Tempo:** ~5-10 minutos (dependendo da quantidade de emails)

### **2. Gerar Boletins do Cache**
```bash
python smart_cache.py boletins
```

**O que faz:**
- Carrega dados do cache
- Lê artigos completos das URLs
- Gera boletins inteligentes
- Salva resultado em `outputs/`

**Tempo:** ~2-3 minutos (muito mais rápido!)

### **3. Listar Caches Disponíveis**
```bash
python smart_cache.py list
```

## 🔄 **FLUXO DE TRABALHO RECOMENDADO**

### **Desenvolvimento Iterativo:**
1. **Primeira vez:** `python smart_cache.py cache`
2. **Testar boletins:** `python smart_cache.py boletins`
3. **Ajustar código** dos boletins
4. **Testar novamente:** `python smart_cache.py boletins`
5. **Repetir** quantas vezes necessário

### **Quando Recriar Cache:**
- **Novos emails** chegaram
- **Mudanças** na coleta/segmentação
- **Cache muito antigo** (>7 dias)

## 📁 **ESTRUTURA DE ARQUIVOS**

```
cache/
├── smart_cache_20250105_143022.json    # Cache com timestamp
├── latest_smart_cache.json             # Referência ao mais recente
└── ...

outputs/
├── boletins_cache_20250105_143045.json  # Resultado dos boletins
└── ...
```

## ⚡ **VANTAGENS DO SISTEMA**

### **Performance:**
- **Cache:** ~5-10 min (uma vez)
- **Boletins:** ~2-3 min (quantas vezes quiser)
- **Total:** Economia de 70-80% do tempo

### **Desenvolvimento:**
- **Teste rápido** de melhorias
- **Iteração ágil** nos boletins
- **Sem reprocessamento** desnecessário

### **Confiabilidade:**
- **Dados consistentes** entre testes
- **Menos chamadas** à API do Gmail
- **Menos custos** de IA

## 🔧 **CONFIGURAÇÃO**

### **Variáveis de Ambiente Necessárias:**
```bash
OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=google/gemini-2.5-flash
GMAIL_CREDENTIALS_JSON=./credentials.json
GMAIL_TOKEN_PICKLE=./token.pickle
```

### **Arquivos Necessários:**
- `credentials.json` (Gmail API)
- `token.pickle` (será criado automaticamente)

## 🚨 **PROBLEMAS COMUNS**

### **"Nenhum cache encontrado"**
- Execute primeiro: `python smart_cache.py cache`

### **"Erro de autenticação"**
- Verifique se `credentials.json` existe
- Execute `python create_credentials.py` se necessário

### **"API key não encontrada"**
- Configure `OPENROUTER_API_KEY` no `.env`

## 💡 **DICAS**

1. **Crie cache pela manhã** quando há mais emails
2. **Teste boletins várias vezes** para ajustar qualidade
3. **Recrie cache semanalmente** para dados frescos
4. **Use `list`** para ver caches disponíveis
5. **Mantenha backups** dos caches importantes

## 🎯 **PRÓXIMOS PASSOS**

1. **Teste o sistema:** `python smart_cache.py cache`
2. **Gere primeiros boletins:** `python smart_cache.py boletins`
3. **Ajuste qualidade** dos boletins
4. **Itere rapidamente** com o cache
5. **Automatize** com cron/scheduler se necessário
