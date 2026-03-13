"""
trading_bot.bot — core library package.

Exports:
  BinanceClient       — authenticated REST API wrapper
  BinanceAPIError     — API-level error
  BinanceNetworkError — network-level error
  place_market_order  — place a MARKET futures order
  place_limit_order   — place a LIMIT futures order
  OrderResult         — normalised order response dataclass
  validate_all        — run all CLI-argument validators
  setup_logging       — initialise logging (call once at startup)
  get_logger          — get a named logger
"""

from bot.client import BinanceAPIError, BinanceClient, BinanceNetworkError
from bot.logging_config import get_logger, setup_logging
from bot.orders import OrderResult, place_limit_order, place_market_order
from bot.validators import validate_all

__all__ = [
    "BinanceClient",
    "BinanceAPIError",
    "BinanceNetworkError",
    "place_market_order",
    "place_limit_order",
    "OrderResult",
    "validate_all",
    "setup_logging",
    "get_logger",
]
