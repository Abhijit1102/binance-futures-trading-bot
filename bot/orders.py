"""
Order placement logic for Binance Futures Testnet.

Provides high-level functions for placing MARKET and LIMIT orders,
normalising the API response into a consistent OrderResult dataclass.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceAPIError, BinanceNetworkError
from bot.logging_config import get_logger

logger = get_logger(__name__)

ORDER_ENDPOINT = "/fapi/v1/order"


@dataclass
class OrderResult:
    """
    Normalised representation of a Binance order response.

    Attributes:
        order_id:       Binance-assigned order ID.
        symbol:         Trading pair, e.g. 'BTCUSDT'.
        side:           'BUY' or 'SELL'.
        order_type:     'MARKET' or 'LIMIT'.
        status:         Order status string from Binance.
        executed_qty:   Quantity actually filled.
        avg_price:      Volume-weighted average fill price (0 if unfilled).
        success:        True if the order was placed without error.
        error_message:  Human-readable error if success is False.
        raw_response:   The complete raw API response dict.
    """

    order_id: Optional[int] = None
    symbol: str = ""
    side: str = ""
    order_type: str = ""
    status: str = ""
    executed_qty: str = "0"
    avg_price: str = "0"
    success: bool = False
    error_message: str = ""
    raw_response: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_api_response(
        cls,
        response: Dict[str, Any],
        symbol: str,
        side: str,
        order_type: str,
    ) -> "OrderResult":
        """
        Build an OrderResult from a successful Binance API response.

        Args:
            response:   Raw dict returned by the Binance API.
            symbol:     Symbol used in the request.
            side:       Side used in the request.
            order_type: Order type used in the request.

        Returns:
            Populated OrderResult instance.
        """
        return cls(
            order_id=response.get("orderId"),
            symbol=response.get("symbol", symbol),
            side=response.get("side", side),
            order_type=response.get("type", order_type),
            status=response.get("status", "UNKNOWN"),
            executed_qty=response.get("executedQty", "0"),
            avg_price=response.get("avgPrice", response.get("price", "0")),
            success=True,
            raw_response=response,
        )

    @classmethod
    def from_error(cls, error_message: str) -> "OrderResult":
        """
        Build a failed OrderResult from an error message.

        Args:
            error_message: Human-readable description of the failure.

        Returns:
            OrderResult with success=False and the error captured.
        """
        return cls(success=False, error_message=error_message)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResult:
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        client:   Authenticated BinanceClient instance.
        symbol:   Trading pair, e.g. 'BTCUSDT'.
        side:     'BUY' or 'SELL'.
        quantity: Order quantity.

    Returns:
        OrderResult with placement details.
    """
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": str(quantity),
    }

    logger.info(
        "Placing MARKET order | symbol=%s side=%s quantity=%s",
        symbol, side, quantity,
    )

    return _execute_order(client, params, symbol, side, "MARKET")


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Args:
        client:         Authenticated BinanceClient instance.
        symbol:         Trading pair, e.g. 'BTCUSDT'.
        side:           'BUY' or 'SELL'.
        quantity:       Order quantity.
        price:          Limit price.
        time_in_force:  'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        OrderResult with placement details.
    """
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": str(quantity),
        "price": str(price),
        "timeInForce": time_in_force,
    }

    logger.info(
        "Placing LIMIT order | symbol=%s side=%s quantity=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )

    return _execute_order(client, params, symbol, side, "LIMIT")


def _execute_order(
    client: BinanceClient,
    params: Dict[str, Any],
    symbol: str,
    side: str,
    order_type: str,
) -> OrderResult:
    """
    Internal helper: send order params to the API and return an OrderResult.

    Args:
        client:     Authenticated BinanceClient.
        params:     Complete parameter dict for the order endpoint.
        symbol:     Symbol (used for result enrichment).
        side:       Side (used for result enrichment).
        order_type: Order type (used for result enrichment).

    Returns:
        OrderResult populated from the API response, or a failed one on error.
    """
    try:
        response = client.post_signed(ORDER_ENDPOINT, params)
        logger.info("Order placed successfully | response=%s", response)
        return OrderResult.from_api_response(response, symbol, side, order_type)

    except BinanceAPIError as exc:
        logger.error(
            "Binance API error while placing %s %s order: code=%s msg=%s",
            side, order_type, exc.code, exc.message,
        )
        return OrderResult.from_error(str(exc))

    except BinanceNetworkError as exc:
        logger.error(
            "Network error while placing %s %s order: %s",
            side, order_type, exc,
        )
        return OrderResult.from_error(f"Network error: {exc}")

    except Exception as exc:  # pylint: disable=broad-except
        logger.exception(
            "Unexpected error while placing %s %s order: %s",
            side, order_type, exc,
        )
        return OrderResult.from_error(f"Unexpected error: {exc}")
