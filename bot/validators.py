"""
Input validation for trading bot CLI arguments.

All validators raise ValueError with a human-readable message on failure.
"""

import re
from typing import Optional

from bot.logging_config import get_logger

logger = get_logger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Binance symbol: 2-20 uppercase alphanumeric characters
_SYMBOL_RE = re.compile(r"^[A-Z0-9]{2,20}$")


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Args:
        symbol: Raw symbol string, e.g. 'btcusdt' or 'BTCUSDT'.

    Returns:
        Upper-cased symbol string.

    Raises:
        ValueError: If the symbol format is invalid.
    """
    normalised = symbol.strip().upper()
    if not _SYMBOL_RE.match(normalised):
        msg = (
            f"Invalid symbol '{symbol}'. "
            "Expected 2–20 uppercase alphanumeric characters, e.g. BTCUSDT."
        )
        logger.warning("Validation error — symbol: %s", msg)
        raise ValueError(msg)
    logger.debug("Symbol validated: %s", normalised)
    return normalised


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Upper-cased side string.

    Raises:
        ValueError: If the side is not 'BUY' or 'SELL'.
    """
    normalised = side.strip().upper()
    if normalised not in VALID_SIDES:
        msg = f"Invalid side '{side}'. Must be one of: {sorted(VALID_SIDES)}."
        logger.warning("Validation error — side: %s", msg)
        raise ValueError(msg)
    logger.debug("Side validated: %s", normalised)
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET' or 'LIMIT' (case-insensitive).

    Returns:
        Upper-cased order type string.

    Raises:
        ValueError: If the order type is not supported.
    """
    normalised = order_type.strip().upper()
    if normalised not in VALID_ORDER_TYPES:
        msg = (
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {sorted(VALID_ORDER_TYPES)}."
        )
        logger.warning("Validation error — order_type: %s", msg)
        raise ValueError(msg)
    logger.debug("Order type validated: %s", normalised)
    return normalised


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Desired order quantity.

    Returns:
        The validated quantity.

    Raises:
        ValueError: If quantity is not a positive finite number.
    """
    if not isinstance(quantity, (int, float)):
        msg = f"Quantity must be a number, got '{quantity!r}'."
        logger.warning("Validation error — quantity: %s", msg)
        raise ValueError(msg)

    if quantity <= 0:
        msg = f"Quantity must be greater than zero, got {quantity}."
        logger.warning("Validation error — quantity: %s", msg)
        raise ValueError(msg)

    logger.debug("Quantity validated: %s", quantity)
    return float(quantity)


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate price, enforcing that LIMIT orders supply a positive price.

    Args:
        price:      Desired limit price, or None for MARKET orders.
        order_type: 'MARKET' or 'LIMIT'.

    Returns:
        Validated price float, or None for MARKET orders.

    Raises:
        ValueError: If a LIMIT order has no price, or the price is non-positive.
    """
    if order_type == "LIMIT":
        if price is None:
            msg = "Price is required for LIMIT orders."
            logger.warning("Validation error — price: %s", msg)
            raise ValueError(msg)
        if price <= 0:
            msg = f"Price must be greater than zero, got {price}."
            logger.warning("Validation error — price: %s", msg)
            raise ValueError(msg)
        logger.debug("Price validated: %s", price)
        return float(price)

    # MARKET order — price is not used
    if price is not None:
        logger.debug(
            "Price %s supplied for MARKET order; it will be ignored.", price
        )
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Run all validators and return a dict of normalised, validated values.

    Args:
        symbol:     Trading pair symbol.
        side:       'BUY' or 'SELL'.
        order_type: 'MARKET' or 'LIMIT'.
        quantity:   Order quantity.
        price:      Limit price (required for LIMIT orders).

    Returns:
        Dictionary with keys: symbol, side, order_type, quantity, price.

    Raises:
        ValueError: On any validation failure.
    """
    validated_order_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_order_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_order_type),
    }
