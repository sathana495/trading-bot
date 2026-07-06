"""
CLI entry point for the simplified trading bot.

Usage examples:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import sys

from bot.client import get_client
from bot.logging_config import setup_logger
from bot.orders import OrderError, format_order_response, place_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
    )

    parser.add_argument(
        "--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT"
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity", required=True, type=float, help="Order quantity"
    )
    parser.add_argument(
        "--price", required=False, type=float, default=None,
        help="Order price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--api-key", required=False, default=None,
        help="Binance Futures Testnet API key (or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret", required=False, default=None,
        help="Binance Futures Testnet API secret (or set BINANCE_API_SECRET env var)",
    )

    return parser


def main(argv=None) -> int:
    """Main CLI entry point. Returns process exit code (0 success, 1 failure)."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n[FAILED] Invalid input: {exc}\n")
        return 1

    try:
        client = get_client(args.api_key, args.api_secret)
    except ValueError as exc:
        logger.error("Client setup failed: %s", exc)
        print(f"\n[FAILED] {exc}\n")
        return 1

    try:
        response = place_order(client, symbol, side, order_type, quantity, price)
    except OrderError as exc:
        print(f"\n[FAILED] Order was not placed: {exc}\n")
        return 1

    print()
    print(format_order_response(response))
    print("\n[SUCCESS] Order placed successfully.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
