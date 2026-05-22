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
    # FETCH OPTION HISTORICAL DATA
    # ============================================

    def fetch_option_data(

        self,

        token
    ):

        try:

            historicParam = {

                "exchange": "NFO",

                "symboltoken": str(token),

                "interval": "FIVE_MINUTE",

                "fromdate": (
                    f"{config.BACKTEST_DATE} 09:15"
                ),

                "todate": (
                    f"{config.BACKTEST_DATE} 15:30"
                )
            }

            response = self.obj.getCandleData(
                historicParam
            )

            if "data" not in response:

                print(
                    "NO OPTION DATA"
                )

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

            return df

        except Exception:

            print(
                traceback.format_exc()
            )

            return None


    # ============================================
    # RUN BACKTEST
    # ============================================

    def run_backtest(self):

        try:

            df = self.fetch_historical_data()
            # ============================================
            # INITIALIZE ATM
            # ============================================

            first_close = df.iloc[0]["Close"]

            globals.nifty_ltp = first_close

            self.strategy_engine.order_manager\
                .token_manager.update_option_tokens()
            
            # ============================================
            # FETCH CALL DATA
            # ============================================

            call_df = self.fetch_option_data(
                globals.call_token
            )

            # ============================================
            # FETCH PUT DATA
            # ============================================

            put_df = self.fetch_option_data(
                globals.put_token
            )

            if call_df is None:
                return

            if put_df is None:
                return

            if df is None:
                return

            print("\nBACKTEST STARTED\n")

            # for _, row in df.iterrows():

            #     candle_time = row["DateTime"]

            #     candle = {

            #         "Open": row["Open"],

            #         "High": row["High"],

            #         "Low": row["Low"],

            #         "Close": row["Close"]
            #     }

            # ============================================
            # CREATE LOOKUP TABLES
            # ============================================

            call_lookup = {

                row["DateTime"]: row

                for _, row in call_df.iterrows()
            }

            put_lookup = {

                row["DateTime"]: row

                for _, row in put_df.iterrows()
            }

            # ============================================
            # SYNCHRONIZED REPLAY
            # ============================================

            for _, nifty_row in df.iterrows():

                index_time = nifty_row["DateTime"]
                print("\nREPLAY TIME:", index_time)

                # ============================================
                # SKIP IF OPTION DATA MISSING
                # ============================================

                if index_time not in call_lookup:
                    continue

                if index_time not in put_lookup:
                    continue

                call_row = call_lookup[index_time]

                put_row = put_lookup[index_time]

                # ============================================
                # INDEX CANDLE
                # ============================================

                index_time = nifty_row["DateTime"]

                globals.minute_candles["INDEX"][
                    index_time
                ] = {

                    "Open": nifty_row["Open"],

                    "High": nifty_row["High"],

                    "Low": nifty_row["Low"],

                    "Close": nifty_row["Close"]
                }

                # ============================================
                # CALL CANDLE
                # ============================================

                globals.minute_candles["CALL"][
                    index_time
                ] = {

                    "Open": call_row["Open"],

                    "High": call_row["High"],

                    "Low": call_row["Low"],

                    "Close": call_row["Close"]
                }

                # ============================================
                # PUT CANDLE
                # ============================================

                globals.minute_candles["PUT"][
                    index_time
                ] = {

                    "Open": put_row["Open"],

                    "High": put_row["High"],

                    "Low": put_row["Low"],

                    "Close": put_row["Close"]
                }

                # ============================================
                # PRINT REPLAY
                # ============================================

                print("\nINDEX")

                print(
                    globals.minute_candles["INDEX"][
                        index_time
                    ]
                )

                print("\nCALL")

                print(
                    globals.minute_candles["CALL"][
                        index_time
                    ]
                )

                print("\nPUT")

                print(
                    globals.minute_candles["PUT"][
                        index_time
                    ]
                )

                # ============================================
                # STRATEGY EXECUTION
                # ============================================

                # self.strategy_engine.generate_signal(

                #     index_time,

                #     globals.minute_candles["INDEX"][
                #         index_time
                #     ]
                # )

                index_candle = globals.minute_candles[
                    "INDEX"
                ][index_time]

                index_candle["DateTime"] = index_time

                self.strategy_engine.generate_signal(

                    index_time,

                    index_candle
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