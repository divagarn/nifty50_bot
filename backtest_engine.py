import time
import traceback
import pandas as pd
import pyotp

from SmartApi import SmartConnect

import config
import globals

from strategy_engine import StrategyEngine


class BacktestEngine:

    def __init__(self):

        # ============================================
        # LOGIN
        # ============================================

        self.obj = SmartConnect(
            api_key=config.API_KEY
        )

        self.data = self.obj.generateSession(
            config.USERNAME,
            config.PASSWORD,
            pyotp.TOTP(
                config.TOTP_TOKEN
            ).now()
        )

        # ============================================
        # STRATEGY ENGINE
        # ============================================

        self.strategy_engine = StrategyEngine(
            self.obj
        )

    # ============================================
    # FETCH HISTORICAL DATA
    # ============================================

    def fetch_historical_data(self):

        try:

            historicParam = {

                "exchange": "NSE",

                "symboltoken": config.NIFTY_INDEX_TOKEN,

                "interval": "ONE_MINUTE",

                "fromdate": f"{config.BACKTEST_DATE} 09:15",

                "todate": f"{config.BACKTEST_DATE} 15:30"
            }

            response = self.obj.getCandleData(
                historicParam
            )

            if "data" not in response:

                print("NO HISTORICAL DATA")

                return None

            data = response["data"]

            columns = [

                "DateTime",

                "Open",

                "High",

                "Low",

                "Close",

                "Volume"
            ]

            df = pd.DataFrame(
                data,
                columns=columns
            )

            df["DateTime"] = pd.to_datetime(
                df["DateTime"]
            )

            print(
                "\nHISTORICAL DATA FETCHED"
            )

            return df

        except Exception:

            print("HISTORICAL FETCH ERROR")

            print(traceback.format_exc())

            return None

    # ============================================
    # RUN BACKTEST
    # ============================================

    def run_backtest(self):

        try:

            df = self.fetch_historical_data()

            if df is None:
                return

            print("\nBACKTEST STARTED\n")

            for _, row in df.iterrows():

                candle_time = row["DateTime"]

                candle = {

                    "Open": row["Open"],

                    "High": row["High"],

                    "Low": row["Low"],

                    "Close": row["Close"]
                }

                # ============================================
                # STORE CANDLE
                # ============================================

                globals.minute_candles[
                    "INDEX"
                ][candle_time] = candle

                # ============================================
                # PRINT REPLAY
                # ============================================

                print(
                    "\nREPLAYING:",
                    candle_time
                )

                print(candle)

                # ============================================
                # STRATEGY EXECUTION
                # ============================================

                self.strategy_engine.generate_signal(
                    candle_time,
                    candle
                )

                # ============================================
                # REPLAY SPEED
                # ============================================

                time.sleep(0.05)

            print("\nBACKTEST FINISHED")
            self.strategy_engine.order_manager.trade_recorder.show_summary()

            self.strategy_engine.order_manager.trade_recorder.export_csv()

        except Exception:

            print("BACKTEST ENGINE ERROR")

            print(traceback.format_exc())