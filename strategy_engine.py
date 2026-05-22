import time
import traceback
from datetime import datetime
from order_manager import OrderManager
import config
import globals
from fvg_detector import FVGDetector
from trade_manager import TradeManager


class StrategyEngine:

    def __init__(self, smart_api_object):
        self.fvg_detector = FVGDetector()

        self.order_manager = OrderManager(
            smart_api_object
        )
        self.trade_manager = TradeManager(
            self.order_manager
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

    def generate_signal(

        self,

        candle_time,

        candle
    ):

        print("\nANALYZING MARKET...")

        # ============================================
        # GET ALL CHARTS
        # ============================================

        nifty_candles = self.get_candle_list(
            "INDEX"
        )

        call_candles = self.get_candle_list(
            "CALL"
        )

        put_candles = self.get_candle_list(
            "PUT"
        )

        # ============================================
        # NEED MINIMUM DATA
        # ============================================

        if len(nifty_candles) < 3:
            return

        if len(call_candles) < 3:
            return

        if len(put_candles) < 3:
            return

        # ============================================
        # LATEST OPTION CANDLES
        # ============================================

        call_candle = call_candles[-1]

        put_candle = put_candles[-1]

        # ============================================
        # MANAGE ACTIVE TRADE FIRST
        # ============================================

        if globals.trade_active:

            if globals.current_position == "CALL":

                self.trade_manager.manage_trade(
                    call_candle
                )

            elif globals.current_position == "PUT":

                self.trade_manager.manage_trade(
                    put_candle
                )

        # ============================================
        # DETECT NIFTY FVG
        # ============================================

        nifty_fvg = self.fvg_detector.detect_fvg(
            nifty_candles,
            "INDEX",
            len(nifty_candles)
        )

        # ============================================
        # DETECT CALL FVG
        # ============================================

        call_fvg = self.fvg_detector.detect_fvg(
            call_candles,
            "CALL",
            len(call_candles)
        )

        # ============================================
        # DETECT PUT FVG
        # ============================================

        put_fvg = self.fvg_detector.detect_fvg(
            put_candles,
            "PUT",
            len(put_candles)
        )

        # ============================================
        # CALL SETUP
        # ============================================

        if (

            nifty_fvg

            and

            call_fvg

            and

            nifty_fvg["type"] == "BULLISH"

            and

            call_fvg["type"] == "BULLISH"
        ):

            print("\nCALL FVG SETUP CREATED")

        # ============================================
        # PUT SETUP
        # ============================================

        if (

            nifty_fvg

            and

            put_fvg

            and

            nifty_fvg["type"] == "BEARISH"

            and

            put_fvg["type"] == "BULLISH"
        ):

            print("\nPUT FVG SETUP CREATED")

        # ============================================
        # CHECK RETEST FILLS
        # ============================================

        # filled_orders = self.fvg_detector.check_order_fills(
        #     candle
        # )

        filled_orders = []

        # ============================================
        # CHECK INDEX FILLS
        # ============================================

        index_fills = self.fvg_detector.check_order_fills(
            candle,
            "INDEX"
        )

        filled_orders.extend(index_fills)

        # ============================================
        # CHECK CALL FILLS
        # ============================================

        call_fills = self.fvg_detector.check_order_fills(
            call_candle,
            "CALL"
        )

        filled_orders.extend(call_fills)

        # ============================================
        # CHECK PUT FILLS
        # ============================================

        put_fills = self.fvg_detector.check_order_fills(
            put_candle,
            "PUT"
        )

        filled_orders.extend(put_fills)

        # ============================================
        # EXECUTE FILLED SETUPS
        # ============================================

        for fvg in filled_orders:

            # ============================================
            # SKIP BEARISH OPTION FILLS
            # ============================================

            if (
                fvg["chart_type"] in ["CALL", "PUT"]
                and
                fvg["type"] == "BEARISH"
            ):

                print("SKIPPING BEARISH OPTION FVG")

                continue

            # ============================================
            # PREVENT MULTIPLE TRADES
            # ============================================

            if globals.trade_active:
                continue

            # ============================================
            # CALL ENTRY
            # ============================================

            if (

                fvg["chart_type"] == "CALL"

                and

                fvg["type"] == "BULLISH"
            ):

                print("\nCALL ENTRY TRIGGERED")

                globals.current_signal = "BUY_CALL"

                globals.current_position = "CALL"

                globals.entry_price = call_candle["Close"]

                globals.stoploss_price = (
                    globals.entry_price * 0.90
                )

                globals.target_price = (
                    globals.entry_price * 1.20
                )

                self.order_manager.execute_signal()

                globals.trade_active = True

            # ============================================
            # PUT ENTRY
            # ============================================

            elif (

                fvg["chart_type"] == "PUT"

                and

                fvg["type"] == "BULLISH"
            ):

                print("\nPUT ENTRY TRIGGERED")

                globals.current_signal = "BUY_PUT"

                globals.current_position = "PUT"

                globals.entry_price = put_candle["Close"]

                globals.stoploss_price = (
                    globals.entry_price * 0.90
                )

                globals.target_price = (
                    globals.entry_price * 1.20
                )

                self.order_manager.execute_signal()

                globals.trade_active = True

        # ============================================
        # EXPIRE OLD FVGS
        # ============================================

        current_index = len(nifty_candles)

        self.fvg_detector.expire_fvgs(
            current_index
        )

    def generate_signal__(

        self,

        candle_time,

        candle
    ):

        print("\nANALYZING MARKET...")

        # ============================================
        # GET ALL CHARTS
        # ============================================

        nifty_candles = self.get_candle_list(
            "INDEX"
        )

        call_candles = self.get_candle_list(
            "CALL"
        )

        put_candles = self.get_candle_list(
            "PUT"
        )

        # ============================================
        # NEED MINIMUM DATA
        # ============================================

        if len(nifty_candles) < 3:
            return

        if len(call_candles) < 3:
            return

        if len(put_candles) < 3:
            return

        # ============================================
        # DETECT NIFTY FVG
        # ============================================

        nifty_fvg = self.fvg_detector.detect_fvg(
            nifty_candles,
            "INDEX",
            len(nifty_candles)
        )

        # ============================================
        # DETECT CALL FVG
        # ============================================

        call_fvg = self.fvg_detector.detect_fvg(
            call_candles,
            "CALL",
            len(call_candles)
        )

        # ============================================
        # DETECT PUT FVG
        # ============================================

        put_fvg = self.fvg_detector.detect_fvg(
            put_candles,
            "PUT",
            len(put_candles)
        )

        # ============================================
        # CALL TRADE SETUP
        # ============================================

        if (

            nifty_fvg

            and

            call_fvg

            and

            nifty_fvg["type"] == "BULLISH"

            and

            call_fvg["type"] == "BULLISH"
        ):

            print("\nCALL FVG SETUP CREATED")

        # ============================================
        # PUT TRADE SETUP
        # ============================================

        if (

            nifty_fvg

            and

            put_fvg

            and

            nifty_fvg["type"] == "BEARISH"

            and

            put_fvg["type"] == "BULLISH"
        ):

            print("\nPUT FVG SETUP CREATED")

        # ============================================
        # LATEST OPTION CANDLES
        # ============================================

        call_candle = call_candles[-1]

        put_candle = put_candles[-1]

        # ============================================
        # RETEST CHECK
        # ============================================

        filled_orders = self.fvg_detector.check_order_fills(
            candle
        )

        # ============================================
        # EXECUTE TRADES
        # ============================================

        for fvg in filled_orders:

            # ============================================
            # IGNORE BEARISH OPTION FVGS
            # ============================================

            if (
                fvg["chart_type"] in ["CALL", "PUT"]
                and
                fvg["type"] == "BEARISH"
            ):
                continue

            if fvg["chart_type"] == "CALL":

                # ============================================
                # PREVENT MULTIPLE OPEN TRADES
                # ============================================

                if globals.trade_active:
                    # return
                    continue

                print("\nCALL ENTRY TRIGGERED")

                globals.current_signal = "BUY_CALL"

                # ============================================
                # OPTION ENTRY PRICE
                # ============================================

                globals.entry_price = call_candle["Close"]

                # ============================================
                # INDEX-BASED SL/TP
                # ============================================

                # globals.stoploss_price = fvg["sl_price"]
                globals.stoploss_price = (
                    globals.entry_price * 0.90
                )

                # globals.target_price = fvg["target_price"]
                globals.target_price = (
                    globals.entry_price * 1.20
                )

                self.order_manager.execute_signal()

                globals.trade_active = True

            elif fvg["chart_type"] == "PUT":
                # ============================================
                # PREVENT MULTIPLE OPEN TRADES
                # ============================================

                if globals.trade_active:
                    # return
                    continue

                print("\nPUT ENTRY TRIGGERED")

                globals.current_signal = "BUY_PUT"

                # ============================================
                # OPTION ENTRY PRICE
                # ============================================

                globals.entry_price = put_candle["Close"]

                # ============================================
                # INDEX-BASED SL/TP
                # ============================================

                # globals.stoploss_price = fvg["sl_price"]

                globals.stoploss_price = (
                    globals.entry_price * 0.90
                )

                # globals.target_price = fvg["target_price"]
                globals.target_price = (
                    globals.entry_price * 1.20
                )

                self.order_manager.execute_signal()

                globals.trade_active = True

        if globals.trade_active:

            return

        # ============================================
        # OPTION-BASED TRADE MANAGEMENT
        # ============================================

        if globals.current_position == "CALL":

            self.trade_manager.manage_trade(
                call_candle
            )

        elif globals.current_position == "PUT":

            self.trade_manager.manage_trade(
                put_candle
            )
        # ============================================
        # EXPIRE OLD FVGS
        # ============================================

        current_index = len(nifty_candles)

        self.fvg_detector.expire_fvgs(
            current_index
        )

    def generate_signal_(self, candle_time, candle):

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

    # ============================================
    # CONVERT CANDLE DICT
    # ============================================

    def get_candle_list(

        self,

        chart_type
    ):

        candle_dict = globals.minute_candles[
            chart_type
        ]

        candle_keys = sorted(
            candle_dict.keys()
        )

        candles = []

        for key in candle_keys:

            candle = candle_dict[key]

            candles.append({

                "DateTime": key,

                "Open": candle["Open"],

                "High": candle["High"],

                "Low": candle["Low"],

                "Close": candle["Close"]
            })

        return candles