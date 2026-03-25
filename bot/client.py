"""Binance Futures Testnet client wrapper.

Provides a thin abstraction over python-binance that:
- Loads API credentials from environment variables
- Forces testnet mode
- Logs every request and response at DEBUG level
- Translates library exceptions into clean error messages
"""

import logging
import os
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceTestnetClient:
    """Wrapper around python-binance for Futures Testnet operations."""

    def __init__(self) -> None:
        """Initialize the client using environment variable credentials.

        Raises:
            EnvironmentError: If API key or secret is not set.
        """
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise EnvironmentError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set. "
                "Copy .env.example to .env and fill in your testnet credentials."
            )

        self._client = Client(api_key, api_secret, testnet=True)
        # Override the futures base URL to the official testnet endpoint
        self._client.FUTURES_URL = TESTNET_BASE_URL + "/fapi"
        logger.info("Binance Futures Testnet client initialized successfully.")

    def place_order(self, **params: Any) -> dict:
        """Place a futures order on the testnet.

        Args:
            **params: Order parameters forwarded to futures_create_order
                      (symbol, side, type, quantity, price, stopPrice, timeInForce, etc.)

        Returns:
            The parsed JSON response from Binance as a dict.

        Raises:
            BinanceAPIException: On API-level errors (e.g., invalid params).
            BinanceRequestException: On request-level errors.
            ConnectionError: On network failures.
        """
        logger.debug("Placing order with params: %s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.debug("Order response: %s", response)
            logger.info(
                "Order placed — orderId=%s status=%s",
                response.get("orderId"),
                response.get("status"),
            )
            return response

        except BinanceAPIException as exc:
            logger.error("Binance API error [%s]: %s", exc.code, exc.message)
            raise
        except BinanceRequestException as exc:
            logger.error("Binance request error: %s", exc)
            raise
        except ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise
