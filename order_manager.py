import traceback
import math

import globals
import config
from datetime import datetime

from token_manager import TokenManager
from trade_recorder import TradeRecorder


class OrderManager:

    def __init__(self, smart_api_object):

        self.obj = smart_api_object
        self.token_manager = TokenManager()
        self.trade_recorder = TradeRecorder()

    # ============================================
    # MAIN ORDER EXECUTION
    # ============================================

    def execute_signal(self):

        try:

            signal = globals.current_signal

            if signal is None:
                return

            # Prevent duplicate entries
            if globals.trade_active:
                return

            # ============================================
            # BUY CALL
            # ============================================

            if signal == "BUY_CALL":

                self.buy_call()
                globals.current_signal = None

            # ============================================
            # BUY PUT
            # ============================================

            elif signal == "BUY_PUT":

                self.buy_put()
                globals.current_signal = None

        except Exception:

            print("ORDER EXECUTION ERROR")

            print(traceback.format_exc())

    # ============================================
    # BUY CALL
    # ============================================

    def buy_call(self):

        print("\nBUY CALL SIGNAL RECEIVED")

        globals.trade_active = True

        globals.current_position = "CALL"

        # globals.entry_price = 0
        globals.entry_price = globals.entry_price

        self.trade_recorder.record_entry(
            trade_type="CALL",
            symbol=globals.call_symbol,
            entry_price=globals.entry_price,
            entry_time=datetime.now()
        )

        # ============================================
        # PAPER TRADE
        # ============================================

        if not config.REAL_TRADE:

            print("PAPER TRADE CALL ENTRY")

            return

        # ============================================
        # REAL ORDER
        # ============================================

        orderparams = {

            "variety": config.VARIETY,

            "tradingsymbol": globals.call_symbol,

            "symboltoken": globals.call_token,

            "transactiontype": "BUY",

            "exchange": config.EXCHANGE,

            "ordertype": config.ORDER_TYPE,

            "producttype": config.PRODUCT_TYPE,

            "duration": "DAY",

            "price": "0",

            "squareoff": "0",

            "stoploss": "0",

            "quantity": (
                config.LOT_SIZE *
                config.BUYING_LOTS
            )
        }

        order_id = self.obj.placeOrder(orderparams)

        print("CALL ORDER PLACED:", order_id)

    # ============================================
    # BUY PUT
    # ============================================

    def buy_put(self):

        print("\nBUY PUT SIGNAL RECEIVED")

        globals.trade_active = True

        globals.current_position = "PUT"

        # globals.entry_price = 0
        globals.entry_price = globals.entry_price

        self.trade_recorder.record_entry(
            trade_type="PUT",
            symbol=globals.put_symbol,
            entry_price=globals.entry_price,
            entry_time=datetime.now()
        )

        # ============================================
        # PAPER TRADE
        # ============================================

        if not config.REAL_TRADE:

            print("PAPER TRADE PUT ENTRY")

            return

        # ============================================
        # REAL ORDER
        # ============================================

        orderparams = {

            "variety": config.VARIETY,

            "tradingsymbol": globals.put_symbol,

            "symboltoken": globals.put_token,

            "transactiontype": "BUY",

            "exchange": config.EXCHANGE,

            "ordertype": config.ORDER_TYPE,

            "producttype": config.PRODUCT_TYPE,

            "duration": "DAY",

            "price": "0",

            "squareoff": "0",

            "stoploss": "0",

            "quantity": (
                config.LOT_SIZE *
                config.BUYING_LOTS
            )
        }

        order_id = self.obj.placeOrder(orderparams)

        print("PUT ORDER PLACED:", order_id)

    # ============================================
    # EXIT POSITION
    # ============================================

    def exit_position(self):

        try:

            if not globals.trade_active:
                return

            print("\nEXITING POSITION")

            position = globals.current_position

            # ============================================
            # PAPER EXIT
            # ============================================

            if not config.REAL_TRADE:

                print("PAPER TRADE EXIT")
                self.trade_recorder.record_exit(
                    exit_price=globals.current_exit_price,
                    exit_time=datetime.now()
                )
                globals.trade_active = False

                globals.current_position = None

                globals.current_signal = None

                globals.entry_price = None

                globals.stoploss_price = None

                globals.target_price = None

                globals.trade_active = False

                globals.current_position = None
                globals.entry_price = 0

                globals.stoploss_price = 0

                globals.target_price = 0

                globals.current_signal = None

                return

            # ============================================
            # CALL EXIT
            # ============================================

            if position == "CALL":

                tradingsymbol = globals.call_symbol

                token = globals.call_token

            # ============================================
            # PUT EXIT
            # ============================================

            elif position == "PUT":

                tradingsymbol = globals.put_symbol

                token = globals.put_token

            else:
                return

            orderparams = {

                "variety": config.VARIETY,

                "tradingsymbol": tradingsymbol,

                "symboltoken": token,

                "transactiontype": "SELL",

                "exchange": config.EXCHANGE,

                "ordertype": config.ORDER_TYPE,

                "producttype": config.PRODUCT_TYPE,

                "duration": "DAY",

                "price": "0",

                "squareoff": "0",

                "stoploss": "0",

                "quantity": (
                    config.LOT_SIZE *
                    config.BUYING_LOTS
                )
            }

            order_id = self.obj.placeOrder(orderparams)

            print("EXIT ORDER PLACED:", order_id)

            globals.trade_active = False

            globals.current_position = None

        except Exception:

            print("EXIT POSITION ERROR")

            print(traceback.format_exc())