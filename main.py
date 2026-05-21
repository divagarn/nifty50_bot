import threading
import signal
import sys
import time
import config
import globals

from websocket_handler import WebSocketHandler

from strategy_engine import StrategyEngine


class MainApplication:

    def __init__(self):

        self.websocket_handler = WebSocketHandler()

        # self.strategy_engine = StrategyEngine()
        self.strategy_engine = StrategyEngine(
            self.websocket_handler.obj
        )

    def start(self):

        # ============================================
        # WEBSOCKET THREAD
        # ============================================

        websocket_thread = threading.Thread(
            target=self.websocket_handler.connect
        )

        websocket_thread.daemon = True

        websocket_thread.start()

        # ============================================
        # STRATEGY THREAD
        # ============================================

        strategy_thread = threading.Thread(
            target=self.strategy_engine.run
        )

        strategy_thread.daemon = True

        strategy_thread.start()

        print("NIFTY50 BOT STARTED")

        while True:

            time.sleep(1)


def signal_handler(sig, frame):

    print("\nSHUTTING DOWN")

    globals.shutdown_flag = True

    sys.exit(0)


# if __name__ == "__main__":

#     signal.signal(signal.SIGINT, signal_handler)

#     app = MainApplication()

#     app.start()

if __name__ == "__main__":

    signal.signal(signal.SIGINT, signal_handler)

    # ============================================
    # LIVE MODE
    # ============================================

    if config.MODE == "LIVE":

        app = MainApplication()

        app.start()

    # ============================================
    # BACKTEST MODE
    # ============================================

    elif config.MODE == "BACKTEST":

        from backtest_engine import (
            BacktestEngine
        )

        backtest_engine = BacktestEngine()

        backtest_engine.run_backtest()