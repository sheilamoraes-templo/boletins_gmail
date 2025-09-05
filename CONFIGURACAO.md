# 🔧 CONFIGURAÇÃO DO PROJETO BOLETINS_GMAIL

## 📋 **VARIÁVEIS DE AMBIENTE NECESSÁRIAS**

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```bash
# OpenRouter API (Gemini 2.5 Flash)
OPENROUTER_API_KEY=sk-or-v1-your-api-key-here
OPENROUTER_MODEL=google/gemini-2.5-flash
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_REFERER=https://templo.cc
OPENROUTER_APP_TITLE=Boletins_gmail

# Gmail API
GMAIL_CREDENTIALS_JSON=./credentials.json
GMAIL_TOKEN_PICKLE=./token.pickle
GMAIL_SCOPES=modify

# Email (opcional)
SENDER_EMAIL=seu-email@gmail.com
SENDER_PASSWORD=sua-senha-de-app
```

## 🚀 **COMO EXECUTAR**

1. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar Gmail API:**
   - Baixar `credentials.json` do Google Cloud Console
   - Colocar na raiz do projeto

3. **Executar pipeline completo:**
   ```bash
   python run_full_pipeline.py
   ```

4. **Executar pipeline com cache:**
   ```bash
   python pipeline_cache.py cache    # Criar cache
   python pipeline_cache.py boletins # Gerar boletins do cache
   ```

## ⚠️ **PROBLEMAS CORRIGIDOS**

- ✅ Bug crítico no CollectionAgent (função duplicada)
- ✅ API keys removidas do código (segurança)
- ✅ Método `_is_article_link` corrigido para `_is_valid_article_link`
- ✅ TranslatorAgent verificado e funcionando
- ✅ Estrutura de dados consistente

## 🎯 **PRÓXIMOS PASSOS**

1. Testar pipeline completo
2. Implementar melhorias de performance
3. Otimizar qualidade dos boletins
4. Implementar sistema de cache robusto
