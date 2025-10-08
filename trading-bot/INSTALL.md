# Guia de Instalação - Bybit Trading Bot

## 📋 Requisitos do Sistema

- **Python**: 3.8 ou superior
- **Sistema Operacional**: Windows, Linux, ou macOS
- **RAM**: Mínimo 2GB
- **Conexão com Internet**: Estável

## 🔧 Instalação Passo a Passo

### 1. Verificar Python

Primeiro, verifique se você tem Python instalado:

```bash
python --version
# ou
python3 --version
```

Se não tiver Python instalado:
- **Windows**: Baixe em [python.org](https://www.python.org/downloads/)
- **Linux**: `sudo apt-get install python3 python3-pip`
- **macOS**: `brew install python3`

### 2. Clonar ou Baixar o Projeto

```bash
# Se usando git
git clone <url-do-repositorio>
cd trading-bot

# Ou baixe o ZIP e extraia
```

### 3. Instalar Dependências

#### Opção A: Usando ambiente virtual (Recomendado)

**Linux/macOS:**
```bash
# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

**Windows:**
```cmd
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

#### Opção B: Instalação global

```bash
pip install -r requirements.txt
```

### 4. Configurar o Bot

#### 4.1 Copiar arquivo de configuração

```bash
# Linux/macOS
cp config/config.example.json config/config.json

# Windows
copy config\config.example.json config\config.json
```

#### 4.2 Obter API Keys da Bybit

1. Acesse [Bybit](https://www.bybit.com)
2. Faça login na sua conta
3. Vá para **API Management**
4. Crie uma nova API Key com permissões:
   - ✅ Contract Trading
   - ❌ Withdrawal (não marcar!)
   - ✅ Position Reading
   - ✅ Order Management

5. Copie a **API Key** e **Secret Key**

#### 4.3 Configurar API Keys

Edite o arquivo `config/config.json`:

```json
{
  "bybit": {
    "api_key": "COLE_SUA_API_KEY_AQUI",
    "api_secret": "COLE_SEU_API_SECRET_AQUI",
    "testnet": true
  },
  "trading": {
    "paper_trading": true,
    ...
  }
}
```

**IMPORTANTE:**
- Mantenha `"testnet": true` para usar a testnet
- Mantenha `"paper_trading": true` para simulação

### 5. Configurar Telegram (Opcional)

#### 5.1 Criar Bot no Telegram

1. Abra o Telegram
2. Procure por **@BotFather**
3. Envie `/newbot`
4. Siga as instruções
5. Copie o **token** fornecido

#### 5.2 Obter Chat ID

1. Procure por **@userinfobot** no Telegram
2. Envie `/start`
3. Copie seu **Chat ID**

#### 5.3 Configurar no config.json

```json
{
  "telegram": {
    "enabled": true,
    "bot_token": "SEU_BOT_TOKEN_AQUI",
    "chat_id": "SEU_CHAT_ID_AQUI"
  }
}
```

## 🚀 Executar o Bot

### Opção 1: Script de Inicialização (Linux/macOS)

```bash
chmod +x start.sh
./start.sh
```

### Opção 2: Launcher Python (Todos os sistemas)

```bash
python run.py
# ou
python3 run.py
```

### Opção 3: Direto

```bash
python src/runner.py
# ou
python3 src/runner.py
```

## 🧪 Testnet da Bybit

Para usar a testnet:

1. Acesse [Bybit Testnet](https://testnet.bybit.com)
2. Registre-se (conta separada da mainnet)
3. Gere API Keys na testnet
4. Configure `"testnet": true` no config.json

**Vantagens da Testnet:**
- ✅ Dinheiro virtual
- ✅ Ambiente seguro para testes
- ✅ Mesma interface da mainnet
- ✅ Sem risco financeiro

## ⚠️ Primeiro Uso - Checklist

Antes de usar o bot em produção:

- [ ] ✅ Testou com `"paper_trading": true`
- [ ] ✅ Testou na testnet (`"testnet": true`)
- [ ] ✅ Entende como a estratégia funciona
- [ ] ✅ Configurou corretamente os parâmetros de risco
- [ ] ✅ Testou por alguns dias antes de ir ao vivo
- [ ] ✅ API Key tem apenas permissões necessárias
- [ ] ✅ Não compartilhou suas API Keys
- [ ] ✅ Fez backup da configuração

## 🔍 Verificar Instalação

Execute este comando para verificar se tudo está ok:

```bash
python3 -c "import ccxt, pandas, ta, telegram; print('✅ Todas as dependências instaladas!')"
```

## 🐛 Problemas Comuns

### Erro: "No module named 'ccxt'"

**Solução:**
```bash
pip install ccxt
# ou
pip install -r requirements.txt
```

### Erro: "Permission denied"

**Solução (Linux/macOS):**
```bash
chmod +x start.sh run.py
```

### Erro: "Config file not found"

**Solução:**
```bash
cp config/config.example.json config/config.json
```

### Erro ao conectar com Bybit

**Soluções:**
- Verifique suas API Keys
- Confirme se `testnet` está correto
- Verifique sua conexão com internet
- Verifique se as API Keys têm permissões corretas

### Bot não executa trades

**Verificar:**
- `paper_trading` está configurado corretamente?
- Há sinais sendo gerados nos logs?
- Saldo disponível é suficiente?
- Parâmetros de risco estão muito restritivos?

## 📚 Próximos Passos

Após a instalação:

1. Leia o [README.md](README.md) para entender a estratégia
2. Ajuste os parâmetros em `config/config.json`
3. Execute em modo paper trading
4. Monitore os logs
5. Faça backtests com dados históricos
6. Quando confiante, teste na testnet
7. Apenas depois, considere usar com dinheiro real

## 💡 Dicas

- **Sempre** comece com valores pequenos
- Monitore o bot regularmente
- Mantenha logs dos resultados
- Ajuste parâmetros com base em dados
- Não use toda sua conta em um bot
- Tenha um plano de contingência

## 🆘 Suporte

Se tiver problemas:

1. Verifique os logs do bot
2. Consulte este guia de instalação
3. Leia o README.md
4. Verifique a documentação da Bybit
5. Abra uma issue no GitHub

---

**Lembre-se**: Trading envolve riscos. Use o bot com responsabilidade!