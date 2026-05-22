# ============================================
# LIVE MARKET DATA
# ============================================

live_data = {}

minute_candles = {
    "INDEX": {},
    "CALL": {},
    "PUT": {}
}

# ============================================
# SIGNAL STATE
# ============================================

current_signal = None

signal_call = False

signal_put = False

# ============================================
# TRADE STATE
# ============================================

trade_active = False

current_position = None

entry_price = None

exit_price = None

# ============================================
# OPTION TOKENS
# ============================================

call_token = None

put_token = None

call_symbol = None

put_symbol = None

# ============================================
# PNL TRACKING
# ============================================

live_pnl = 0

max_profit = 0

max_loss = 0

daily_pnl = 0

# ============================================
# EXIT FLAGS
# ============================================

exit_call_signal = False

exit_put_signal = False

# ============================================
# WEBSOCKET FLAGS
# ============================================

websocket_connected = False

# ============================================
# STRATEGY FLAGS
# ============================================

strategy_running = False

# ============================================
# THREAD FLAGS
# ============================================

shutdown_flag = False

# ============================================
# LIVE INDEX PRICE
# ============================================

nifty_ltp = 0

atm_strike = None

# for backtest
# ============================================
# ATM FLAGS
# ============================================

atm_initialized = False

# ============================================
# TRADE STATISTICS
# ============================================

total_trades = 0

trade_active = False
current_exit_price = 0

stoploss_price = 0
target_price = 0
current_exit_price = 0