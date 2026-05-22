import traceback

import globals


class TradeManager:

    def __init__(

        self,

        order_manager
    ):

        self.order_manager = order_manager

    # ============================================
    # MANAGE ACTIVE TRADE
    # ============================================

    def manage_trade(

        self,

        current_candle
    ):

        try:

            # ============================================
            # NO ACTIVE TRADE
            # ============================================

            if not globals.trade_active:
                return

            # ============================================
            # CURRENT POSITION
            # ============================================

            position = globals.current_position

            high = current_candle["High"]

            low = current_candle["Low"]

            # ============================================
            # CALL TRADE MANAGEMENT
            # ============================================

            if position == "CALL":

                # ============================================
                # STOPLOSS HIT
                # ============================================

                if low <= globals.stoploss_price:

                    print("\nCALL STOPLOSS HIT")

                    globals.current_exit_price = (
                        globals.stoploss_price
                    )

                    self.order_manager.exit_position()

                    return

                # ============================================
                # TARGET HIT
                # ============================================

                if high >= globals.target_price:

                    print("\nCALL TARGET HIT")

                    globals.current_exit_price = (
                        globals.target_price
                    )

                    self.order_manager.exit_position()

                    return

            # ============================================
            # PUT TRADE MANAGEMENT
            # ============================================

            elif position == "PUT":

                # ============================================
                # STOPLOSS HIT
                # ============================================

                if low <= globals.stoploss_price:

                    print("\nPUT STOPLOSS HIT")

                    globals.current_exit_price = (
                        globals.stoploss_price
                    )

                    self.order_manager.exit_position()

                    return

                # ============================================
                # TARGET HIT
                # ============================================

                if high >= globals.target_price:

                    print("\nPUT TARGET HIT")

                    globals.current_exit_price = (
                        globals.target_price
                    )

                    self.order_manager.exit_position()

                    return

        except Exception:

            print("TRADE MANAGER ERROR")

            print(traceback.format_exc())