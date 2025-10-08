# Estrutura do Projeto - Bybit Trading Bot

## 📁 Visão Geral

```
trading-bot/
├── config/                     # Configurações
│   ├── config.json            # Configuração principal (não versionado)
│   └── config.example.json    # Exemplo de configuração
│
├── src/                        # Código fonte
│   ├── __init__.py            # Inicialização do pacote
│   ├── runner.py              # Ponto de entrada principal
│   ├── trading_bot.py         # Classe principal do bot
│   ├── exchange.py            # Interface com Bybit/CCXT
│   ├── strategy.py            # Lógica da estratégia de trading
│   ├── technical_indicators.py # Cálculo de indicadores técnicos
│   ├── pattern_detector.py    # Detecção de padrões gráficos
│   ├── risk_management.py     # Gestão de risco
│   ├── order_manager.py       # Gestão de ordens
│   ├── telegram_notifier.py   # Notificações via Telegram
│   └── backtester.py          # Sistema de backtesting
│
├── .gitignore                  # Arquivos ignorados pelo Git
├── README.md                   # Documentação principal
├── INSTALL.md                  # Guia de instalação
├── USAGE.md                    # Guia de uso
├── PROJECT_STRUCTURE.md        # Este arquivo
├── requirements.txt            # Dependências Python
├── start.sh                    # Script de inicialização (Linux/macOS)
├── run.py                      # Launcher Python (multi-plataforma)
└── check_setup.py             # Verificador de configuração
```

## 📄 Descrição dos Arquivos

### Configuração

- **config/config.json**: Arquivo de configuração principal com API keys, parâmetros de trading, etc.
- **config/config.example.json**: Template de configuração

### Código Principal

- **src/runner.py**: Ponto de entrada, carrega configuração e inicia o bot
- **src/trading_bot.py**: Orquestra todos os componentes, gerencia ciclo de vida

### Componentes de Trading

- **src/exchange.py**: 
  - Interface com Bybit via CCXT
  - Gerencia conexões, ordens e posições
  - Suporte para testnet e paper trading

- **src/strategy.py**:
  - Implementa a estratégia de trading
  - Combina indicadores e padrões
  - Gera sinais de compra/venda

- **src/technical_indicators.py**:
  - Calcula EMAs, RSI, MACD, ATR
  - Volume e força de tendência
  - Gera sinais técnicos

- **src/pattern_detector.py**:
  - Detecta padrões gráficos
  - Head & Shoulders, Double Top/Bottom
  - Triângulos e suporte/resistência

### Gestão de Risco

- **src/risk_management.py**:
  - Valida trades antes da execução
  - Calcula position sizing
  - Define stop-loss e take-profit dinâmicos

- **src/order_manager.py**:
  - Executa ordens na exchange
  - Monitora posições abertas
  - Fecha posições quando necessário

### Comunicação

- **src/telegram_notifier.py**:
  - Envia notificações via Telegram
  - Alertas de trades, erros e status

### Backtesting

- **src/backtester.py**:
  - Sistema de backtesting completo
  - Simula trading com dados históricos
  - Gera relatórios de performance

### Utilitários

- **start.sh**: Script bash para iniciar o bot (Linux/macOS)
- **run.py**: Launcher Python multiplataforma
- **check_setup.py**: Verifica se tudo está configurado corretamente

### Documentação

- **README.md**: Visão geral, características, instalação básica
- **INSTALL.md**: Guia detalhado de instalação passo a passo
- **USAGE.md**: Guia de uso, configurações, melhores práticas
- **PROJECT_STRUCTURE.md**: Este arquivo

## 🔄 Fluxo de Execução

```
1. runner.py
   ↓
2. Carrega config.json
   ↓
3. Inicializa TradingBot
   ↓
4. TradingBot inicializa componentes:
   - Exchange (Bybit)
   - Strategy
   - RiskManager
   - OrderManager
   - TelegramNotifier
   - Backtester
   ↓
5. Agenda tarefas periódicas:
   - Análise de mercado (5 min)
   - Monitoramento de posições (1 min)
   - Update de status (1 hora)
   - Cleanup diário
   ↓
6. Loop principal:
   - Aguarda eventos
   - Processa sinais
   - Executa trades
   - Monitora posições
```

## 🔌 Dependências Externas

### Bibliotecas Python

- **ccxt**: Interface unificada para exchanges
- **pandas**: Manipulação de dados
- **numpy**: Cálculos numéricos
- **ta**: Biblioteca de análise técnica
- **scipy**: Análise científica (padrões)
- **python-telegram-bot**: Bot do Telegram
- **APScheduler**: Agendamento de tarefas
- **requests**: Requisições HTTP
- **aiohttp**: HTTP assíncrono

### APIs Externas

- **Bybit API**: Para trading e dados de mercado
- **Telegram Bot API**: Para notificações (opcional)

## 📊 Arquitetura

```
┌─────────────────────────────────────────────┐
│           Trading Bot (Main)                │
└─────────────────┬───────────────────────────┘
                  │
        ┌─────────┴──────────┐
        │                    │
┌───────▼───────┐    ┌──────▼──────┐
│   Exchange    │    │   Strategy  │
│   (Bybit)     │    │             │
└───────┬───────┘    └──────┬──────┘
        │                   │
        │            ┌──────▼──────────┐
        │            │  Technical      │
        │            │  Indicators     │
        │            └──────┬──────────┘
        │                   │
        │            ┌──────▼──────────┐
        │            │  Pattern        │
        │            │  Detector       │
        │            └─────────────────┘
        │
┌───────▼───────────────────┐
│    Order Manager          │
└───────┬───────────────────┘
        │
┌───────▼───────────────────┐
│    Risk Manager           │
└───────────────────────────┘

        ┌───────────────────┐
        │   Telegram        │
        │   Notifier        │
        └───────────────────┘
```

## 🔐 Segurança

### Arquivos Sensíveis (.gitignore)

- `config/config.json` - Contém API keys
- `*.log` - Logs podem conter informações sensíveis
- `venv/` - Ambiente virtual

### Boas Práticas

1. Nunca commite `config/config.json`
2. Use `config.example.json` como template
3. API keys devem ter permissões mínimas
4. Sempre teste com testnet primeiro

## 🧪 Testing

### Manual Testing

```bash
# Verificar setup
python check_setup.py

# Testar em paper trading
# (configurar paper_trading: true)
python run.py
```

### Syntax Check

```bash
python -m py_compile src/*.py
```

## 📈 Escalabilidade

### Adicionar Novos Indicadores

1. Adicione método em `technical_indicators.py`
2. Atualize `calculate_all_indicators()`
3. Use no `strategy.py`

### Adicionar Novos Padrões

1. Adicione método em `pattern_detector.py`
2. Atualize `run_detection()`
3. Integre na estratégia

### Adicionar Nova Exchange

1. Crie nova classe similar a `BybitExchange`
2. Implemente mesma interface
3. Configure no `config.json`

## 🔧 Manutenção

### Logs

Logs são escritos em:
- STDOUT (console)
- Podem ser redirecionados: `python run.py > bot.log 2>&1`

### Updates

1. Backup da configuração
2. Pull das mudanças
3. Atualizar dependências: `pip install -r requirements.txt`
4. Testar antes de produção

---

**Criado**: 2025-10-07  
**Versão**: 1.0.0
