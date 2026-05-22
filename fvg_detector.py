from datetime import datetime
import config

class FVGDetector:

    def __init__(self):

        self.active_fvgs = []

    # ============================================
    # DETECT FVG
    # ============================================

    def detect_fvg(
        self,
        candles,
        chart_type,
        current_index
    ):

        """
        candles:
            list of candle dicts

        Need minimum 3 candles
        """

        if len(candles) < 3:
            return None

        candle_1 = candles[-3]

        candle_2 = candles[-2]

        candle_3 = candles[-1]

        # ============================================
        # BULLISH FVG
        # ============================================

        bullish_fvg = (

            candle_3["Low"] >

            candle_1["High"]

            and

            candle_2["Close"] >

            candle_1["High"]
        )

        # ============================================
        # BEARISH FVG
        # ============================================

        bearish_fvg = (

            candle_3["High"] <

            candle_1["Low"]

            and

            candle_2["Close"] <

            candle_1["Low"]
        )

        # ============================================
        # CREATE FVG OBJECT
        # ============================================

        if bullish_fvg:

            fvg = {

                "type": "BULLISH",

                "chart_type": chart_type,

                "created_time": candle_3["DateTime"],

                "entry_price": candle_3["Low"],

                "sl_price": candle_1["Low"],

                "target_price": (

                    candle_3["Low"]

                    +

                    (

                        candle_3["Low"]

                        -

                        candle_1["Low"]

                    ) * 2
                ),

                "expiry_candle": config.FVG_ORDER_EXPIRY_CANDLES,

                # "status": "WAITING_FOR_RETEST",
                "status": "LIMIT_ORDER_PENDING",

                "order_filled": False,

                "trade_taken": False,

                "created_index": current_index,

                "candle_1": candle_1,

                "candle_2": candle_2,

                "candle_3": candle_3
            }

            self.active_fvgs.append(fvg)

            print("\nBULLISH FVG DETECTED")

            print(fvg)

            return fvg

        # ============================================
        # BEARISH FVG
        # ============================================

        if bearish_fvg:

            fvg = {

                "type": "BEARISH",

                "chart_type": chart_type,

                "created_time": candle_3["DateTime"],

                "entry_price": candle_3["High"],

                "sl_price": candle_1["High"],

                "target_price": (

                    candle_3["High"]

                    -

                    (

                        candle_1["High"]

                        -

                        candle_3["High"]

                    ) * 2
                ),

                "expiry_candle": config.FVG_ORDER_EXPIRY_CANDLES,

                # "status": "WAITING_FOR_RETEST",
                "status": "LIMIT_ORDER_PENDING",

                "order_filled": False,

                "trade_taken": False,

                "created_index": current_index,

                "candle_1": candle_1,

                "candle_2": candle_2,

                "candle_3": candle_3
            }

            self.active_fvgs.append(fvg)

            print("\nBEARISH FVG DETECTED")

            print(fvg)

            return fvg

        return None

    # ============================================
    # EXPIRE OLD FVGS
    # ============================================

    def expire_fvgs(

        self,

        current_index
    ):

        for fvg in self.active_fvgs:

            # if fvg["status"] != "WAITING_FOR_RETEST":
            if fvg["status"] != "LIMIT_ORDER_PENDING":
                continue

            created_index = fvg.get(
                "created_index",
                current_index
            )

            candle_age = (
                current_index -
                created_index
            )

            if candle_age >= fvg["expiry_candle"]:

                fvg["status"] = "EXPIRED"

                print("\nFVG EXPIRED")

                print(fvg)

    # ============================================
    # CHECK LIMIT ORDER FILLS
    # ============================================
    def check_order_fills(self,current_candle,chart_type):

        filled_orders = []

        for fvg in self.active_fvgs:

            if fvg["chart_type"] != chart_type:
                continue
            # ============================================
            # SKIP ALREADY FILLED
            # ============================================

            if fvg["trade_taken"]:
                continue
            

            # ============================================
            # ONLY PENDING ORDERS
            # ============================================

            if (

                fvg["status"]

                !=

                "LIMIT_ORDER_PENDING"
            ):

                continue

            # ============================================
            # SKIP SAME CANDLE
            # ============================================

            if (

                current_candle["DateTime"]

                <=

                fvg["created_time"]
            ):

                continue

            # ============================================
            # PREVENT DUPLICATE FILLS
            # ============================================

            if fvg["trade_taken"]:
                continue

            # ============================================
            # BULLISH FILL
            # ============================================

            if fvg["type"] == "BULLISH":

                if (

                    current_candle["Low"]

                    <=

                    fvg["entry_price"]
                ):
                
                    fvg["status"] = "ORDER_FILLED"
                    fvg["order_filled"] = True
                    fvg["trade_taken"] = True

                    filled_orders.append(fvg)

                    print("\nLIMIT BUY FILLED")

                    print(fvg)

            # ============================================
            # BEARISH FILL
            # ============================================

            elif fvg["type"] == "BEARISH":

                if (

                    current_candle["High"]

                    >=

                    fvg["entry_price"]
                ):

                    fvg["status"] = "ORDER_FILLED"
                    fvg["order_filled"] = True
                    fvg["trade_taken"] = True


                    filled_orders.append(fvg)

                    print("\nLIMIT SELL FILLED")

                    print(fvg)

        return filled_orders