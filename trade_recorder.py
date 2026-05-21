import pandas as pd
from datetime import datetime

import globals
import config


class TradeRecorder:

    def __init__(self):

        self.trades = []

    # ============================================
    # RECORD ENTRY
    # ============================================

    def record_entry(

        self,

        trade_type,

        symbol,

        entry_price,

        entry_time
    ):

        trade = {

            "TradeType": trade_type,

            "Symbol": symbol,

            "EntryPrice": entry_price,

            "EntryTime": entry_time,

            "ExitPrice": None,

            "ExitTime": None,

            "PnL": None,

            "Status": "OPEN"
        }

        self.trades.append(trade)

        print("\nTRADE ENTRY RECORDED")

        print(trade)

    # ============================================
    # RECORD EXIT
    # ============================================

    def record_exit(

        self,

        exit_price,

        exit_time
    ):

        if len(self.trades) == 0:
            return

        latest_trade = self.trades[-1]

        if latest_trade["Status"] == "CLOSED":
            return

        latest_trade["ExitPrice"] = exit_price

        latest_trade["ExitTime"] = exit_time

        # ============================================
        # PNL CALCULATION
        # ============================================

        pnl = (
            exit_price -
            latest_trade["EntryPrice"]
        )

        pnl = pnl * (
            config.LOT_SIZE *
            config.BUYING_LOTS
        )

        latest_trade["PnL"] = round(pnl, 2)

        latest_trade["Status"] = "CLOSED"

        # ============================================
        # UPDATE GLOBALS
        # ============================================

        globals.daily_pnl += pnl

        print("\nTRADE EXIT RECORDED")

        print(latest_trade)

    # ============================================
    # SHOW SUMMARY
    # ============================================

    def show_summary(self):

        if len(self.trades) == 0:

            print("\nNO TRADES FOUND")

            return

        df = pd.DataFrame(self.trades)

        total_trades = len(df)

        closed_trades = df[
            df["Status"] == "CLOSED"
        ]

        winning_trades = closed_trades[
            closed_trades["PnL"] > 0
        ]

        losing_trades = closed_trades[
            closed_trades["PnL"] < 0
        ]

        total_pnl = closed_trades[
            "PnL"
        ].sum()

        win_rate = 0

        if len(closed_trades) > 0:

            win_rate = (
                len(winning_trades) /
                len(closed_trades)
            ) * 100

        print("\n================================")

        print("BACKTEST SUMMARY")

        print("TOTAL TRADES:", total_trades)

        print(
            "CLOSED TRADES:",
            len(closed_trades)
        )

        print(
            "WINNING TRADES:",
            len(winning_trades)
        )

        print(
            "LOSING TRADES:",
            len(losing_trades)
        )

        print(
            "WIN RATE:",
            round(win_rate, 2),
            "%"
        )

        print(
            "TOTAL PNL:",
            round(total_pnl, 2)
        )

        print("================================\n")

    # ============================================
    # EXPORT CSV
    # ============================================

    def export_csv(self):

        if len(self.trades) == 0:
            return

        df = pd.DataFrame(self.trades)

        filename = (
            f"trade_log_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        df.to_csv(filename, index=False)

        print("\nTRADE CSV EXPORTED")

        print(filename)