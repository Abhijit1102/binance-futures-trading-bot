#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet order placement tool.

Usage examples:
  # MARKET BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # LIMIT SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000

Environment variables required:
  BINANCE_API_KEY    — your Testnet API key
  BINANCE_API_SECRET — your Testnet API secret
"""

import argparse
import os
import sys
from typing import Optional
from dotenv import load_dotenv
load_dotenv()

from bot import (
    BinanceClient,
    OrderResult,
    get_logger,
    place_limit_order,
    place_market_order,
    setup_logging,
    validate_all,
)

setup_logging()
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

_DIVIDER = "-" * 40

def _print_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> None:
    """Print a formatted pre-submission order summary."""
    print()
    print("ORDER REQUEST")
    print(_DIVIDER)
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")
    if price is not None:
        print(f"  Price    : {price}")
    print()


def _print_order_result(result: OrderResult) -> None:
    """Print a formatted order result block and overall outcome."""
    print("ORDER RESPONSE")
    print(_DIVIDER)
    if result.success:
        print(f"  Order ID          : {result.order_id}")
        print(f"  Status            : {result.status}")
        print(f"  Executed Quantity : {result.executed_qty}")
        print(f"  Average Price     : {result.avg_price}")
        print()
        print("  Result : ✅ SUCCESS")
    else:
        print(f"  Error  : {result.error_message}")
        print()
        print("  Result : ❌ FAILED")
    print()


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=(
            "Place MARKET or LIMIT orders on the Binance Futures Testnet.\n\n"
            "Required environment variables:\n"
            "  BINANCE_API_KEY    — Testnet API key\n"
            "  BINANCE_API_SECRET — Testnet API secret"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--symbol",
        required=True,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        metavar="SIDE",
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT"],
        metavar="TYPE",
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        metavar="QTY",
        help="Order quantity (e.g. 0.01)",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        metavar="PRICE",
        help="Limit price — required for LIMIT orders",
    )
    return parser


# ---------------------------------------------------------------------------
# Main entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    """Parse args, validate inputs, place order, and print results."""
    parser = _build_parser()
    args = parser.parse_args()

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s",
        args.symbol, args.side, args.order_type, args.quantity, args.price,
    )

    # --- Validate inputs ---------------------------------------------------
    try:
        validated = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n  ❌ Validation Error: {exc}\n")
        sys.exit(1)

    symbol = validated["symbol"]
    side = validated["side"]
    order_type = validated["order_type"]
    quantity = validated["quantity"]
    price = validated["price"]

    # --- Read API credentials from environment -----------------------------
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        msg = (
            "Missing API credentials. "
            "Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables."
        )
        logger.error(msg)
        print(f"\n  ❌ Configuration Error: {msg}\n")
        sys.exit(1)

    # --- Print request summary ---------------------------------------------
    _print_request_summary(symbol, side, order_type, quantity, price)

    # --- Initialise client -------------------------------------------------
    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
    except ValueError as exc:
        logger.error("Failed to initialise BinanceClient: %s", exc)
        print(f"  ❌ Client Error: {exc}\n")
        sys.exit(1)

    # --- Place order -------------------------------------------------------
    if order_type == "MARKET":
        result: OrderResult = place_market_order(
            client=client,
            symbol=symbol,
            side=side,
            quantity=quantity,
        )
    else:  # LIMIT
        result = place_limit_order(
            client=client,
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,  # type: ignore[arg-type]  # validated above
        )

    # --- Print result ------------------------------------------------------
    _print_order_result(result)

    logger.info(
        "Order flow complete | success=%s order_id=%s status=%s",
        result.success, result.order_id, result.status,
    )

    sys.exit(0 if result.success else 1)


if __name__ == "__main__":
    main()
