"""Order placement logic.

Orchestrates validation → parameter building → API call → result formatting.
This module bridges the CLI layer and the API client layer.
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceTestnetClient
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = logging.getLogger("trading_bot.orders")


def _build_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> Dict[str, Any]:
    """Build the parameter dict for the Binance API call.

    Maps our internal order_type strings (e.g. STOP_LIMIT) to the Binance
    API enum values (e.g. STOP) and includes timeInForce where required.
    """
    # Binance API uses 'STOP' for stop-limit orders on futures
    api_type = "STOP" if order_type == "STOP_LIMIT" else order_type

    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": api_type,
        "quantity": quantity,
    }

    if order_type in ("LIMIT", "STOP_LIMIT"):
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good-Till-Cancelled

    if order_type == "STOP_LIMIT":
        params["stopPrice"] = stop_price

    return params


def format_order_summary(params: dict[str, Any]) -> str:
    """Return a human-readable summary of the order request."""
    lines = [
        "┌─────────────────────────────────────────┐",
        "│          ORDER REQUEST SUMMARY           │",
        "├─────────────────────────────────────────┤",
    ]
    display_map = {
        "symbol": "Symbol",
        "side": "Side",
        "type": "Type",
        "quantity": "Quantity",
        "price": "Price",
        "stopPrice": "Stop Price",
        "timeInForce": "Time in Force",
    }
    for key, label in display_map.items():
        if key in params:
            lines.append(f"│  {label:<15} {str(params[key]):>23} │")
    lines.append("└─────────────────────────────────────────┘")
    return "\n".join(lines)


def format_order_response(response: dict[str, Any]) -> str:
    """Return a human-readable summary of the order response."""
    lines = [
        "┌─────────────────────────────────────────┐",
        "│          ORDER RESPONSE DETAILS          │",
        "├─────────────────────────────────────────┤",
    ]
    fields = {
        "orderId": "Order ID",
        "status": "Status",
        "type": "Type",
        "side": "Side",
        "origQty": "Ordered Qty",
        "executedQty": "Executed Qty",
        "avgPrice": "Avg Price",
        "price": "Price",
        "stopPrice": "Stop Price",
        "timeInForce": "Time in Force",
    }
    for key, label in fields.items():
        value = response.get(key)
        if value is not None and str(value) != "":
            lines.append(f"│  {label:<15} {str(value):>23} │")
    lines.append("└─────────────────────────────────────────┘")
    return "\n".join(lines)


def execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """Validate inputs, place an order, and return the API response.

    This is the main entry point used by the CLI layer.

    Args:
        symbol: Trading pair (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.
        quantity: Order quantity (positive float).
        price: Limit price (required for LIMIT / STOP_LIMIT).
        stop_price: Trigger price (required for STOP_LIMIT).

    Returns:
        The order response dict from Binance.

    Raises:
        ValueError: On invalid input.
        BinanceAPIException: On API errors.
        ConnectionError: On network errors.
    """
    # ── Step 1: Validate all inputs ──────────────────────────────────────
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    stop_price = validate_stop_price(stop_price, order_type)

    # ── Step 2: Build API parameters ─────────────────────────────────────
    params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)
    logger.info("Order validated and ready to submit.")

    # ── Step 3: Print request summary ────────────────────────────────────
    summary = format_order_summary(params)
    print(f"\n{summary}\n")

    # ── Step 4: Place the order ──────────────────────────────────────────
    client = BinanceTestnetClient()
    response = client.place_order(**params)

    # ── Step 5: Print response details ───────────────────────────────────
    details = format_order_response(response)
    print(f"\n{details}\n")

    return response
