# 🤖 Binance Futures Testnet Trading Bot

A production-quality Python CLI application for placing **MARKET** and **LIMIT** orders on the [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com). Built with clean architecture, structured logging, full input validation, and clear error handling.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Binance Futures Testnet Setup](#binance-futures-testnet-setup)
4. [Environment Variable Setup](#environment-variable-setup)
5. [Installation](#installation)
6. [Usage Examples](#usage-examples)
7. [Project Structure](#project-structure)
8. [Logging](#logging)
9. [Error Handling](#error-handling)
10. [Assumptions](#assumptions)

---

## Project Overview

This bot connects to the Binance Futures **Testnet** — a risk-free sandbox environment — to place futures orders programmatically via the REST API.

**Features:**

- Place `MARKET` and `LIMIT` orders
- Support `BUY` and `SELL` sides
- Full CLI argument parsing via `argparse`
- Input validation with clear error messages
- Structured file logging with timestamps
- Typed, modular codebase following PEP 8

---

## Prerequisites

| Requirement             | Version |
| ----------------------- | ------- |
| Python                  | 3.9+    |
| pip                     | Latest  |
| Binance Testnet Account | —       |

---

## Binance Futures Testnet Setup

### 1. Create a Testnet Account

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Log In with GitHub"** — a GitHub account is required.
3. Authorise the application when prompted.
4. You will be automatically logged in with a funded testnet account.

### 2. Generate API Keys

1. Once logged in, click your profile icon → **"API Key"**
2. Click **"Generate Key"**
3. Copy and save both:
   - `API Key` → this is your `BINANCE_API_KEY`
   - `Secret Key` → this is your `BINANCE_API_SECRET`

> ⚠️ **Important:** The Secret Key is shown only once. Save it immediately.

---

## Environment Variable Setup

The bot reads credentials from environment variables — never hard-code secrets.

### Linux / macOS

```bash
export BINANCE_API_KEY="your_testnet_api_key_here"
export BINANCE_API_SECRET="your_testnet_secret_key_here"
```

Add these lines to your `~/.bashrc` or `~/.zshrc` for persistence.

### Windows (PowerShell)

```powershell
$env:BINANCE_API_KEY = "your_testnet_api_key_here"
$env:BINANCE_API_SECRET = "your_testnet_secret_key_here"
```

### Using a `.env` file (optional)

Create a `.env` file in the project root:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_secret_key_here
```

Then load it before running:

```bash
export $(cat .env | xargs)
```

> ⚠️ Never commit `.env` files to version control. Add `.env` to `.gitignore`.

---

## Installation

```bash
# 1. Clone or download the project
git clone https://github.com/Abhijit1102/binance-futures-trading-bot.git
cd binance-futures-trading-bot

# 2. (Recommended) Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage Examples

All commands are run from the `trading_bot/` root directory.

### Place a MARKET BUY order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01
```

**Expected output:**

```
ORDER REQUEST
----------------------------------------
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.01

ORDER RESPONSE
----------------------------------------
  Order ID          : 3847291023
  Status            : FILLED
  Executed Quantity : 0.01
  Average Price     : 94215.30

  Result : ✅ SUCCESS
```

---

### Place a LIMIT SELL order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.01 \
  --price 99000
```

**Expected output:**

```
ORDER REQUEST
----------------------------------------
  Symbol   : BTCUSDT
  Side     : SELL
  Type     : LIMIT
  Quantity : 0.01
  Price    : 99000.0

ORDER RESPONSE
----------------------------------------
  Order ID          : 3847291099
  Status            : NEW
  Executed Quantity : 0
  Average Price     : 0

  Result : ✅ SUCCESS
```

---

### Validation error (missing price for LIMIT)

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01
```

```
  ❌ Validation Error: Price is required for LIMIT orders.
```

---

### All available CLI arguments

```
usage: trading_bot [-h] --symbol SYMBOL --side SIDE --type TYPE
                   --quantity QTY [--price PRICE]

options:
  --symbol  SYMBOL   Trading pair symbol, e.g. BTCUSDT
  --side    SIDE     Order side: BUY or SELL
  --type    TYPE     Order type: MARKET or LIMIT
  --quantity QTY     Order quantity (e.g. 0.01)
  --price   PRICE    Limit price — required for LIMIT orders
```

---

## Project Structure

```
binance-futures-trading-bot/
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # Binance REST API wrapper (auth, signing, HTTP)
│   ├── orders.py            # Order placement functions + OrderResult dataclass
│   ├── validators.py        # CLI input validation
│   └── logging_config.py    # Structured logging setup (file + console)
├── logs/
│   └── trading_bot.log      # Auto-created on first run
├── cli.py                   # CLI entrypoint (argparse + orchestration)
├── requirements.txt
└── README.md
```

### Module responsibilities

| Module              | Responsibility                                                               |
| ------------------- | ---------------------------------------------------------------------------- |
| `client.py`         | HMAC-SHA256 signing, HTTP session with retry, error normalisation            |
| `orders.py`         | `place_market_order()`, `place_limit_order()`, `OrderResult` dataclass       |
| `validators.py`     | Validate symbol, side, type, quantity, price — raise `ValueError` on failure |
| `logging_config.py` | Rotating file handler (5 MB, 3 backups) + console handler                    |
| `cli.py`            | Argument parsing, validation orchestration, formatted output, exit codes     |

---

## Logging

All activity is logged to `logs/trading_bot.log` with the format:

```
2025-01-15 14:23:01 | INFO     | bot.orders | Placing MARKET order | symbol=BTCUSDT side=BUY quantity=0.01
2025-01-15 14:23:02 | INFO     | bot.client | POST /fapi/v1/order | params={...}
2025-01-15 14:23:02 | DEBUG    | bot.client | HTTP 200 → status=200 body={...}
2025-01-15 14:23:02 | INFO     | bot.orders | Order placed successfully | response={...}
```

Log rotation: 5 MB max per file, 3 backup files retained.

---

## Error Handling

| Error type                                    | Behaviour                                         |
| --------------------------------------------- | ------------------------------------------------- |
| Invalid CLI arguments                         | Validation error message printed; exit code 1     |
| Missing API credentials                       | Configuration error message printed; exit code 1  |
| Binance API error (e.g. -1121 invalid symbol) | Error message printed; exit code 1                |
| Network timeout / connection failure          | Network error message printed; exit code 1        |
| HTTP 429 / 5xx (server error)                 | Automatic retry (up to 3 times with backoff)      |
| Unexpected exception                          | Logged with full traceback; error message printed |

---

## Assumptions

1. **Testnet only.** The `TESTNET_BASE_URL` is hard-coded to `https://testnet.binancefuture.com`. To target mainnet, update `client.py` and exercise extreme caution.

2. **USDT-M Futures endpoint.** Uses `/fapi/v1/order` — the USDT-Margined Futures API. COIN-M (DAPI) is not supported.

3. **`timeInForce` defaults to GTC.** LIMIT orders use _Good Till Cancelled_. Expose `--tif` flag to override if needed.

4. **No leverage or margin management.** This bot only submits orders. Leverage, position mode, and margin type must be configured separately on the Testnet web UI or via additional API calls.

5. **Quantity precision.** The bot passes quantity and price as provided. Binance enforces per-symbol `LOT_SIZE` and `PRICE_FILTER` constraints; if your values violate them you will receive an API error.

6. **No order management.** Cancellation, amendment, and status polling are out of scope for this implementation.

7. **Python standard library logging** is used; no third-party logging libraries (e.g. `loguru`) are required.
