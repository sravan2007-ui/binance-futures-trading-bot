# Binance Futures Testnet Trading Bot (USDT-M)

A production-quality, lightweight Python command-line utility for submitting **MARKET** and **LIMIT** orders on the Binance Futures Testnet (USDT-M). Built with clean architecture, strict input validation, custom exceptions, and secure, credential-masking logging.

---

## ⚡ Features
- **Official Client Integration**: Uses the `python-binance` library.
- **Strict Parameter Validation**: Validates symbol patterns, order side, and specific pricing parameters (LIMIT requires price; MARKET explicitly rejects price).
- **Secure Logging**: Custom redacting log formatter to prevent API keys, secrets, or signatures from leaking into files.
- **Interactive Wizard Mode**: Automatically launches a guided terminal prompt if no command-line arguments are provided.
- **Dry-Run Mode**: Simulates trading operations locally with realistic API mock responses for local testing without credentials.
- **Rich Terminal UI**: Outputs beautifully formatted tables, color-coded summaries, and status updates using `rich`.

---

## 📁 Project Structure

```text
binance-futures-trading-bot/
│
├── bot/
│   ├── __init__.py          # Packages public interface exports
│   ├── client.py            # API Client wrapper around python-binance
│   ├── orders.py            # Orchestrator coordinating validation and API execution
│   ├── validators.py        # Strict input parameter validator
│   ├── exceptions.py        # Custom exceptions hierarchy (APIError, NetworkError, etc.)
│   ├── logging_config.py    # Structured logger with credentials redact formatter
│   └── config.py            # Environment configuration loading & validation
│
├── logs/
│   ├── limit_order.log      # Logging output from limit order placement
│   ├── market_order.log     # Logging output from market order placement
│   └── trading_bot.log      # Active rolling application log
│
├── tests/
│   └── test_validators.py   # Test suite verifying validator edge cases
│
├── cli.py                   # Main entry point (argparse + Interactive Rich Prompt)
├── README.md                # Comprehensive documentation
├── requirements.txt         # Project dependencies
├── .env.example             # Template file for API credentials
└── .gitignore               # Ignored local files (e.g. .env, logs/)
```

---

## 🏛 Architecture & Design Decisions

This project strictly adheres to **Separation of Concerns** to remain modular, testable, and maintainable:

1. **CLI Layer (`cli.py`)**: Uses Python's standard `argparse` to parse flags. If none are provided, it dynamically launches an interactive prompts wizard powered by `rich.prompt`. It displays beautiful tables and result panels to separate CLI interaction from core trading logic.
2. **Orchestration Layer (`bot/orders.py`)**: Coordinates execution. It loads configuration parameters, routes arguments to the validation layer, manages dry-run mock states, and handles communication with the API client.
3. **API Client Layer (`bot/client.py`)**: Wraps `python-binance` connections, maps external library errors (`BinanceAPIException` and `BinanceRequestException`) into the bot's custom exception classes (`APIError` and `NetworkError`), and targets the testnet endpoints.
4. **Validation Layer (`bot/validators.py`)**: Operates as a stateless firewall. It normalizes inputs (e.g., lowercase to uppercase) and enforces contract specifications (e.g., LIMIT orders must specify a price, MARKET orders must not).
5. **Config Layer (`bot/config.py`)**: Loads environment parameters via `python-dotenv`. It checks that credentials exist in live testnet mode, preventing runtime failures.
6. **Logging Layer (`bot/logging_config.py`)**: Directs logging output to `logs/trading_bot.log`. A custom regex-based `RedactingFormatter` sanitizes variables (like API Keys, secrets, and raw request signatures) before writing to disk.

---

## 🛠 Setup & Installation

### 1. Prerequisites
- **Python 3.8 to 3.13**
- Git (optional)

### 2. Clone and Prepare Environment
```bash
# Clone the repository (or extract the zip package)
git clone https://github.com/sravan2007-ui/binance-futures-trading-bot.git
cd binance-futures-trading-bot

# Set up virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Configuration

Create a `.env` file in the root directory. You can copy the template `.env.example`:

```bash
cp .env.example .env
```

Edit the `.env` file with your credentials:
```env
# Binance Futures Testnet API Credentials
BINANCE_API_KEY=your_actual_binance_testnet_api_key
BINANCE_API_SECRET=your_actual_binance_testnet_api_secret

