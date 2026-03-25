"""Input validators for order parameters.

Each validator raises ValueError with a descriptive message on failure,
making it easy for the CLI layer to catch and display user-friendly errors.
"""

from typing import Optional

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading pair symbol.

    Args:
        symbol: Trading pair (e.g. 'BTCUSDT').

    Returns:
        The uppercased, stripped symbol.

    Raises:
        ValueError: If the symbol is empty or contains non-alphanumeric chars.
    """
    if not symbol or not symbol.strip():
        raise ValueError("Symbol must not be empty.")
    symbol = symbol.strip().upper()
    if not symbol.isalnum():
        raise ValueError(f"Symbol must be alphanumeric, got '{symbol}'.")
    return symbol


def validate_side(side: str) -> str:
    """Validate the order side.

    Args:
        side: Must be 'BUY' or 'SELL' (case-insensitive).

    Returns:
        The uppercased side string.

    Raises:
        ValueError: If side is not BUY or SELL.
    """
    if not side:
        raise ValueError("Side must not be empty.")
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Side must be one of {VALID_SIDES}, got '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate the order type.

    Args:
        order_type: Must be 'MARKET', 'LIMIT', or 'STOP_LIMIT' (case-insensitive).

    Returns:
        The uppercased order type.

    Raises:
        ValueError: If type is not a recognized order type.
    """
    if not order_type:
        raise ValueError("Order type must not be empty.")
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(f"Order type must be one of {VALID_ORDER_TYPES}, got '{order_type}'.")
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate the order quantity.

    Args:
        quantity: Must be a positive number.

    Returns:
        The validated quantity as a float.

    Raises:
        ValueError: If quantity is not positive.
    """
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be positive, got {quantity}.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the price parameter.

    Price is required for LIMIT and STOP_LIMIT orders.

    Args:
        price: The limit price, or None for MARKET orders.
        order_type: The order type (already validated).

    Returns:
        The validated price as a float, or None for MARKET orders.

    Raises:
        ValueError: If price is missing when required, or not positive.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None:
            raise ValueError(f"Price is required for {order_type} orders.")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError(f"Price must be a number, got '{price}'.")
        if price <= 0:
            raise ValueError(f"Price must be positive, got {price}.")
        return price
    return None  # price is ignored for MARKET orders


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the stop price parameter.

    Stop price is required only for STOP_LIMIT orders.

    Args:
        stop_price: The trigger price, or None.
        order_type: The order type (already validated).

    Returns:
        The validated stop price as a float, or None.

    Raises:
        ValueError: If stop price is missing for STOP_LIMIT, or not positive.
    """
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValueError("Stop price is required for STOP_LIMIT orders.")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValueError(f"Stop price must be a number, got '{stop_price}'.")
        if stop_price <= 0:
            raise ValueError(f"Stop price must be positive, got {stop_price}.")
        return stop_price
    return None
