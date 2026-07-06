"""
Order placement logic for Binance Futures Testnet (USDT-M).

This module is deliberately thin: it takes already-validated inputs,
builds the request payload, sends it, logs everything, and returns a
normalized result dict. CLI-facing formatting/printing stays in cli.py.
"""

from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class OrderError(Exception):
    """Raised when an order fails for any reason (API, network, or validation)."""


def build_order_params(symbol: str, side: str, order_type: str, quantity: float, price=None) -> dict:
    """Build the parameter dict sent to Binance for order placement."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good-Til-Canceled

    return params


def place_order(client, symbol: str, side: str, order_type: str, quantity: float, price=None) -> dict:
    """
    Place a MARKET or LIMIT order on Binance Futures Testnet.

    Args:
        client: An authenticated python-binance Client (see bot.client.get_client).
        symbol: Trading pair, e.g. "BTCUSDT".
        side: "BUY" or "SELL".
        order_type: "MARKET" or "LIMIT".
        quantity: Order quantity.
        price: Required for LIMIT orders, ignored for MARKET.

    Returns:
        dict: The raw order response from Binance.

    Raises:
        OrderError: On API errors, order errors, or unexpected failures.
    """
    params = build_order_params(symbol, side, order_type, quantity, price)

    logger.info("Order request | %s", params)
    print("\nOrder Request Summary")
    print("----------------------")
    for key, value in params.items():
        print(f"{key:>12}: {value}")

    try:
        response = client.futures_create_order(**params)
        logger.info("Order response | %s", response)
        return response

    except BinanceAPIException as exc:
        logger.error("Binance API error placing order | code=%s msg=%s", exc.code, exc.message)
        raise OrderError(f"Binance API error ({exc.code}): {exc.message}") from exc

    except BinanceOrderException as exc:
        logger.error("Binance order error placing order | code=%s msg=%s", exc.code, exc.message)
        raise OrderError(f"Binance order error ({exc.code}): {exc.message}") from exc

    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error placing order | %s", exc)
        raise OrderError(f"Network error while placing order: {exc}") from exc

    except Exception as exc:  # noqa: BLE001 - final safety net, logged with context
        logger.exception("Unexpected error placing order")
        raise OrderError(f"Unexpected error placing order: {exc}") from exc


def format_order_response(response: dict) -> str:
    """Format an order response dict into a clean, human-readable string."""
    lines = [
        "Order Response Details",
        "-----------------------",
        f"{'orderId':>14}: {response.get('orderId')}",
        f"{'symbol':>14}: {response.get('symbol')}",
        f"{'status':>14}: {response.get('status')}",
        f"{'side':>14}: {response.get('side')}",
        f"{'type':>14}: {response.get('type')}",
        f"{'executedQty':>14}: {response.get('executedQty')}",
    ]

    avg_price = response.get("avgPrice")
    if avg_price is not None:
        lines.append(f"{'avgPrice':>14}: {avg_price}")

    return "\n".join(lines)
