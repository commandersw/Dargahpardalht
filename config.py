# =========================
# تنظیمات ربات درگاه پرداخت بله
# =========================

# توکن ربات از @BotFather
BOT_TOKEN = "545865286:-T5pT7QRZojn297EtRkkGGwHWDKeYYDGU3s"

# توکن کیف پول واقعی
WALLET_TOKEN_REAL = "WALLET-6hplBatEmCDyF7BN"

# توکن آزمایشی (فقط صاحب بات می‌تونه باهاش پرداخت کنه)
WALLET_TOKEN_TEST = "WALLET-TEST-1111111111111111"

# فعلاً از کدوم استفاده بشه؟ True = تست | False = واقعی
USE_TEST_TOKEN = False

WALLET_TOKEN = WALLET_TOKEN_TEST if USE_TEST_TOKEN else WALLET_TOKEN_REAL

# آیدی/یوزرنیم ربات
BOT_USERNAME = "pbsbot"

# مبلغ فاکتور (به تومان)
AMOUNT_TOMAN = 1000

# مبلغ به ریال (بله با IRR کار می‌کند → تومان × ۱۰)
AMOUNT_RIAL = AMOUNT_TOMAN * 10

# مسیر دیتابیس SQLite
DB_PATH = "payments.db"

# آدرس پایه API بله
BALE_API = f"https://tapi.bale.ai/bot{BOT_TOKEN}"
