# ربات درگاه پرداخت بله (Dargahpardalht)

ربات ساده پرداخت با کیف پول بله.

## ویژگی‌ها

- دکمه کیبورد **🛒 خرید آیتم**
- ارسال فاکتور ۱۰۰۰ تومانی با `sendInvoice`
- پشتیبانی کامل از جریان پرداخت بله:
  - `pre_checkout_query` → `answerPreCheckoutQuery`
  - `successful_payment`
- ذخیره سفارش‌ها در SQLite
- مناسب اجرا روی Termux

## نصب و اجرا (Termux)

```bash
pkg update && pkg install python
pip install -r requirements.txt
python main.py
```

## تنظیمات

فایل `config.py`:

- `BOT_TOKEN` : توکن ربات
- `WALLET_TOKEN` : توکن کیف پول (WALLET-...)
- `AMOUNT_TOMAN` : مبلغ به تومان

## جریان کار

1. کاربر `/start` می‌زند → کیبورد نمایش داده می‌شود
2. روی **خرید آیتم** می‌زند → فاکتور ارسال می‌شود
3. کاربر پرداخت می‌کند
4. ربات پیام «پرداخت با موفقیت انجام شد» را ارسال می‌کند

## توکن‌ها

توکن‌ها در `config.py` قرار دارند.
