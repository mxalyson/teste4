# Bybit Trading Bot 🤖

Bot de trading automatizado para Bybit com análise técnica avançada, detecção de padrões e gestão de risco.

## 📋 Características

- ✅ Suporte para múltiplos símbolos e timeframes
- ✅ Análise técnica com indicadores (EMA, RSI, MACD, ATR)
- ✅ Detecção de padrões gráficos (Head & Shoulders, Double Top/Bottom, Triangles)
- ✅ Gestão de risco integrada
- ✅ Notificações via Telegram
- ✅ Modo paper trading para testes
- ✅ Backtesting completo
- ✅ WebSocket para dados em tempo real
- ✅ Suporte para testnet da Bybit

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Passos

1. **Clone o repositório**
```bash
git clone <seu-repositorio>
cd trading-bot
```

2. **Instale as dependências**
```bash
pip install -r requirements.txt
```

3. **Configure o bot**
```bash
# Copie o arquivo de configuração de exemplo
cp config/config.example.json config/config.json

# Edite o arquivo de configuração com suas credenciais
nano config/config.json
```

## ⚙️ Configuração

Edite o arquivo `config/config.json` com suas configurações:

```json
{
  "bybit": {
    "api_key": "SUA_API_KEY",
    "api_secret": "SEU_API_SECRET",
    "testnet": true
  },
  "trading": {
    "paper_trading": true,
    "symbols": ["BTC/USDT:USDT", "ETH/USDT:USDT"],
    "timeframes": ["15m", "1h", "4h"],
    "leverage": 10,
    "position_size_pct": 5,
    "max_open_trades_per_symbol": 1,
    "max_total_open_trades": 3,
    "default_tp_pct": 3,
    "default_sl_pct": 1.5
  }
}
```

### Parâmetros Principais

- **paper_trading**: `true` para simulação, `false` para trading real
- **testnet**: `true` para usar testnet da Bybit
- **symbols**: Lista de pares para negociar
- **timeframes**: Timeframes para análise
- **leverage**: Alavancagem (1-100x)
- **position_size_pct**: Percentual do saldo por posição
- **max_open_trades_per_symbol**: Máximo de trades por símbolo
- **max_total_open_trades**: Máximo de trades totais

## 🎯 Como Usar

### Iniciar o Bot

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Windows/Qualquer sistema:**
```bash
python src/runner.py
```

### Parar o Bot

Pressione `Ctrl+C` para parar o bot de forma segura.

## 📊 Estratégia de Trading

O bot utiliza uma estratégia multi-timeframe que combina:

### Indicadores Técnicos
- **EMAs (9, 21, 50)**: Para identificar tendências
- **RSI (14)**: Para condições de sobrecompra/sobrevenda
- **MACD**: Para sinais de momentum
- **ATR**: Para calcular stop-loss e take-profit dinâmicos
- **Volume**: Para confirmação de sinais

### Padrões Gráficos
- Head and Shoulders
- Double Top/Bottom
- Triângulos (Ascendente, Descendente, Simétrico)
- Suporte e Resistência

### Gestão de Risco
- Stop-loss e take-profit automáticos
- Cálculo de position size baseado em risco
- Risk/Reward mínimo de 1:2
- Limite de trades simultâneos

## 🔔 Notificações Telegram (Opcional)

1. Crie um bot no Telegram via [@BotFather](https://t.me/botfather)
2. Obtenha seu Chat ID
3. Configure no `config.json`:

```json
{
  "telegram": {
    "enabled": true,
    "bot_token": "SEU_BOT_TOKEN",
    "chat_id": "SEU_CHAT_ID"
  }
}
```

## 🧪 Backtesting

Para rodar backtests, você pode usar o módulo de backtesting integrado:

```python
from src.trading_bot import TradingBot
import json

with open('config/config.json') as f:
    config = json.load(f)

bot = TradingBot(config)

# Prepare seus dados históricos
historical_data = {
    'BTC/USDT:USDT': df_btc  # DataFrame com OHLCV
}

results = await bot.run_backtest(historical_data)
print(bot.backtester.generate_report())
```

## 📁 Estrutura do Projeto

```
trading-bot/
├── config/
│   ├── config.json          # Configuração principal
│   └── config.example.json  # Exemplo de configuração
├── src/
│   ├── __init__.py
│   ├── runner.py            # Ponto de entrada
│   ├── trading_bot.py       # Classe principal do bot
│   ├── exchange.py          # Interface com Bybit
│   ├── strategy.py          # Lógica de estratégia
│   ├── technical_indicators.py  # Indicadores técnicos
│   ├── pattern_detector.py     # Detecção de padrões
│   ├── risk_management.py      # Gestão de risco
│   ├── order_manager.py        # Gestão de ordens
│   ├── telegram_notifier.py    # Notificações
│   └── backtester.py           # Sistema de backtesting
├── requirements.txt         # Dependências
├── start.sh                # Script de inicialização
└── README.md               # Este arquivo
```

## ⚠️ Avisos Importantes

1. **SEMPRE comece com paper trading** (`"paper_trading": true`)
2. **Teste na testnet** primeiro (`"testnet": true`)
3. **Nunca invista mais do que pode perder**
4. **Monitore o bot regularmente**
5. **Mantenha suas API keys seguras**
6. **Use a gestão de risco adequada**

## 🔐 Segurança

- Nunca compartilhe suas API keys
- Use permissões de API restritas (apenas trading, sem saques)
- Mantenha o arquivo `config/config.json` fora do controle de versão
- Use autenticação de dois fatores na sua conta Bybit

## 📝 Logs

O bot gera logs detalhados com:
- Sinais de trading gerados
- Ordens executadas
- Erros e avisos
- Status das posições

## 🛠️ Troubleshooting

### Erro de conexão com Bybit
- Verifique suas API keys
- Confirme se está usando testnet/mainnet corretamente
- Verifique sua conexão com a internet

### Bot não executa trades
- Verifique se `paper_trading` está configurado corretamente
- Confirme que há sinais sendo gerados nos logs
- Verifique o saldo disponível

### Erro de imports
- Certifique-se de que todas as dependências estão instaladas
- Execute `pip install -r requirements.txt` novamente

## 📈 Performance

O bot é otimizado para:
- Análise de múltiplos timeframes em paralelo
- Execução rápida de ordens
- Monitoramento contínuo de posições
- Baixo uso de recursos

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:
- Reportar bugs
- Sugerir novas features
- Melhorar a documentação
- Submeter pull requests

## 📄 Licença

Este projeto é fornecido "como está" para fins educacionais. Use por sua conta e risco.

## 💬 Suporte

Para dúvidas e suporte:
- Abra uma issue no GitHub
- Consulte a documentação da Bybit API

---

**Disclaimer**: Trading de criptomoedas envolve riscos significativos. Este bot é fornecido apenas para fins educacionais. Os desenvolvedores não são responsáveis por perdas financeiras.