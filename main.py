#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ربات درگاه پرداخت بله
- دکمه خرید آیتم
- ارسال فاکتور ۱۰۰۰ تومانی با کیف پول بله
- تأیید pre_checkout_query
- ثبت پرداخت موفق در دیتابیس
"""

import asyncio
import json
import logging
import time
from typing import Optional

import aiohttp
import aiosqlite

from config import (
    BOT_TOKEN,
    WALLET_TOKEN,
    AMOUNT_TOMAN,
    AMOUNT_RIAL,
    DB_PATH,
    BALE_API,
)

# =========================
# لاگ
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("bale-payment-bot")


# =========================
# دیتابیس
# =========================
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                payload TEXT NOT NULL UNIQUE,
                amount_rial INTEGER NOT NULL,
                amount_toman INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                provider_payment_charge_id TEXT,
                telegram_payment_charge_id TEXT,
                created_at REAL NOT NULL,
                paid_at REAL
            )
            """
        )
        await db.commit()
    logger.info("دیتابیس آماده شد.")


async def save_pending_payment(user_id: int, chat_id: int, payload: str, amount_rial: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT OR IGNORE INTO payments
            (user_id, chat_id, payload, amount_rial, amount_toman, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'pending', ?)
            """,
            (
                user_id,
                chat_id,
                payload,
                amount_rial,
                amount_rial // 10,
                time.time(),
            ),
        )
        await db.commit()


async def mark_payment_paid(
    payload: str,
    provider_charge_id: Optional[str] = None,
    telegram_charge_id: Optional[str] = None,
):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            UPDATE payments
            SET status = 'paid',
                provider_payment_charge_id = ?,
                telegram_payment_charge_id = ?,
                paid_at = ?
            WHERE payload = ?
            """,
            (provider_charge_id, telegram_charge_id, time.time(), payload),
        )
        await db.commit()


# =========================
# توابع API بله
# =========================
async def api_call(session: aiohttp.ClientSession, method: str, data: dict) -> dict:
    url = f"{BALE_API}/{method}"
    if method == "sendInvoice":
        logger.info("sendInvoice REQUEST: %s", json.dumps(data, ensure_ascii=False))
    async with session.post(url, json=data) as resp:
        text = await resp.text()
        try:
            result = json.loads(text)
        except Exception:
            logger.error("API non-json %s status=%s body=%s", method, resp.status, text[:500])
            return {"ok": False, "description": text[:300]}
        if method == "sendInvoice":
            logger.info("sendInvoice RESPONSE: %s", json.dumps(result, ensure_ascii=False))
        if not result.get("ok"):
            logger.error("API error %s: %s", method, result)
        return result


async def send_message(session: aiohttp.ClientSession, chat_id: int, text: str, reply_markup=None):
    data = {"chat_id": chat_id, "text": text}
    if reply_markup:
        data["reply_markup"] = reply_markup
    return await api_call(session, "sendMessage", data)


async def send_invoice(
    session: aiohttp.ClientSession,
    chat_id: int,
    title: str,
    description: str,
    payload: str,
    prices: list,
):
    """
    ارسال فاکتور پرداخت کیف پولی بله
    amount در prices باید به ریال (IRR) باشد
    """
    data = {
        "chat_id": chat_id,
        "title": title,
        "description": description,
        "payload": payload,
        "provider_token": WALLET_TOKEN,
        "currency": "IRR",
        "prices": prices,
        "start_parameter": "buy-item",
    }
    logger.info(
        "Sending invoice | token=%s | amount_rial=%s | prices=%s",
        WALLET_TOKEN,
        AMOUNT_RIAL,
        prices,
    )
    return await api_call(session, "sendInvoice", data)


async def answer_pre_checkout_query(
    session: aiohttp.ClientSession,
    pre_checkout_query_id: str,
    ok: bool = True,
    error_message: Optional[str] = None,
):
    data = {
        "pre_checkout_query_id": pre_checkout_query_id,
        "ok": ok,
    }
    if not ok and error_message:
        data["error_message"] = error_message
    return await api_call(session, "answerPreCheckoutQuery", data)


# =========================
# کیبورد
# =========================
def main_keyboard():
    return {
        "keyboard": [[{"text": "🛒 خرید آیتم"}]],
        "resize_keyboard": True,
        "one_time_keyboard": False,
    }


# =========================
# هندلرها
# =========================
async def handle_start(session: aiohttp.ClientSession, message: dict):
    chat_id = message["chat"]["id"]
    user = message.get("from", {})
    name = user.get("first_name", "کاربر")

    text = (
        f"سلام {name} 👋\n\n"
        "به ربات درگاه پرداخت خوش آمدید.\n"
        "برای خرید آیتم روی دکمه زیر بزنید:"
    )
    await send_message(session, chat_id, text, reply_markup=main_keyboard())


