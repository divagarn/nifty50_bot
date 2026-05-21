from datetime import datetime
import pytz
import traceback
import pandas as pd
from token_manager import TokenManager

import globals
import config


class CandleEngine:

    def __init__(self):
        self.websocket_handler = None
        self.token_manager = TokenManager()

        # self.atm_initialized = False

        self.timezone = pytz.timezone("Asia/Kolkata")

    # ============================================
    # PROCESS LIVE TICK
    # ============================================
    def process_tick(self, token, ltp, exchange_timestamp):

        try:

            # ============================================
            # TIME CONVERSION
            # ============================================

            utc_time = datetime.utcfromtimestamp(
                exchange_timestamp / 1000
            ).replace(tzinfo=pytz.utc)

            local_time = utc_time.astimezone(self.timezone)

            current_minute = local_time.replace(
                second=0,
                microsecond=0
            )

            # ============================================
            # IDENTIFY INSTRUMENT
            # ============================================

            instrument_type = None

            if token == config.NIFTY_INDEX_TOKEN:

                instrument_type = "INDEX"

                globals.nifty_ltp = ltp

                # ============================================
                # INITIAL ATM SETUP
                # ============================================

                # if not self.atm_initialized:
                if not globals.atm_initialized:

                    self.token_manager.update_option_tokens()

                    # self.atm_initialized = True
                    globals.atm_initialized = True

                    if self.websocket_handler:
                        self.websocket_handler.subscribe_option_tokens()

            elif token == str(globals.call_token):

                instrument_type = "CALL"

            elif token == str(globals.put_token):

                instrument_type = "PUT"

            else:
                return

            # ============================================
            # GET CANDLE STORAGE
            # ============================================

            candle_dict = globals.minute_candles[
                instrument_type
            ]

            # ============================================
            # CREATE NEW CANDLE
            # ============================================

            if current_minute not in candle_dict:

                candle_dict[current_minute] = {

                    "Open": ltp,

                    "High": ltp,

                    "Low": ltp,

                    "Close": ltp
                }

                print(
                    f"\nNEW {instrument_type} CANDLE : "
                    f"{current_minute}"
                )

            # ============================================
            # UPDATE EXISTING CANDLE
            # ============================================

            else:

                candle = candle_dict[current_minute]

                candle["High"] = max(
                    candle["High"],
                    ltp
                )

                candle["Low"] = min(
                    candle["Low"],
                    ltp
                )

                candle["Close"] = ltp

            # ============================================
            # PRINT LIVE CANDLE
            # ============================================

            # print(
            #     instrument_type,
            #     current_minute,
            #     candle_dict[current_minute]
            # )

        except Exception:

            print("CANDLE ENGINE ERROR")

            print(traceback.format_exc())

    '''def process_tick_(self, token, ltp, exchange_timestamp):

        try:

            # ============================================
            # CONVERT TIME
            # ============================================

            utc_time = datetime.utcfromtimestamp(
                exchange_timestamp / 1000
            ).replace(tzinfo=pytz.utc)

            local_time = utc_time.astimezone(self.timezone)

            current_minute = local_time.replace(
                second=0,
                microsecond=0
            )

            # ============================================
            # INDEX CANDLE
            # ============================================

            globals.nifty_ltp = ltp
            # ============================================
            # INITIAL ATM SETUP
            # ============================================

            if not self.atm_initialized:

                self.token_manager.update_option_tokens()

                self.atm_initialized = True


            candle_dict = globals.minute_candles["INDEX"]

            if current_minute not in candle_dict:

                candle_dict[current_minute] = {
                    "Open": ltp,
                    "High": ltp,
                    "Low": ltp,
                    "Close": ltp
                }

                print(f"\nNEW CANDLE : {current_minute}")

            else:

                candle = candle_dict[current_minute]

                candle["High"] = max(
                    candle["High"],
                    ltp
                )

                candle["Low"] = min(
                    candle["Low"],
                    ltp
                )

                candle["Close"] = ltp

            print(
                "INDEX",
                current_minute,
                candle_dict[current_minute]
            )

        except Exception:

            print("CANDLE ENGINE ERROR")

            print(traceback.format_exc())

            '''