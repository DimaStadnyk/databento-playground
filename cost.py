"""How much will it cost me? Price of every data type for a contract and a period.

python cost.py BTC.v.0 2026-11-01 2026-12-01 --task spread
"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor

import databento as db
from dotenv import load_dotenv

load_dotenv()

# from the least to the most detailed
SCHEMAS = {
    "ohlcv-1d": "daily candles",
    "ohlcv-1h": "hourly candles",
    "ohlcv-1m": "minute candles",
    "ohlcv-1s": "second candles",
    "bbo-1m": "best bid/ask every minute",
    "bbo-1s": "best bid/ask every second",
    "trades": "every trade",
    "tbbo": "every trade + bid/ask just before it",
    "mbp-1": "every change of the best bid/ask",
    "mbp-10": "every change of the top 10 price levels",
    "mbo": "every single order",
}

# the simplest data that is enough for the task
TASKS = {
    "trend": ("ohlcv-1d", "long term charts, daily strategies"),
    "backtest": ("ohlcv-1m", "intraday strategies, volume by hour"),
    "spread": ("bbo-1m", "how wide the spread is during the day"),
    "flow": ("trades", "who is buying and selling, big trades"),
    "slippage": ("tbbo", "how good my fills were against the market"),
    "news": ("mbp-1", "what happens in the seconds around an event"),
    "depth": ("mbp-10", "how big an order the market can take"),
    "queue": ("mbo", "position in the queue, market making"),
}


def symbol_type(symbol):
    if symbol.endswith((".FUT", ".OPT")):
        return "parent"  # all contracts, including spreads
    if "." in symbol:
        return "continuous"  # BTC.v.0
    return "raw_symbol"  # BTCZ6


def main():
    tasks = "\n".join(f"  {name:<9} {about}" for name, (_, about) in TASKS.items())
    parser = argparse.ArgumentParser(
        description="Price of every data type for a contract and a period.",
        epilog="tasks:\n" + tasks,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("symbol", help="BTC.v.0 (most traded), BTCZ6 (one contract) or BTC.FUT (all)")
    parser.add_argument("start", help="first day, UTC")
    parser.add_argument("end", help="day after the last one, UTC")
    parser.add_argument("--task", choices=TASKS, help="what the data is for")
    parser.add_argument("--dataset", default="GLBX.MDP3", help="default is CME")
    args = parser.parse_args()

    client = db.Historical()

    # asking for the price is free, nothing is downloaded here
    def get_price(schema):
        return client.metadata.get_cost(
            dataset=args.dataset,
            symbols=args.symbol,
            stype_in=symbol_type(args.symbol),
            schema=schema,
            start=args.start,
            end=args.end,
        )

    try:
        with ThreadPoolExecutor(2) as pool:
            prices = dict(zip(SCHEMAS, pool.map(get_price, SCHEMAS)))
    except db.BentoError as error:
        sys.exit(f"Databento says: {error}")

    best = TASKS[args.task][0] if args.task else None
    print(f"{args.symbol}, {args.start} to {args.end}\n")
    for schema, about in SCHEMAS.items():
        mark = "  <--" if schema == best else ""
        print(f"{schema:<9} ${prices[schema]:>9,.2f}   {about}{mark}")

    if best:
        print(f"\nFor '{args.task}' ({TASKS[args.task][1]}) take {best}: ${prices[best]:,.2f}")
        if prices["mbo"] < prices[best]:
            print(f"mbo is cheaper (${prices['mbo']:,.2f}) and has it all, but you have to build the book yourself")
        elif best != "mbo":
            print(f"The most detailed data (mbo) would be ${prices['mbo']:,.2f}")
    else:
        print("\nAdd --task to get a recommendation, see --help")


if __name__ == "__main__":
    main()
