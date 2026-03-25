# Binance Futures Testnet Trading Bot 🤖

A Python CLI application that places **Market**, **Limit**, and **Stop-Limit** orders on the Binance Futures Testnet (USDT-M) with structured logging, input validation, and clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py           # Package init
    client.py             # Binance testnet client wrapper
    orders.py             # Order placement & formatting logic
    validators.py         # Input validation (symbol, side, type, qty, price)
    logging_config.py     # Dual-handler logging (console + rotating file)
  cli.py                  # CLI entry point (Click)
  requirements.txt
  .env.example            # API key template
  .gitignore
  logs/                   # Auto-created; contains trading_bot.log
```

## Setup

### 1. Prerequisites

- Python 3.9+
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 2. Install

```bash
# Clone the repo & enter the directory
git clone <repo-url> && cd trading_bot

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Keys

```bash
cp .env.example .env
```

Edit `.env` and paste your testnet API key and secret:

```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

## Usage

### Direct CLI Arguments

```bash
# Market buy
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit sell
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000

# Stop-Limit sell (bonus)
python cli.py place-order --symbol BTCUSDT --side SELL --type STOP_LIMIT \
  --quantity 0.001 --price 99000 --stop-price 99500
```

### Interactive Mode (Bonus)

```bash
python cli.py place-order --interactive
# or
python cli.py place-order -i
```

You will be guided through each field with validated prompts and sensible defaults.

### Help

```bash
python cli.py --help
python cli.py place-order --help
```

## Output Example

The bot prints a formatted order summary before submission and a response summary after:

```
┌─────────────────────────────────────────┐
│          ORDER REQUEST SUMMARY           │
├─────────────────────────────────────────┤
│  Symbol                          BTCUSDT │
│  Side                                BUY │
│  Type                             MARKET │
│  Quantity                          0.001 │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│          ORDER RESPONSE DETAILS          │
├─────────────────────────────────────────┤
│  Order ID                     123456789 │
│  Status                          FILLED │
│  Executed Qty                     0.001 │
│  Avg Price                    87200.500 │
└─────────────────────────────────────────┘

✅ Order placed successfully!
```

## Logging

All API requests, responses, and errors are logged to **`logs/trading_bot.log`** with rotation (5 MB max, 3 backups).

Log format:
```
2026-03-25 10:30:00 | INFO     | trading_bot.client   | Order placed — orderId=123 status=FILLED
```

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing/invalid input | `ValueError` with descriptive message, exit code 1 |
| Missing API keys | `EnvironmentError` with setup instructions |
| Binance API error | Logged + printed with error code and message |
| Network failure | `ConnectionError` caught, logged and displayed |

## Assumptions

1. All orders target the **Binance Futures Testnet** at `https://testnet.binancefuture.com`.
2. The `python-binance` library is used for API communication.
3. Stop-Limit orders use the Binance API type `STOP` with `timeInForce=GTC`.
4. Quantities and prices are passed as-is; the bot does not enforce exchange-specific precision (the API will reject invalid precision).
5. The `.env` file must be in the project root directory.

## Requirements

See [`requirements.txt`](requirements.txt):
- `python-binance>=1.0.19`
- `click>=8.1.0`
- `python-dotenv>=1.0.0`
