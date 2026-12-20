"""Oflayn sinov: Telegram serverisiz, soxta sessiya bilan butun oqimni yurgizadi."""
import asyncio
import itertools
import os
import sys
import time

os.environ.update(BOT_TOKEN="123:TEST", ADMIN_IDS="1", ORDERS_CHAT_ID="-100", OSHXONA_NAME="Test oshxona")
import db  # noqa: E402

import tempfile  # noqa: E402
db.DB_PATH = os.path.join(tempfile.gettempdir(), "test_oshxona.db")
if os.path.exists(db.DB_PATH):
    os.remove(db.DB_PATH)

import bot as B  # noqa: E402
from aiogram import Bot, Dispatcher  # noqa: E402
from aiogram.client.default import DefaultBotProperties  # noqa: E402
from aiogram.client.session.base import BaseSession  # noqa: E402
from aiogram.methods import (AnswerCallbackQuery, DeleteMessage, EditMessageCaption,  # noqa: E402
                             EditMessageReplyMarkup, EditMessageText)
from aiogram.types import Message, Update  # noqa: E402

SENT = []
mid = itertools.count(1000)


class MockSession(BaseSession):
    async def make_request(self, bot, method, timeout=None):
        name = type(method).__name__
        SENT.append((name, method))
        if isinstance(method, (AnswerCallbackQuery, DeleteMessage)):
            return True
        if isinstance(method, (EditMessageReplyMarkup, EditMessageText, EditMessageCaption)):
            return True
        chat_id = getattr(method, "chat_id", 0)
        return Message.model_validate({"message_id": next(mid), "date": int(time.time()),
                                       "chat": {"id": chat_id, "type": "private" if chat_id > 0 else "supergroup"},
                                       "text": getattr(method, "text", None) or "x"})

    async def close(self):
        pass

    async def stream_content(self, *a, **k):
        yield b""


uid_counter = itertools.count(1)


def user(uid):
    return {"id": uid, "is_bot": False, "first_name": f"User{uid}"}


def msg(uid, text=None, chat=None, **extra):
    m = {"message_id": next(mid), "date": int(time.time()), "chat": {"id": chat or uid, "type": "private"},
         "from": user(uid)}
    if text is not None:
        m["text"] = text
    m.update(extra)
    return Update.model_validate({"update_id": next(uid_counter), "message": m})


def cbq(uid, data, chat=None):
    chat = chat or uid
    return Update.model_validate({"update_id": next(uid_counter), "callback_query": {
        "id": str(next(uid_counter)), "from": user(uid), "chat_instance": "x", "data": data,
        "message": {"message_id": 5, "date": int(time.time()),
                    "chat": {"id": chat, "type": "private" if chat > 0 else "supergroup"}, "text": "x"}}})


def last_text(chat_id=None):
    for name, m in reversed(SENT):
        if hasattr(m, "text") and m.text and (chat_id is None or getattr(m, "chat_id", None) == chat_id):
            return m.text
    return ""


def expect(cond, label):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        expect.failed = True


expect.failed = False


