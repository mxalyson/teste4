# Guia de Uso - Bybit Trading Bot

## 🚀 Início Rápido

### 1. Executar o Bot

```bash
# Método 1: Script shell (Linux/macOS)
./start.sh

# Método 2: Python launcher (todos os sistemas)
python run.py

# Método 3: Direto
python src/runner.py
```

### 2. Parar o Bot

Pressione `Ctrl+C` para parar o bot de forma segura.

## 📊 Entendendo a Saída

### Logs Principais

```
2025-10-07 10:30:00 - INFO - Trading bot initialized successfully
2025-10-07 10:30:00 - INFO - Trading bot is running. Press Ctrl+C to stop.
2025-10-07 10:35:00 - INFO - Starting market analysis...
2025-10-07 10:35:15 - INFO - Signal for BTC/USDT:USDT 1h: buy (confidence: 75.5%)
```

### Tipos de Mensagens

- **INFO**: Operações normais
- **WARNING**: Avisos que não impedem execução
- **ERROR**: Erros que podem afetar funcionalidade

## 🎯 Estratégia de Trading

### Como Funciona

1. **Análise Multi-Timeframe**
   - O bot analisa cada símbolo em múltiplos timeframes (15m, 1h, 4h)
   - Procura consenso entre timeframes para maior confiança

2. **Geração de Sinais**
   - Indicadores técnicos (EMA, RSI, MACD)
   - Padrões gráficos (H&S, Double Top/Bottom, Triangles)
   - Volume e força da tendência

3. **Validação de Risco**
   - Verifica limites de posição
   - Calcula risco/recompensa
   - Confirma saldo disponível

4. **Execução**
   - Envia ordem à exchange
   - Define stop-loss e take-profit
   - Monitora posição

### Parâmetros de Confiança

- **0% - 60%**: Sinal fraco - Não executa
- **60% - 70%**: Sinal moderado - Executa com cautela
- **70% - 85%**: Sinal forte - Executa
- **85% - 100%**: Sinal muito forte - Executa com maior posição

## ⚙️ Configurações Principais

### Modo de Operação

```json
{
  "trading": {
    "paper_trading": true,    // true = simulação, false = real
    "max_open_trades_per_symbol": 1,
    "max_total_open_trades": 3
  },
  "bybit": {
    "testnet": true           // true = testnet, false = mainnet
  }
}
```

### Gestão de Risco

```json
{
  "trading": {
    "position_size_pct": 5,   // 5% do saldo por trade
    "default_tp_pct": 3,      // 3% de take profit
    "default_sl_pct": 1.5,    // 1.5% de stop loss
    "leverage": 10            // Alavancagem 10x
  }
}
```

### Indicadores

```json
{
  "strategy": {
    "ema_fast": 9,            // EMA rápida
    "ema_medium": 21,         // EMA média
    "ema_slow": 50,           // EMA lenta
    "rsi_period": 14,         // Período do RSI
    "rsi_overbought": 70,     // RSI sobrecomprado
    "rsi_oversold": 30        // RSI sobrevendido
  }
}
```

## 📈 Monitoramento

### Verificar Status

O bot envia atualizações a cada hora via logs:

```
📈 BOT STATUS
Balance: $10000.00
Active Trades: 2
Total PnL: $150.00
```

### Notificações Telegram

Se configurado, você receberá:

- 🚀 **Trades abertos**: Quando uma posição é aberta
- 📊 **Trades fechados**: Quando uma posição é fechada
- 📈 **Status**: Atualizações horárias
- ❌ **Erros**: Quando algo dá errado

## 🔧 Ajustes Recomendados

### Para Trading Conservador

```json
{
  "trading": {
    "position_size_pct": 2,
    "max_open_trades_per_symbol": 1,
    "max_total_open_trades": 2,
    "default_tp_pct": 2,
    "default_sl_pct": 1
  }
}
```

### Para Trading Agressivo

```json
{
  "trading": {
    "position_size_pct": 10,
    "max_open_trades_per_symbol": 2,
    "max_total_open_trades": 5,
    "default_tp_pct": 5,
    "default_sl_pct": 2
  }
}
```

## 🧪 Testando a Estratégia

### 1. Paper Trading

Sempre comece com paper trading:

```json
{
  "trading": {
    "paper_trading": true
  }
}
```

Execute por alguns dias e observe:
- Quantos sinais são gerados?
- Qual a taxa de acerto?
- Como funciona em diferentes condições de mercado?

