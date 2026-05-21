import time
import traceback
from datetime import datetime
from order_manager import OrderManager
import config
import globals


class StrategyEngine:

    def __init__(self, smart_api_object):

        self.order_manager = OrderManager(
            smart_api_object
        )

        self.last_processed_candle = None

    # ============================================
    # START STRATEGY LOOP
    # ============================================

    def run(self):

        print("STRATEGY ENGINE STARTED")

        while True:

            try:

                self.check_new_candle()

                time.sleep(1)

            except Exception:

                print("STRATEGY ENGINE ERROR")

                print(traceback.format_exc())

    # ============================================
    # CHECK NEW CANDLE
    # ============================================

    def check_new_candle(self):

        candle_dict = globals.minute_candles["INDEX"]

        if len(candle_dict) < 2:
            return

        candle_keys = sorted(candle_dict.keys())

        latest_closed_candle_time = candle_keys[-2]

        # Prevent duplicate processing
        if latest_closed_candle_time == self.last_processed_candle:
            return

        self.last_processed_candle = latest_closed_candle_time

        latest_closed_candle = candle_dict[
            latest_closed_candle_time
        ]

        print("\n===================================")

        print(
            "NEW CLOSED CANDLE:",
            latest_closed_candle_time
        )

        print(latest_closed_candle)

        print("===================================\n")

        # ============================================
        # STRATEGY ENTRY POINT
        # ============================================

        self.generate_signal(
            latest_closed_candle_time,
            latest_closed_candle
        )

    # ============================================
    # SIGNAL GENERATION
    # ============================================

    def generate_signal(self, candle_time, candle):

        open_price = candle["Open"]

        high_price = candle["High"]

        low_price = candle["Low"]

        close_price = candle["Close"]


        # ============================================
        # INITIAL ATM SETUP USING 09:15 CANDLE
        # ============================================

        candle_time_str = candle_time.time().strftime("%H:%M")

        if (
            candle_time_str == "09:15"
            and not globals.atm_initialized
        ):

            print("\nINITIALIZING ATM USING 09:15 CANDLE")

            globals.nifty_ltp = open_price #close_price

            self.order_manager.token_manager.update_option_tokens()

            if config.MODE == "LIVE":
                self.order_manager.websocket_handler.subscribe_option_tokens()

            globals.atm_initialized = True

        print("ANALYZING CANDLE...")

        print(
            f"OPEN: {open_price} "
            f"HIGH: {high_price} "
            f"LOW: {low_price} "
            f"CLOSE: {close_price}"
        )

        # ============================================
        # DUMMY SIGNAL LOGIC
        # ============================================

        if close_price > open_price:

            print("BULLISH CANDLE")

            globals.current_signal = "BUY_CALL"

        elif close_price < open_price:

            print("BEARISH CANDLE")

            globals.current_signal = "BUY_PUT"

        else:

            globals.current_signal = None

        print("CURRENT SIGNAL:", globals.current_signal)
        self.order_manager.execute_signal()