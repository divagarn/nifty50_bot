import json
import math
import traceback

import globals


class TokenManager:

    def __init__(self):

        self.master_file = "data.json"

        self.option_data = self.load_master()

    # ============================================
    # LOAD MASTER FILE
    # ============================================

    def load_master(self):

        try:

            with open(self.master_file, "r") as file:

                data = json.load(file)

            print("TOKEN MASTER LOADED")

            return data

        except Exception:

            print("TOKEN MASTER LOAD ERROR")

            print(traceback.format_exc())

            return []

    # ============================================
    # GET ATM STRIKE
    # ============================================

    def get_atm_strike(self):

        nifty_price = globals.nifty_ltp

        if nifty_price == 0:
            return None

        strike = round(nifty_price / 50) * 50

        globals.atm_strike = strike

        return strike

    # ============================================
    # GENERATE OPTION SYMBOLS
    # ============================================

    def generate_symbols(self):

        try:

            strike = self.get_atm_strike()

            if strike is None:
                return None, None

            # ============================================
            # CHANGE EXPIRY HERE
            # ============================================

            expiry = "26MAY26"

            call_symbol = (
                f"NIFTY{expiry}{strike}CE"
            )

            put_symbol = (
                f"NIFTY{expiry}{strike}PE"
            )

            return call_symbol, put_symbol

        except Exception:

            print("SYMBOL GENERATION ERROR")

            print(traceback.format_exc())

            return None, None

    # ============================================
    # FIND TOKEN
    # ============================================

    def find_token(self, symbol):

        try:

            for row in self.option_data:

                if row["symbol"] == symbol:

                    return row["token"]
                
            print("SYMBOL NOT FOUND:", symbol)

            count = 0

            for row in self.option_data:

                if "NIFTY" in row["symbol"] and "23750" in row["symbol"]:

                    print(row["symbol"])

                    count += 1

                if count >= 20:
                    break

            return None

        except Exception:

            print("TOKEN FIND ERROR")

            print(traceback.format_exc())

            return None

    # ============================================
    # UPDATE ATM OPTIONS
    # ============================================

    def update_option_tokens(self):

        try:

            call_symbol, put_symbol = (
                self.generate_symbols()
            )

            if call_symbol is None:
                return

            call_token = self.find_token(
                call_symbol
            )

            put_token = self.find_token(
                put_symbol
            )

            globals.call_symbol = call_symbol

            globals.put_symbol = put_symbol

            globals.call_token = call_token

            globals.put_token = put_token

            print("\n================================")

            print("ATM UPDATED")

            print("CALL:", call_symbol)

            print("CALL TOKEN:", call_token)

            print("PUT:", put_symbol)

            print("PUT TOKEN:", put_token)

            print("================================\n")

            return call_token, put_token

        except Exception:

            print("OPTION TOKEN UPDATE ERROR")

            print(traceback.format_exc())
        