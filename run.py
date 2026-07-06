"""
Convenience entry point so the bot can be run as:
    python run.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Equivalent to: python -m bot.cli ...
"""

import sys

from bot.cli import main

if __name__ == "__main__":
    sys.exit(main())