# Toggle Live Testnet (True) vs Mock Local Dry-Run (False)
BINANCE_LIVE_MODE=True
```

> [!NOTE]
> If `BINANCE_LIVE_MODE` is set to `False` (or API credentials are not found), the bot runs in **Dry-Run (Mock)** mode, allowing you to test validation and CLI formatting without hitting the real API servers.

---

## 🌐 Binance Testnet Setup Guide

To obtain API credentials for the Binance Futures Testnet:
1. Navigate to the [Binance Futures Testnet](https://testnet.binancefuture.com) website.
2. Log in using your Binance account (or register a testnet-specific account).
3. In the dashboard, locate the **API Key** tab under your account options.
4. Click **Generate API Key** and write down the generated **API Key** and **Secret Key**.
5. Fund your test account (typically done automatically upon account creation or via the testnet faucet in the UI).
6. Insert these keys in your `.env` file.

---

## 🚀 How to Run Examples

### 1. Run Unit Tests
Run the validator validation suite to confirm the integrity of the parsing rules:
```bash
python3 -m unittest tests/test_validators.py
```

### 2. Market Order Examples
Submit a Market BUY order:
```bash
# Live Testnet Execution (requires keys in .env)
python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002

# Dry-Run Local Mock Execution
python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002 --dry-run
```

### 3. Limit Order Examples
Submit a Limit SELL order:
```bash
# Live Testnet Execution (requires keys in .env)
python3 cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98500.0

# Dry-Run Local Mock Execution
python3 cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98500.0 --dry-run
```

### 4. Validation Failure Examples
Ensure that invalid combinations are blocked prior to request dispatching:

```bash
# LIMIT order missing price (Fails validation)
python3 cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --dry-run

# MARKET order specifying price (Fails validation)
python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --price 95000.0 --dry-run
```

### 5. Interactive Mode
Run the bot without arguments to enter the guided interactive menu:
```bash
python3 cli.py
# OR force interactive mode via:
python3 cli.py -i
```

---

## 📊 Example Console Outputs

### Successful Market Order (Dry-Run Output)
```text
Submitting BUY MARKET order for 0.005 BTCUSDT...

╭──────────────────────── ✔ Order Placed Successfully ─────────────────────────╮
│  Order ID:             5372700209                                            │
│  Status:               FILLED                                                │
│  Symbol:               BTCUSDT                                               │
│  Side:                 BUY                                                   │
│  Type:                 MARKET                                                │
│  Executed Qty / Orig:  0.0050 / 0.0050                                       │
│  Avg Fill Price:       95600.5000 USDT                                       │
│  Update Time:          2026-06-11 20:13:11.748                               │
│  Client Order ID:      mock_cli_1781188991748                                │
╰──────────────── Order simulated successfully (DRY-RUN mode) ─────────────────╯
```

### Failed Order (Price Specified for Market Order)
```text
╭────────────────────────────── ❌ Order Failed ───────────────────────────────╮
│  Error Category:  ValidationError                                            │
│  Error Details:   MARKET orders must not specify a price.                    │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

## 📝 Logging Explanation

Logs are stored in the `logs/` directory.

- **`logs/trading_bot.log`**: Standard active log file tracking all operations sequentially.
- **`logs/market_order.log`**: Example log output generated during a clean MARKET order transaction.
- **`logs/limit_order.log`**: Example log output generated during a clean LIMIT order transaction.

### Credential Masking in Logging
Our custom logger formatter overrides log writing to redact keys, secrets, or signature parameters dynamically:
```text
2026-06-11 20:14:00 [INFO] bot.orders - Processing order request: symbol=BTCUSDT, side=BUY, type=LIMIT, quantity=0.005, price=95000.0, live_mode=False
2026-06-11 20:14:00 [INFO] bot.orders - Input validation succeeded: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'LIMIT', 'quantity': 0.005, 'price': 95000.0}
2026-06-11 20:14:00 [INFO] bot.orders - Executing order in DRY-RUN mode. Mocking REST response.
```
If executing live, any query params or HTTP headers representation containing `X-MBX-APIKEY: [API_KEY_REDACTED]` or `signature=[SIGNATURE_REDACTED]` are scrubbed automatically.

---

## 💡 Core Assumptions
1. **Trading Pair Availability**: The bot assumes USDT-M pairs (like BTCUSDT, ETHUSDT) are traded. It validates character lengths and patterns, but depends on the exchange's symbol catalog for live execution.
2. **Leverage & Collateral**: Account leverage settings and margin settings are assumed to be configured beforehand in the Binance Futures Testnet user interface.
3. **Quantity Filters**: Order sizes must align with the exchange's minimum filters (e.g. `minQty` and `stepSize` of the target symbol). Any violation results in an `APIError` thrown by the Binance servers.

---

## 🔮 Future Improvements
If expanding this prototype for a production desk:
1. **Pre-Execution Filter Inspection**: Call `/fapi/v1/exchangeInfo` on initialization to cache precision, minimum notional size, and step size filters for each symbol. Enforce these locally to block invalid quantities and prices *before* calling Binance APIs.
2. **WebSocket Balance Tracking**: Implement a background thread listening to user data streams (`UserDataStream`) to update available free margin in real-time.
3. **Robust Retry Back-off**: Add a tenacity-based retry decorator for client calls targeting transient HTTP status codes (e.g., 502/504 gateways or rate limits 429).
