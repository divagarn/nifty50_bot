# ============================================
# API CONFIG
# ============================================

API_KEY = 'Ksf61qPv'
USERNAME ='D506568'
PASSWORD =  '2001'
TOTP_TOKEN = 'SPLHPDTBMKXVMX7ZPZRZSXPIXE'

# ============================================
# TRADE CONFIG
# ============================================

REAL_TRADE = False

PRODUCT_TYPE = "INTRADAY"

EXCHANGE = "NFO"

ORDER_TYPE = "MARKET"

VARIETY = "NORMAL"

# ============================================
# NIFTY CONFIG
# ============================================

NIFTY_INDEX_TOKEN = "99926000"

NIFTY_SYMBOL = "NIFTY"

LOT_SIZE = 65

BUYING_LOTS = 1

# ============================================
# TIME CONFIG
# ============================================

MARKET_START_TIME = "09:15"

STRATEGY_START_TIME = "09:16"

NO_TRADE_AFTER = "15:15"

SQUARE_OFF_TIME = "15:20"

# ============================================
# RISK MANAGEMENT
# ============================================

MAX_DAILY_LOSS = 3000

MAX_DAILY_PROFIT = 5000

TARGET_POINTS = 30

STOPLOSS_POINTS = 20

TRAILING_SL = False

# ============================================
# WEBSOCKET CONFIG
# ============================================

WEBSOCKET_RETRY = 5

# ============================================
# CANDLE CONFIG
# ============================================

TIMEFRAME = "ONE_MINUTE"

# ============================================
# DEBUG CONFIG
# ============================================

DEBUG = True

# ============================================
# MODE
# ============================================

# MODE = "LIVE"

MODE = "BACKTEST"
# ============================================
# BACKTEST DATE
# ============================================

BACKTEST_DATE = "2026-05-21"

# ============================================
# FVG ORDER SETTINGS
# ============================================

FVG_ORDER_EXPIRY_CANDLES = 10