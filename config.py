# =========================
# تنظیمات ربات درگاه پرداخت بله
# =========================

# توکن ربات از @BotFather
BOT_TOKEN = "545865286:-T5pT7QRZojn297EtRkkGGwHWDKeYYDGU3s"

# توکن کیف پول بله (Provider Token)
# این توکن را از @BotFather برای پرداخت کیف‌پولی دریافت کرده‌اید
WALLET_TOKEN = "WALLET-6hplBatEmCDyF7BN"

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
