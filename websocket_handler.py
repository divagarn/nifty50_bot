import traceback
import pyotp
from SmartApi import SmartConnect
from SmartApi.smartWebSocketV2 import SmartWebSocketV2
from token_manager import TokenManager

import config
import globals

from candle_engine import CandleEngine


class WebSocketHandler:

    def __init__(self):
        self.token_manager = TokenManager()

        self.candle_engine = CandleEngine()

        self.candle_engine.websocket_handler = self

        # ============================================
        # LOGIN
        # ============================================

        self.obj = SmartConnect(api_key=config.API_KEY)

        self.data = self.obj.generateSession(
            config.USERNAME,
            config.PASSWORD,
            pyotp.TOTP(config.TOTP_TOKEN).now()
        )

        self.refreshToken = self.data['data']['refreshToken']

        self.auth_token = self.data['data']['jwtToken']

        self.feed_token = self.obj.getfeedToken()

        # ============================================
        # WEBSOCKET
        # ============================================

        self.sws = SmartWebSocketV2(
            self.auth_token,
            config.API_KEY,
            config.USERNAME,
            self.feed_token,
            max_retry_attempt=config.WEBSOCKET_RETRY
        )

        # ============================================
        # TOKENS
        # ============================================

        self.index_token = config.NIFTY_INDEX_TOKEN

        self.token_list = [
            {
                "exchangeType": 1,
                "tokens": [self.index_token]
            }
        ]

        self.correlation_id = "nifty50_bot"

        self.mode = 1

    # ============================================
    # CALLBACKS
    # ============================================

    def on_open(self, wsapp):

        print("WEBSOCKET OPENED")

        globals.websocket_connected = True
        self.token_manager.update_option_tokens()

        self.sws.subscribe(
            self.correlation_id,
            self.mode,
            self.token_list
        )
        # ============================================
        # OPTION SUBSCRIPTION
        # ============================================

        option_tokens = []

        if globals.call_token:
            option_tokens.append(globals.call_token)

        if globals.put_token:
            option_tokens.append(globals.put_token)

        if len(option_tokens) > 0:

            self.sws.subscribe(
                self.correlation_id,
                self.mode,
                [
                    {
                        "exchangeType": 2,
                        "tokens": option_tokens
                    }
                ]
            )

            print("OPTION TOKENS SUBSCRIBED")

    def on_data(self, wsapp, message):

        try:

            token = str(message['token'])

            ltp = message['last_traded_price'] / 100

            exchange_timestamp = message['exchange_timestamp']

            # Send tick to candle engine
            self.candle_engine.process_tick(
                token,
                ltp,
                exchange_timestamp
            )

        except Exception:

            print("ON DATA ERROR")
            print(traceback.format_exc())

    def on_error(self, wsapp, error):

        print("WEBSOCKET ERROR")
        print(error)

    def on_close(self, wsapp):

        print("WEBSOCKET CLOSED")

        globals.websocket_connected = False

    # ============================================
    # CONNECT
    # ============================================

    def connect(self):

        self.sws.on_open = self.on_open

        self.sws.on_data = self.on_data

        self.sws.on_error = self.on_error

        self.sws.on_close = self.on_close

        self.sws.connect()

    # ============================================
    # CLOSE
    # ============================================

    def close_connection(self):

        self.sws.close_connection()

    # ============================================
    # SUBSCRIBE OPTION TOKENS
    # ============================================

    def subscribe_option_tokens(self):

        try:

            option_tokens = []

            if globals.call_token:
                option_tokens.append(
                    str(globals.call_token)
                )

            if globals.put_token:
                option_tokens.append(
                    str(globals.put_token)
                )

            if len(option_tokens) == 0:
                return

            self.sws.subscribe(
                self.correlation_id,
                self.mode,
                [
                    {
                        "exchangeType": 2,
                        "tokens": option_tokens
                    }
                ]
            )

            print("\nOPTION TOKENS SUBSCRIBED")

            print(option_tokens)

        except Exception as e:

            print("OPTION SUBSCRIBE ERROR")

            print(e)