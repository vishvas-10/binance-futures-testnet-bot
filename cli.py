#!/usr/bin/env python3
"""CLI entry point for the Binance Futures Testnet Trading Bot.

Supports two modes:
  1. Direct arguments:  python cli.py place-order --symbol BTCUSDT --side BUY ...
  2. Interactive mode:  python cli.py place-order -i
"""

import sys

import click
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.orders import execute_order

# ── Bootstrap ────────────────────────────────────────────────────────────
load_dotenv()
logger = setup_logging()


# ── CLI Group ────────────────────────────────────────────────────────────
@click.group()
@click.version_option(version="1.0.0", prog_name="trading-bot")
def cli():
    """Binance Futures Testnet Trading Bot 🤖

    Place MARKET, LIMIT, and STOP_LIMIT orders on the Binance Futures
    Testnet (USDT-M) with validation, logging, and pretty output.
    """


# ── Interactive Prompts ──────────────────────────────────────────────────
def _interactive_prompt() -> dict:
    """Guide the user through order entry with validated prompts."""
    click.secho("\n═══ Interactive Order Entry ═══\n", fg="cyan", bold=True)

    symbol = click.prompt(
        click.style("  Symbol", fg="yellow"), type=str, default="BTCUSDT"
    )
    side = click.prompt(
        click.style("  Side", fg="yellow"),
        type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    )
    order_type = click.prompt(
        click.style("  Order type", fg="yellow"),
        type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
    )
    quantity = click.prompt(
        click.style("  Quantity", fg="yellow"), type=float
    )

    price = None
    stop_price = None

    if order_type.upper() in ("LIMIT", "STOP_LIMIT"):
        price = click.prompt(
            click.style("  Limit price", fg="yellow"), type=float
        )
    if order_type.upper() == "STOP_LIMIT":
        stop_price = click.prompt(
            click.style("  Stop (trigger) price", fg="yellow"), type=float
        )

    return {
        "symbol": symbol,
        "side": side.upper(),
        "order_type": order_type.upper(),
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }


# ── Place Order Command ─────────────────────────────────────────────────
@cli.command("place-order")
@click.option("--symbol", "-s", type=str, help="Trading pair, e.g. BTCUSDT")
@click.option(
    "--side", type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="Order side"
)
@click.option(
    "--type",
    "order_type",
    type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
    help="Order type",
)
@click.option("--quantity", "-q", type=float, help="Order quantity")
@click.option("--price", "-p", type=float, default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
@click.option("--stop-price", type=float, default=None, help="Stop/trigger price (required for STOP_LIMIT)")
@click.option(
    "--interactive",
    "-i",
    is_flag=True,
    default=False,
    help="Enter interactive mode with guided prompts",
)
def place_order(symbol, side, order_type, quantity, price, stop_price, interactive):
    """Place a futures order on Binance Testnet.

    \b
    Examples
    --------
      # Market buy
      python cli.py place-order -s BTCUSDT --side BUY --type MARKET -q 0.001

      # Limit sell
      python cli.py place-order -s BTCUSDT --side SELL --type LIMIT -q 0.001 -p 100000

      # Stop-Limit sell
      python cli.py place-order -s BTCUSDT --side SELL --type STOP_LIMIT -q 0.001 -p 99000 --stop-price 99500

      # Interactive mode
      python cli.py place-order -i
    """
    try:
        # Interactive mode overrides other arguments
        if interactive:
            params = _interactive_prompt()
        else:
            # Ensure required fields are present in non-interactive mode
            missing = []
            if not symbol:
                missing.append("--symbol")
            if not side:
                missing.append("--side")
            if not order_type:
                missing.append("--type")
            if quantity is None:
                missing.append("--quantity")
            if missing:
                raise click.UsageError(
                    f"Missing required options: {', '.join(missing)}. "
                    "Use --interactive / -i for guided entry."
                )
            params = {
                "symbol": symbol,
                "side": side.upper(),
                "order_type": order_type.upper(),
                "quantity": quantity,
                "price": price,
                "stop_price": stop_price,
            }

        # Execute the order
        response = execute_order(**params)

        click.secho("\n✅ Order placed successfully!", fg="green", bold=True)
        logger.info("Order completed — orderId=%s", response.get("orderId"))

    except ValueError as exc:
        click.secho(f"\n❌ Validation error: {exc}", fg="red", err=True)
        logger.warning("Validation error: %s", exc)
        sys.exit(1)

    except EnvironmentError as exc:
        click.secho(f"\n❌ Configuration error: {exc}", fg="red", err=True)
        logger.error("Configuration error: %s", exc)
        sys.exit(1)

    except ConnectionError as exc:
        click.secho(f"\n❌ Network error: {exc}", fg="red", err=True)
        logger.error("Network error: %s", exc)
        sys.exit(1)

    except click.UsageError as exc:
        click.secho(f"\n❌ Usage error: {exc.format_message()}", fg="red", err=True)
        logger.warning("Usage error: %s", exc.format_message())
        sys.exit(1)

    except BinanceAPIException as exc:
        click.secho(f"\n❌ Binance API error [{exc.code}]: {exc.message}", fg="red", err=True)
        logger.error("Binance API error [%s]: %s", exc.code, exc.message)
        sys.exit(1)

    except Exception as exc:
        click.secho(f"\n❌ API error: {exc}", fg="red", err=True)
        logger.error("Unexpected error: %s", exc, exc_info=True)
        sys.exit(1)


# ── Entry Point ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    cli()