async def main():
    db.init()
    bot = Bot("123:TEST", session=MockSession(), default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher()
    dp.include_router(B.router)
    f = lambda u: dp.feed_update(bot, u)  # noqa: E731
    ADMIN, CUST, GROUP = 1, 50, -100

    # --- admin menyuni to'ldiradi ---
    await f(msg(ADMIN, "/start"))
    await f(msg(ADMIN, "/admin"))
    expect("Admin panel" in last_text(), "admin panel ochiladi")
    await f(msg(CUST, "/admin"))
    expect("Admin panel" not in last_text(CUST), "oddiy foydalanuvchiga admin panel ochilmaydi")
    await f(cbq(ADMIN, "a:addcat"))
    await f(msg(ADMIN, "🍲 Milliy taomlar"))
    cat = db.categories()[0]
    expect(cat["name"] == "🍲 Milliy taomlar", "bo‘lim qo‘shildi")
    await f(cbq(ADMIN, f"a:additem:{cat['id']}"))
    await f(msg(ADMIN, "Osh"))
    await f(msg(ADMIN, "abc"))
    expect("Faqat raqam" in last_text(), "noto‘g‘ri narx rad etiladi")
    await f(msg(ADMIN, "35 000"))
    await f(msg(ADMIN, "400 g, mol go‘shti"))
    await f(msg(ADMIN, B.B_SKIP))
    await f(cbq(ADMIN, f"a:additem:{cat['id']}"))
    await f(msg(ADMIN, "Lag‘mon"))
    await f(msg(ADMIN, "30000"))
    await f(msg(ADMIN, B.B_SKIP))
    await f(msg(ADMIN, B.B_SKIP))
    its = db.items(cat["id"])
    expect([(i["name"], i["price"]) for i in its] == [("Osh", 35000), ("Lag‘mon", 30000)], "taomlar qo‘shildi")
    await f(cbq(ADMIN, "a:card"))
    await f(msg(ADMIN, "8600 1234 5678 901"))
    expect("16 ta" in last_text(), "qisqa karta raqami rad etiladi")
    await f(msg(ADMIN, "8600123456789012"))
    await f(msg(ADMIN, "Abdullayev A."))
    expect(db.get_setting("card") == "8600 1234 5678 9012", "karta saqlandi")
    await f(cbq(ADMIN, "a:fee"))
    await f(msg(ADMIN, "10000"))
    expect(db.get_setting("delivery_fee") == "10000", "yetkazish narxi saqlandi")

    # Lag'mon tugadi deb belgilanadi
    await f(cbq(ADMIN, f"a:toggle:{its[1]['id']}"))
    expect(db.item(its[1]["id"])["available"] == 0, "taom 'tugadi' deb belgilandi")

    # --- mijoz buyurtma beradi (yetkazib berish) ---
    await f(msg(CUST, "/start"))
    await f(msg(CUST, B.B_MENU))
    await f(cbq(CUST, f"cat:{cat['id']}"))
    kb_texts = [b.text for name, m in SENT[-3:] for row in (getattr(m, "reply_markup", None) or
                                                           type("x", (), {"inline_keyboard": []})).inline_keyboard
                for b in row]
    expect(any("Osh" in t for t in kb_texts) and not any("Lag‘mon" in t for t in kb_texts),
           "menyuda tugagan taom ko‘rinmaydi")
    await f(cbq(CUST, f"q:{its[0]['id']}:1"))
    await f(cbq(CUST, f"q:{its[0]['id']}:1"))
    await f(cbq(CUST, f"q:{its[1]['id']}:1"))
    expect(db.cart_qty(CUST, its[0]["id"]) == 2 and db.cart_qty(CUST, its[1]["id"]) == 0,
           "savatda 2 ta osh, tugagan taom qo‘shilmaydi")
    await f(cbq(CUST, "checkout"))
    await f(msg(CUST, B.B_DELIVERY))
    await f(msg(CUST, "Yunusobod 4-kvartal, 12-uy, 5-xonadon"))
    await f(msg(CUST, "salom"))
    expect("+998" in last_text(CUST), "noto‘g‘ri telefon rad etiladi")
    await f(msg(CUST, contact={"phone_number": "+998901234567", "first_name": "Ali", "user_id": CUST}))
    await f(msg(CUST, "Piyozsiz"))
    t = last_text(CUST)
    expect("80 000 so‘m" in t and "8600 1234 5678 9012" in t, "jami (2×35 000 + 10 000) va karta ko‘rsatildi")
    await f(msg(CUST, "chek"))
    expect("chekining rasmini" in last_text(CUST), "chek rasm o‘rniga matn bo‘lsa, qayta so‘raydi")
    await f(msg(CUST, photo=[{"file_id": "PHOTO1", "file_unique_id": "u1", "width": 10, "height": 10}]))
    o = db.order(1)
    expect(o and o["status"] == "pay_check" and o["total"] == 80000 and o["receipt"] == "PHOTO1",
           "buyurtma #1 saqlandi, holat: to‘lov tekshirilmoqda")
    expect(db.cart(CUST) == [], "savat tozalandi")
    photos = [m for n, m in SENT if n == "SendPhoto" and m.photo == "PHOTO1"]
    expect({m.chat_id for m in photos} == {GROUP, ADMIN}, "buyurtma guruhga ham, adminga ham yuborildi")

    # --- oshxona holatlarni o'zgartiradi ---
    await f(cbq(77, "os:1:accepted", chat=77))
    expect(db.order(1)["status"] == "pay_check", "begona odam holatni o‘zgartira olmaydi")
    await f(cbq(77, "os:1:accepted", chat=GROUP))
    expect(db.order(1)["status"] == "accepted", "guruhdagi xodim to‘lovni tasdiqladi")
    expect("tasdiqlandi" in last_text(CUST), "mijozga xabar bordi")
    edits = [m for n, m in SENT if n == "EditMessageCaption"]
    expect(len(edits) >= 2, "guruh va admin xabarlari yangilandi")
    await f(cbq(ADMIN, "os:1:ready"))
    expect(db.order(1)["status"] == "accepted", "yetkazishda 'tayyor (olib ketish)' holatiga o‘tib bo‘lmaydi")
    await f(cbq(ADMIN, "os:1:on_way"))
    await f(cbq(ADMIN, "os:1:done"))
    expect(db.order(1)["status"] == "done", "buyurtma yakunlandi")

    # --- olib ketish ---
    await f(cbq(CUST, f"q:{its[0]['id']}:1"))
    await f(cbq(CUST, "checkout"))
    await f(msg(CUST, B.B_PICKUP))
    await f(msg(CUST, "25:99"))
    expect("13:30" in last_text(CUST), "noto‘g‘ri vaqt rad etiladi")
    await f(msg(CUST, "13.30"))
    await f(msg(CUST, "+998 90 123 45 67"))
    await f(msg(CUST, B.B_SKIP))
    t = last_text(CUST)
    expect("35 000 so‘m" in t and "10 000" not in t, "olib ketishda yetkazish narxi qo‘shilmaydi")
    await f(msg(CUST, B.B_CANCEL))
    expect(db.order(2) is None and db.cart_qty(CUST, its[0]["id"]) == 1, "bekor qilinganda buyurtma yaratilmaydi, savat qoladi")

    # --- stol band qilish ---
    await f(msg(CUST, B.B_BOOK))
    days = list(B.day_options())
    await f(msg(CUST, days[1]))
    await f(msg(CUST, "19:00"))
    await f(msg(CUST, "3–4"))
    await f(msg(CUST, "Ali"))
    await f(msg(CUST, "+998901234567"))
    b = db.booking(1)
    expect(b and b["status"] == "new" and b["time"] == "19:00" and b["people"] == "3–4", "bron saqlandi")
    sent_b = {m.chat_id for n, m in SENT if n == "SendMessage" and "Stol bron #1" in (m.text or "")}
    expect(sent_b == {GROUP, ADMIN}, "bron guruh va adminga yuborildi")
    await f(cbq(ADMIN, "bs:1:confirmed"))
    expect(db.booking(1)["status"] == "confirmed" and "tasdiqlandi" in last_text(CUST), "bron tasdiqlandi, mijozga xabar")
    await f(cbq(ADMIN, "bs:1:rejected"))
    expect(db.booking(1)["status"] == "confirmed", "ko‘rib chiqilgan bronni qayta o‘zgartirib bo‘lmaydi")

    await f(msg(CUST, B.B_ORDERS))
    expect("#1" in last_text(CUST), "buyurtmalarim ro‘yxati")

    # --- stol rejimi (QR / NFC) ---
    await f(cbq(ADMIN, "a:settables"))
    await f(msg(ADMIN, "300"))
    expect("200 gacha" in last_text(), "stollar soni chegaradan oshsa rad etiladi")
    await f(msg(ADMIN, "8"))
    expect(db.get_setting("tables") == "8", "stollar soni saqlandi")
    T = 60
    await f(msg(T, "/start table_9"))
    expect("topilmadi" in last_text(T) and db.user_table(T) is None, "mavjud bo‘lmagan stol rad etiladi")
    await f(msg(T, "/start table_5"))
    expect("5-stol" in last_text(T) and db.user_table(T)[0] == 5, "QR orqali 5-stol rejimi yoqildi")
    last_kb = [m for n, m in SENT if n == "SendMessage" and m.chat_id == T][-1].reply_markup
    expect(any(b.text == B.B_WAITER for row in last_kb.keyboard for b in row), "stolda ofitsiant tugmasi bor")
    await f(cbq(T, f"q:{its[0]['id']}:1"))
    await f(cbq(T, "checkout"))
    expect("5-stol" in last_text(T), "stol buyurtmasi manzil so‘ramaydi")
    await f(msg(T, "Achchiq bo‘lmasin"))
    to = db.user_orders(T)[0]
    expect(to["kind"] == "table" and to["table_no"] == 5 and to["status"] == "new" and to["total"] == 35000,
           "stol buyurtmasi saqlandi (yetkazish narxisiz)")
    st = [m for n, m in SENT if n == "SendMessage" and "STOL 5" in (m.text or "")]
    expect({m.chat_id for m in st} >= {GROUP, ADMIN}, "oshxonaga 'STOL 5' bo‘lib keldi")
    await f(cbq(ADMIN, f"os:{to['id']}:on_way"))
    expect(db.order(to["id"])["status"] == "new", "stol buyurtmasiga 'yo‘lda' holati qo‘yilmaydi")
    await f(cbq(77, f"os:{to['id']}:accepted", chat=GROUP))
    expect(db.order(to["id"])["status"] == "accepted" and "tayyorlanmoqda" in last_text(T), "stol: qabul qilindi")
    await f(cbq(ADMIN, f"os:{to['id']}:served"))
    expect(db.order(to["id"])["status"] == "served" and "stolingizga" in last_text(T), "stol: olib borildi")
    await f(cbq(ADMIN, f"os:{to['id']}:done"))
    expect(db.order(to["id"])["status"] == "done", "stol buyurtmasi yakunlandi")
    await f(msg(T, B.B_WAITER))
    expect(any("STOL 5" in (m.text or "") and "ofitsiant" in m.text for n, m in SENT if n == "SendMessage"
               and m.chat_id == GROUP), "ofitsiant chaqiruvi oshxonaga bordi")
    await f(msg(T, B.B_WAITER))
    expect("yuborilgan" in last_text(T), "takroriy chaqiruv 60 soniya ichida yuborilmaydi")
    await f(msg(T, B.B_BILL))
    expect("35 000" in last_text(T), "hisob: bot orqali buyurtmalar jami ko‘rsatildi")
    await f(cbq(77, f"wc:{T}:5", chat=GROUP))
    expect("kelyapti" in last_text(T), "'Boryapman' bosilganda mijozga xabar")
    await f(msg(T, B.B_LEAVE))
    expect(db.user_table(T) is None, "stoldan chiqildi")
    import qr_cards
    png = qr_cards.make_card("test_bot", 3, "Test oshxona")
    expect(png[:4] == b"\x89PNG" and qr_cards.table_link("test_bot", 3).endswith("start=table_3"), "QR karta yaratiladi")

    print("\nNATIJA:", "XATO BOR" if expect.failed else "hammasi o‘tdi")
    sys.exit(1 if expect.failed else 0)


asyncio.run(main())
