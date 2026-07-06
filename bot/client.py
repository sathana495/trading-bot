"""
Thin wrapper around python-binance's Client, pinned to the
Binance Futures Testnet (USDT-M) base URL.

Keeping this as its own module isolates all "how do I talk to
Binance" concerns from order-placement / CLI logic.
"""

import os

from binance.client import Client

from bot.logging_config import setup_logger

logger = setup_logger(__name__)

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


def get_client(api_key: str = None, api_secret: str = None) -> Client:
    """
    Build a python-binance Client configured for Binance Futures Testnet.

    API credentials can be passed directly or read from the
    BINANCE_API_KEY / BINANCE_API_SECRET environment variables.

    Args:
        api_key: Binance Futures Testnet API key.
        api_secret: Binance Futures Testnet API secret.

    Returns:
        A configured Client instance pointed at the futures testnet.

    Raises:
        ValueError: if credentials are missing.
    """
    api_key = api_key or os.getenv("BINANCE_API_KEY")
    api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise ValueError(
            "API credentials not provided. Pass --api-key/--api-secret or "
            "set BINANCE_API_KEY and BINANCE_API_SECRET environment variables."
        )

    client = Client(api_key, api_secret, testnet=True)

    # python-binance's testnet=True flag only rewires the SPOT endpoints.
    # For USDT-M Futures we must explicitly point at the futures testnet.
    client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

    logger.debug("Initialized Binance client pointed at %s", client.FUTURES_URL)
    return client
