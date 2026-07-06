"""
Input validation helpers for CLI arguments.

All validators raise ValueError with a clear, user-facing message on
invalid input so the CLI layer can catch and display them cleanly.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading pair symbol, e.g. BTCUSDT."""
    if not symbol:
        raise ValueError("Symbol is required (e.g., BTCUSDT).")

    symbol = symbol.strip().upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected uppercase alphanumeric "
            "format like BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side (BUY/SELL)."""
    if not side:
        raise ValueError("Side is required (BUY or SELL).")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type (MARKET/LIMIT)."""
    if not order_type:
        raise ValueError("Order type is required (MARKET or LIMIT).")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate order quantity is a positive number."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")

    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str):
    """
    Validate price for LIMIT orders. Price is not required for MARKET orders.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError("Price is required for LIMIT orders.")

    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got '{price}'.")

    if price <= 0:
        raise ValueError(f"Price must be greater than 0, got {price}.")
    return price