### 2. Testnet

Depois de confiar na estratégia em paper trading:

```json
{
  "bybit": {
    "testnet": true
  },
  "trading": {
    "paper_trading": false
  }
}
```

Use dinheiro virtual da testnet para testar execução real.

### 3. Produção (Apenas quando confiante!)

```json
{
  "bybit": {
    "testnet": false
  },
  "trading": {
    "paper_trading": false
  }
}
```

**Comece com valores PEQUENOS!**

## 📊 Símbolos Suportados

O bot funciona com qualquer par perpétuo da Bybit:

```json
{
  "trading": {
    "symbols": [
      "BTC/USDT:USDT",
      "ETH/USDT:USDT",
      "SOL/USDT:USDT",
      "MATIC/USDT:USDT",
      "AVAX/USDT:USDT"
    ]
  }
}
```

**Nota**: Mais símbolos = mais análise = mais recursos necessários

## ⏰ Timeframes

Timeframes suportados:

- `1m` - 1 minuto
- `5m` - 5 minutos
- `15m` - 15 minutos
- `1h` - 1 hora
- `2h` - 2 horas
- `4h` - 4 horas
- `1d` - 1 dia

**Recomendado**: Use pelo menos 2-3 timeframes para melhor consenso.

## 🔍 Análise de Performance

### Métricas Importantes

O bot rastreia:

- **Win Rate**: Taxa de trades vencedores
- **Profit Factor**: Razão lucro/prejuízo
- **Max Drawdown**: Maior perda desde o pico
- **Average Trade**: Lucro médio por trade

### Ver Estatísticas

As estatísticas são logadas:
- A cada trade fechado
- Na atualização de status (a cada hora)
- No relatório de backtest

## ⚠️ Situações Comuns

### "No data for BTC/USDT 15m"

**Causa**: Exchange não retornou dados

**Solução**: Normal, o bot tentará novamente na próxima análise

### "Trade not executed: Confidence too low"

**Causa**: Sinal abaixo do limite de 60%

**Solução**: Normal, o bot é seletivo

### "Insufficient balance"

**Causa**: Saldo insuficiente para o trade

**Solução**: 
- Reduza `position_size_pct`
- Deposite mais fundos
- Reduza número de símbolos

### "Max trades reached"

**Causa**: Limite de trades simultâneos atingido

**Solução**: Normal, o bot aguardará um trade fechar

## 🎓 Melhores Práticas

1. **Sempre teste antes de usar dinheiro real**
   - Paper trading por 1-2 semanas
   - Testnet por mais 1-2 semanas
   - Depois considere produção

2. **Comece pequeno**
   - Use apenas 1-5% do seu capital
   - Aumente gradualmente se funcionar

3. **Monitore regularmente**
   - Verifique logs diariamente
   - Analise performance semanalmente
   - Ajuste parâmetros mensalmente

4. **Gestão de risco**
   - Nunca use 100% do capital
   - Mantenha stop-loss sempre
   - Diversifique símbolos

5. **Seja paciente**
   - Nem sempre haverá sinais
   - É normal ficar dias sem trades
   - Qualidade > Quantidade

## 🛑 Quando Parar o Bot

Pare o bot se:
- Drawdown > 20% do capital
- Série de 5+ trades perdedores
- Mudança drástica nas condições de mercado
- Manutenção da exchange
- Problemas técnicos persistentes

## 💡 Dicas Avançadas

### Otimizar para Mercado em Alta

```json
{
  "strategy": {
    "ema_fast": 8,
    "ema_medium": 21,
    "ema_slow": 55,
    "rsi_oversold": 35
  }
}
```

### Otimizar para Mercado em Baixa

```json
{
  "strategy": {
    "ema_fast": 9,
    "ema_medium": 21,
    "ema_slow": 50,
    "rsi_overbought": 65
  }
}
```

### Otimizar para Volatilidade

```json
{
  "trading": {
    "default_tp_pct": 5,
    "default_sl_pct": 2.5
  }
}
```

## 📞 Suporte

- Verifique os logs para erros específicos
- Consulte INSTALL.md para problemas de instalação
- Leia README.md para visão geral
- Abra issue no GitHub para bugs

---

**Lembre-se**: O trading automatizado não garante lucros. Use sempre com responsabilidade e apenas com dinheiro que pode perder.