async def handle_buy(session: aiohttp.ClientSession, message: dict):
    chat_id = message["chat"]["id"]
    user = message.get("from", {})
    user_id = user.get("id")

    # payload یکتا برای پیگیری سفارش
    payload = f"item_{user_id}_{int(time.time())}"

    # ثبت سفارش pending در دیتابیس
    await save_pending_payment(user_id, chat_id, payload, AMOUNT_RIAL)

    title = "خرید آیتم"
    description = f"پرداخت مبلغ {AMOUNT_TOMAN:,} تومان بابت خرید آیتم"
    prices = [{"label": "آیتم", "amount": AMOUNT_RIAL}]

    result = await send_invoice(
        session,
        chat_id=chat_id,
        title=title,
        description=description,
        payload=payload,
        prices=prices,
    )

    if result.get("ok"):
        logger.info("فاکتور ارسال شد | user=%s payload=%s", user_id, payload)
    else:
        await send_message(
            session,
            chat_id,
            "❌ خطا در ارسال فاکتور. لطفاً دوباره تلاش کنید.",
        )


async def handle_pre_checkout(session: aiohttp.ClientSession, query: dict):
    """
    قبل از نهایی شدن پرداخت، بله این آپدیت را می‌فرستد.
    باید حداکثر ظرف ۱۰ ثانیه پاسخ داده شود.
    """
    query_id = query["id"]
    payload = query.get("invoice_payload", "")
    total_amount = query.get("total_amount", 0)
    currency = query.get("currency", "")

    logger.info(
        "pre_checkout_query | id=%s payload=%s amount=%s %s",
        query_id,
        payload,
        total_amount,
        currency,
    )

    # اینجا می‌توانید موجودی کالا یا اعتبارسنجی انجام دهید
    # فعلاً همیشه تأیید می‌کنیم
    await answer_pre_checkout_query(session, query_id, ok=True)


async def handle_successful_payment(session: aiohttp.ClientSession, message: dict):
    """
    بعد از پرداخت موفق این پیام می‌آید.
    فقط بعد از دریافت این آپدیت باید کالا را تحویل دهید.
    """
    chat_id = message["chat"]["id"]
    user = message.get("from", {})
    user_id = user.get("id")
    sp = message.get("successful_payment", {})

    payload = sp.get("invoice_payload", "")
    total_amount = sp.get("total_amount", 0)
    currency = sp.get("currency", "IRR")
    provider_charge = sp.get("provider_payment_charge_id")
    telegram_charge = sp.get("telegram_payment_charge_id")

    logger.info(
        "successful_payment | user=%s payload=%s amount=%s charge=%s",
        user_id,
        payload,
        total_amount,
        provider_charge,
    )

    # به‌روزرسانی دیتابیس
    await mark_payment_paid(payload, provider_charge, telegram_charge)

    amount_toman = total_amount // 10 if currency == "IRR" else total_amount

    text = (
        "✅ پرداخت با موفقیت انجام شد!\n\n"
        f"مبلغ: {amount_toman:,} تومان\n"
        f"شناسه پیگیری: {provider_charge or telegram_charge or '—'}"
    )
    await send_message(session, chat_id, text)


# =========================
# حلقه اصلی (Long Polling)
# =========================
async def process_update(session: aiohttp.ClientSession, update: dict):
    # pre_checkout_query
    if "pre_checkout_query" in update:
        await handle_pre_checkout(session, update["pre_checkout_query"])
        return

    message = update.get("message")
    if not message:
        return

    # successful_payment
    if "successful_payment" in message:
        await handle_successful_payment(session, message)
        return

    text = (message.get("text") or "").strip()

    if text == "/start":
        await handle_start(session, message)
    elif text == "🛒 خرید آیتم":
        await handle_buy(session, message)


async def main():
    await init_db()
    logger.info("ربات درگاه پرداخت بله شروع به کار کرد...")
    logger.info("مبلغ فاکتور: %s تومان (%s ریال)", AMOUNT_TOMAN, AMOUNT_RIAL)

    offset = 0
    timeout = 30

    async with aiohttp.ClientSession() as session:
        # پاک کردن وب‌هوک احتمالی قبلی
        await api_call(session, "deleteWebhook", {})

        while True:
            try:
                url = f"{BALE_API}/getUpdates"
                params = {"offset": offset, "timeout": timeout}
                async with session.get(url, params=params) as resp:
                    data = await resp.json()

                if not data.get("ok"):
                    logger.error("getUpdates failed: %s", data)
                    await asyncio.sleep(3)
                    continue

                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    try:
                        await process_update(session, update)
                    except Exception as e:
                        logger.exception("خطا در پردازش آپدیت: %s", e)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.exception("خطا در حلقه اصلی: %s", e)
                await asyncio.sleep(5)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("ربات متوقف شد.")
