# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application that places **MARKET** and
**LIMIT** orders on **Binance Futures Testnet (USDT-M)**, with input
validation, structured logging, and clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper (pinned to futures testnet)
    orders.py          # Order placement logic
    validators.py       # Input validation
    logging_config.py   # Logging setup (console + rotating file)
    cli.py               # CLI entry point (argparse)
  logs/
    bot.log              # Generated at runtime — API requests/responses/errors
  run.py                 # Convenience runner: python run.py ...
  README.md
  requirements.txt
```

## Setup

1. **Register for Binance Futures Testnet** and generate API credentials:
   https://testnet.binancefuture.com

2. **Install dependencies** (Python 3.8+):
   ```bash
   pip install -r requirements.txt
   ```

3. **Provide your API credentials** — either as environment variables:
   ```bash
   export BINANCE_API_KEY="your_testnet_api_key"
   export BINANCE_API_SECRET="your_testnet_api_secret"
   ```
   or pass them directly via `--api-key` / `--api-secret` flags (see below).

## Usage

Run via the module:
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

or via the convenience script:
```bash
python run.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### CLI Arguments

| Flag            | Required          | Description                              |
|-----------------|-------------------|-------------------------------------------|
| `--symbol`      | Yes               | Trading pair, e.g. `BTCUSDT`              |
| `--side`        | Yes               | `BUY` or `SELL`                           |
| `--type`        | Yes               | `MARKET` or `LIMIT`                       |
| `--quantity`    | Yes               | Order quantity (positive number)          |
| `--price`       | Only for LIMIT    | Order price (positive number)             |
| `--api-key`     | No                | Overrides `BINANCE_API_KEY` env var       |
| `--api-secret`  | No                | Overrides `BINANCE_API_SECRET` env var    |

### Example Output

```
Order Request Summary
----------------------
      symbol: BTCUSDT
        side: BUY
        type: MARKET
    quantity: 0.01

Order Response Details
-----------------------
       orderId: 123456789
        symbol: BTCUSDT
        status: FILLED
          side: BUY
          type: MARKET
   executedQty: 0.01
      avgPrice: 60123.40

[SUCCESS] Order placed successfully.
```

## Logging

Every order request, response, and error is logged to `logs/bot.log`
(rotating at 2MB, 5 backups kept) as well as to the console. The file
captures full DEBUG-level detail; the console shows INFO and above to
keep the terminal output readable.

## Error Handling

- **Invalid input** (bad symbol, side, type, quantity, or missing price
  for LIMIT orders) is caught by `bot/validators.py` before any network
  call is made, and reported with a clear message.
- **Binance API/order errors** (e.g. insufficient balance, invalid
  symbol on the exchange, rate limits) are caught in `bot/orders.py`,
  logged with the Binance error code and message, and surfaced to the
  user without a raw stack trace.
- **Network failures** (timeouts, connection errors) are caught and
  reported the same way.

## Assumptions

- Only **USDT-M Futures Testnet** is targeted (base URL
  `https://testnet.binancefuture.com`), not Spot Testnet.
- LIMIT orders use `timeInForce=GTC` (Good-Til-Canceled), since the
  task did not specify a different policy.
- Quantity and price precision/step-size filters (e.g. Binance's
  `LOT_SIZE` / `PRICE_FILTER`) are enforced by the exchange itself;
  the bot surfaces any resulting rejection as a clear error rather
  than pre-validating exchange-specific tick sizes.
- The `logs/` directory is created automatically on first run if it
  doesn't exist.

## Bonus (not implemented)

The core requirements (MARKET + LIMIT, CLI, logging, error handling,
clean structure) are fully implemented. The optional bonus items
(a third order type such as Stop-Limit/OCO, enhanced CLI UX, or a
lightweight UI) were left out to keep the submission focused and
within the ~60 minute estimate — happy to extend if useful.
