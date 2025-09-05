# 🔐 CONFIGURAÇÃO DE CREDENCIAIS - BOLETINS GMAIL

## 📋 **ARQUIVOS NECESSÁRIOS PARA FUNCIONAMENTO:**

### 1. **Arquivo .env** (variáveis de ambiente)
```
# Gmail API
GMAIL_CREDENTIALS_FILE=config/client_secret_*.json
GMAIL_TOKEN_FILE=config/token.json

# OpenRouter API
OPENROUTER_API_KEY=sua_chave_aqui

# Configurações do sistema
MAX_LINKS_PER_NEWSLETTER=20
CACHE_DIR=cache
OUTPUT_DIR=outputs
```

### 2. **Arquivo config/client_secret_*.json** (Google OAuth)
- Baixar do Google Cloud Console
- Projeto: Boletins Gmail
- Credenciais OAuth 2.0

### 3. **Arquivo config/token.json** (gerado automaticamente)
- Criado na primeira execução
- Contém tokens de acesso do Gmail

## 🚀 **COMO RESTAURAR:**

1. **Copiar arquivos do backup:**
   ```bash
   cp backup_sensivel/.env .
   cp backup_sensivel/client_secret_*.json config/
   ```

2. **Executar pipeline:**
   ```bash
   python optimized_cache.py cache
   ```

## ⚠️ **IMPORTANTE:**
- Estes arquivos NUNCA devem ser commitados no Git
- Manter backup local seguro
- Usar variáveis de ambiente em produção
