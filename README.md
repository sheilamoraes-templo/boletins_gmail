# 📋 Boletins_gmail - Sistema de Automação de Newsletters com Agents Inteligentes

## 🎯 **Objetivo Principal**

Sistema automatizado de coleta, análise e geração de boletins de newsletters usando **5 Agents Inteligentes** especializados, com integração Gmail API e OpenRouter (Gemini 2.0 Flash).

## 🏗️ **Arquitetura dos Agents**

### **📧 Agent 01 - Coleta Inteligente**
- **Responsabilidade:** Coleta newsletters do Gmail usando IA para filtragem
- **Funcionalidades:**
  - Conexão com Gmail API
  - Filtragem inteligente de conteúdo relevante
  - Extração de links de artigos
  - Cálculo de scores de relevância

### **🧠 Agent 02 - Segmentação Inteligente**
- **Responsabilidade:** Categoriza e segmenta conteúdo usando IA avançada
- **Funcionalidades:**
  - Análise de categorias (marketing, legal, RH, tech)
  - Extração de palavras-chave
  - Análise de sentimento
  - Cálculo de confiança de categorização

### **📖 Agent 03 - Leitura Completa**
- **Responsabilidade:** Lê e analisa artigos na íntegra
- **Funcionalidades:**
  - Extração de conteúdo de páginas web
  - Análise completa com IA
  - Geração de resumos executivos
  - Identificação de pontos-chave

### **📋 Agent 04 - Geração de Boletins**
- **Responsabilidade:** Cria boletins inteligentes e insights
- **Funcionalidades:**
  - Geração de resumos executivos
  - Criação de seções por categoria
  - Análise de tendências
  - Geração de recomendações

### **🎯 Agent 05 - Orquestrador Principal**
- **Responsabilidade:** Coordena todos os Agents
- **Funcionalidades:**
  - Orquestração de todas as fases
  - Monitoramento de performance
  - Geração de relatórios consolidados
  - Verificação de saúde do sistema

## 📁 **Estrutura de Diretórios**

```
boletins_gmail/
├── agents/
│   ├── 01_collection_agent.py
│   ├── 02_segmentation_agent.py
│   ├── 03_reading_agent.py
│   ├── 04_bulletin_agent.py
│   ├── 05_orchestrator_agent.py
│   └── README.md
├── config/
│   ├── settings.py
│   └── __init__.py
├── services/
│   ├── gmail_service.py
│   ├── content_processor.py
│   └── report_generator.py
├── utils/
│   ├── safe_file_operations.py
│   ├── auto_backup.py
│   └── PREVENTION_GUIDE.md
├── .github/
│   └── workflows/
│       └── newsletter_automation.yml
├── logs/
├── outputs/
├── data/
├── reports/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 **Instalação e Configuração**

### **1. Instalar Dependências**
```bash
pip install -r requirements.txt
```

### **2. Configurar Variáveis de Ambiente**
```bash
# OpenRouter
export OPENROUTER_API_KEY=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
export OPENROUTER_MODEL=gemini-2.0-flash-exp
export OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Gmail API
export GMAIL_CREDENTIALS_JSON=/path/to/credentials.json
export GMAIL_TOKEN_PICKLE=./token.pickle
```

### **3. Executar Sistema**
```bash
python main.py
```

## 🔄 **Fluxo de Execução**

### **Fase 1: Coleta Inteligente**
1. Conectar com Gmail API
2. Buscar newsletters dos últimos 7 dias
3. Filtrar conteúdo relevante com IA
4. Extrair links de artigos

### **Fase 2: Segmentação Inteligente**
1. Analisar conteúdo com IA
2. Categorizar por segmentos
3. Calcular scores de relevância
4. Extrair palavras-chave

### **Fase 3: Leitura Completa**
1. Acessar links dos artigos
2. Extrair conteúdo completo
3. Analisar com IA
4. Gerar resumos e insights

### **Fase 4: Geração de Boletim**
1. Criar resumo executivo
2. Organizar por categorias
3. Analisar tendências
4. Gerar recomendações

### **Fase 5: Consolidação**
1. Gerar relatório final
2. Salvar dados estruturados
3. Enviar por email
4. Atualizar métricas

## 🎯 **Segmentos de Newsletter**

### **Marketing, Comunicação e Jornalismo**
- Fontes: Marketing Week, AdWeek, HubSpot, Mailchimp
- Foco: Tendências de marketing digital, comunicação corporativa

### **Direito Corporativo, Tributário e Jurídico**
- Fontes: Lexology, Law360, Bloomberg Law, Reuters Legal
- Foco: Mudanças legislativas, compliance, direito empresarial

### **Recursos Humanos e Gestão de Pessoas**
- Fontes: SHRM, HR.com, HR Technologist, Workforce
- Foco: Gestão de talentos, cultura organizacional, legislação trabalhista

## 🛡️ **Prevenção de Travamentos**

- **Timeouts** em todas as operações
- **Retry logic** com backoff exponencial
- **Logs detalhados** para monitoramento
- **Sistema de backup** automático
- **Robocopy** para operações de arquivo

## 📊 **Métricas e Monitoramento**

- Tempo de processamento por Agent
- Taxa de sucesso de operações
- Arquivos processados
- Erros encontrados e resolvidos
- Performance de APIs

## 🤝 **Contribuição**

Para contribuir com o projeto:

1. Fork o repositório
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 **Licença**

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

---

**🎯 Resultado Final:** Sistema completamente automatizado que coleta, analisa e gera boletins inteligentes de newsletters diariamente, enviando relatórios estruturados por email.
