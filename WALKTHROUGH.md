# Walkthrough: Binance Futures Testnet Trading Bot

## What Was Built

A complete Python CLI trading bot that places **Market**, **Limit**, and **Stop-Limit** orders on Binance Futures Testnet.

### Files Created

| File | Purpose |
|------|---------|
| [requirements.txt](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/requirements.txt) | Dependencies: python-binance, click, python-dotenv |
| [.env.example](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/.env.example) | API key template |
| [bot/logging_config.py](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/bot/logging_config.py) | Dual logging: console (INFO) + rotating file (DEBUG) |
| [bot/validators.py](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/bot/validators.py) | Input validation for all order parameters |
| [bot/client.py](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/bot/client.py) | Thin wrapper around python-binance with testnet config |
| [bot/orders.py](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/bot/orders.py) | Orchestrates validation → API call → formatted output |
| [cli.py](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/cli.py) | Click CLI with direct args + interactive mode |
| [README.md](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/README.md) | Setup, usage, and documentation |
| [.gitignore](file:///Users/vishvas/Computer%20Science/Agentic%20Dev/Binance%20Bot/.gitignore) | Excludes .env, logs, venv, caches |

### Bonus Features
- **Stop-Limit orders** — maps to Binance STOP type with stopPrice + timeInForce
- **Interactive mode** (`-i` flag) — guided prompts with click.Choice validation

## Verification Results

| Test | Result |
|------|--------|
| All module imports | ✅ Pass |
| `cli.py --help` | ✅ Renders correctly |
| `place-order --help` | ✅ Shows all options with examples |
| Missing price for LIMIT | ✅ `"Price is required for LIMIT orders"` |
| Missing required args | ✅ `"Missing required options: --type, --quantity"` |
| Dependencies install | ✅ All packages resolve |

## Remaining

Live order testing requires Binance Futures Testnet API keys in `.env`. Once configured, run:

```bash
# Market order
python cli.py place-order -s BTCUSDT --side BUY --type MARKET -q 0.001

# Limit order
python cli.py place-order -s BTCUSDT --side SELL --type LIMIT -q 0.001 -p 100000

# Logs will appear in logs/trading_bot.log
```
