"""Oshxona uchun Telegram buyurtma boti.

Mijoz: menyu → savat → yetkazib berish / olib ketish → kartaga to'lov + chek rasmi.
       Stol band qilish. Buyurtmalarim.
Stol rejimi: stoldagi QR-kod / NFC stiker t.me/<bot>?start=table_N ni ochadi → buyurtma manzil/telefonsiz
       to'g'ridan-to'g'ri oshxonaga "STOL N" bo'lib boradi; ofitsiantni chaqirish va hisobni so'rash tugmalari.
Oshxona: har bir buyurtma va bron guruhga va admin(lar)ga keladi, holat tugmalari bilan.
Admin: /admin — kategoriya, taom, narx, rasm, "tugadi" belgisi, karta, yetkazish narxi, aloqa.
"""
import asyncio
import datetime as dt
import json
import logging
import os
import re
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup,
                           InputMediaDocument, KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove)

import db
import qr_cards


# ======================= sozlamalar =======================
def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


load_env()
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_IDS = {int(x) for x in re.findall(r"-?\d+", os.environ.get("ADMIN_IDS", ""))}
ORDERS_CHAT_ID = int(os.environ.get("ORDERS_CHAT_ID", "0") or 0)
NAME = os.environ.get("OSHXONA_NAME", "Oshxona")
try:
    TZ = ZoneInfo("Asia/Tashkent")
except Exception:  # tzdata yo'q (masalan, Termux): Toshkent = UTC+5, yozgi vaqt yo'q
    from datetime import timedelta, timezone
    TZ = timezone(timedelta(hours=5))

router = Router()


def is_admin(uid):
    return uid in ADMIN_IDS


def staff_chats():
    chats = list(ADMIN_IDS)
    if ORDERS_CHAT_ID:
        chats.insert(0, ORDERS_CHAT_ID)
    return chats


def som(n):
    return f"{int(n):,}".replace(",", " ") + " so‘m"


def esc(s):
    return (str(s or "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ikb(rows):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row]
                                                 for row in rows])


def rkb(rows, one_time=False):
    return ReplyKeyboardMarkup(keyboard=[[b if isinstance(b, KeyboardButton) else KeyboardButton(text=b)
                                          for b in row] for row in rows],
                               resize_keyboard=True, one_time_keyboard=one_time)


# ======================= tugmalar matni =======================
B_MENU, B_CART, B_BOOK, B_ORDERS, B_CONTACT, B_ADMIN = (
    "🍽 Menyu", "🛒 Savat", "📅 Stol band qilish", "📦 Buyurtmalarim", "📞 Aloqa", "⚙️ Admin panel")
B_CANCEL, B_SKIP = "❌ Bekor qilish", "➡️ O‘tkazib yuborish"
B_WAITER, B_BILL, B_LEAVE = "🙋 Ofitsiantni chaqirish", "🧾 Hisobni so‘rash", "🚪 Stoldan chiqish"


def main_kb(uid):
    if db.user_table(uid):
        rows = [[B_MENU, B_CART], [B_WAITER, B_BILL], [B_ORDERS, B_LEAVE]]
    else:
        rows = [[B_MENU, B_CART], [B_BOOK, B_ORDERS], [B_CONTACT]]
    if is_admin(uid):
        rows.append([B_ADMIN])
    return rkb(rows)


CANCEL_KB = rkb([[B_CANCEL]])
PHONE_KB = rkb([[KeyboardButton(text="📱 Raqamimni yuborish", request_contact=True)], [B_CANCEL]])
PHONE_RE = re.compile(r"^\+?\d[\d\s\-()]{7,16}$")
TIME_RE = re.compile(r"^([01]?\d|2[0-3])[:.]([0-5]\d)$")


# ======================= umumiy =======================
@router.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    arg = (m.text or "").split(maxsplit=1)[1:] or [""]
    tm = re.fullmatch(r"table_(\d{1,3})", arg[0])
    if tm:
        n = int(tm.group(1))
        limit = int(db.get_setting("tables") or 0)
        if n < 1 or (limit and n > limit):
            return await m.answer("Bu stol raqami topilmadi. Ofitsiantga murojaat qiling.",
                                  reply_markup=main_kb(m.from_user.id))
        db.set_user_table(m.from_user.id, n)
        return await m.answer(f"Assalomu alaykum! <b>{esc(NAME)}</b>ga xush kelibsiz 👋\n\n"
                              f"🪑 Siz <b>{n}-stol</b>dasiz.\n"
                              "🍽 Menyudan tanlang — buyurtma to‘g‘ridan-to‘g‘ri oshxonaga boradi va "
                              "stolingizga olib kelinadi. Manzil ham, telefon ham shart emas.\n\n"
                              "🙋 Ofitsiant kerak bo‘lsa yoki 🧾 hisobni so‘ramoqchi bo‘lsangiz — pastdagi tugmalar.",
                              reply_markup=main_kb(m.from_user.id))
    await m.answer(f"Assalomu alaykum! <b>{esc(NAME)}</b> botiga xush kelibsiz 👋\n\n"
                   "Bu yerda taom buyurtma qilishingiz yoki stol band qilishingiz mumkin.",
                   reply_markup=main_kb(m.from_user.id))


@router.message(Command("chatid"))
async def chat_id(m: Message):
    await m.answer(f"Bu chat ID: <code>{m.chat.id}</code>\nSizning ID: <code>{m.from_user.id}</code>")


@router.message(F.text == B_CANCEL)
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Bekor qilindi.", reply_markup=main_kb(m.from_user.id))


@router.message(F.text == B_CONTACT)
async def contact(m: Message):
    await m.answer(db.get_setting("contact"))


# ======================= menyu =======================
def categories_kb():
    cats = db.categories()
    return ikb([[(c["name"], f"cat:{c['id']}")] for c in cats]) if cats else None


@router.message(F.text == B_MENU)
async def show_menu(m: Message):
    kb = categories_kb()
    if not kb:
        return await m.answer("Menyu hali to‘ldirilmagan.")
    await m.answer("Bo‘limni tanlang 👇", reply_markup=kb)


async def replace(cb: CallbackQuery, text, kb=None, photo=None):
    """Xabarni yangisi bilan almashtiradi (rasm ↔ matn o'tishlari uchun)."""
    try:
        await cb.message.delete()
    except Exception:
        pass
    if photo:
        await cb.message.answer_photo(photo, caption=text, reply_markup=kb)
    else:
        await cb.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "cats")
async def cb_cats(cb: CallbackQuery):
    kb = categories_kb()
    await replace(cb, "Bo‘limni tanlang 👇" if kb else "Menyu hali to‘ldirilmagan.", kb)
    await cb.answer()


@router.callback_query(F.data.startswith("cat:"))
async def cb_category(cb: CallbackQuery):
    cat_id = int(cb.data.split(":")[1])
    c, its = db.category(cat_id), db.items(cat_id, only_available=True)
    if not c:
        return await cb.answer("Bo‘lim topilmadi", show_alert=True)
    rows = [[(f"{i['name']} — {som(i['price'])}", f"item:{i['id']}")] for i in its]
    rows.append([("⬅️ Bo‘limlar", "cats"), ("🛒 Savat", "cart")])
    await replace(cb, f"<b>{esc(c['name'])}</b>" + ("" if its else "\n\nHozircha bu bo‘limda taom yo‘q."), ikb(rows))
    await cb.answer()


def item_card(it, uid):
    q = db.cart_qty(uid, it["id"])
    text = f"<b>{esc(it['name'])}</b>\n"
    if it["descr"]:
        text += f"{esc(it['descr'])}\n"
    text += f"\n💰 {som(it['price'])}"
    kb = ikb([[("➖", f"q:{it['id']}:-1"), (f"Savatda: {q}", "noop"), ("➕", f"q:{it['id']}:1")],
              [("⬅️ Orqaga", f"cat:{it['cat_id']}"), ("🛒 Savat", "cart")]])
    return text, kb


@router.callback_query(F.data.startswith("item:"))
async def cb_item(cb: CallbackQuery):
    it = db.item(int(cb.data.split(":")[1]))
    if not it or not it["available"]:
        return await cb.answer("Bu taom hozir mavjud emas", show_alert=True)
    text, kb = item_card(it, cb.from_user.id)
    await replace(cb, text, kb, photo=it["photo"])
    await cb.answer()


@router.callback_query(F.data.startswith("q:"))
async def cb_qty(cb: CallbackQuery):
    _, item_id, delta = cb.data.split(":")
    it = db.item(int(item_id))
    if not it or not it["available"]:
        return await cb.answer("Bu taom hozir mavjud emas", show_alert=True)
    db.cart_add(cb.from_user.id, it["id"], int(delta))
    _, kb = item_card(it, cb.from_user.id)
    try:
        await cb.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass
    await cb.answer("Savatga qo‘shildi ✅" if int(delta) > 0 else "Kamaytirildi")


@router.callback_query(F.data == "noop")
async def cb_noop(cb: CallbackQuery):
    await cb.answer()


# ======================= savat =======================
def cart_view(uid):
    rows = db.cart(uid)
    if not rows:
        return "🛒 Savatingiz bo‘sh.", ikb([[("🍽 Menyu", "cats")]])
    lines, total, kb = ["🛒 <b>Savatingiz:</b>\n"], 0, []
    for r in rows:
        mark = "" if r["available"] else " ⛔ (tugagan)"
        lines.append(f"• {esc(r['name'])} × {r['qty']} = {som(r['price'] * r['qty'])}{mark}")
        if r["available"]:
            total += r["price"] * r["qty"]
        kb.append([("➖", f"cq:{r['id']}:-1"), (f"{r['name']} × {r['qty']}", "noop"), ("➕", f"cq:{r['id']}:1")])
    lines.append(f"\n<b>Jami: {som(total)}</b>")
    fee = int(db.get_setting("delivery_fee") or 0)
    if fee:
        lines.append(f"(yetkazib berish: +{som(fee)})")
    kb.append([("🗑 Tozalash", "cclear"), ("🍽 Menyu", "cats")])
    kb.append([("✅ Buyurtma berish", "checkout")])
    return "\n".join(lines), ikb(kb)


@router.message(F.text == B_CART)
async def show_cart(m: Message):
    text, kb = cart_view(m.from_user.id)
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data == "cart")
async def cb_cart(cb: CallbackQuery):
    text, kb = cart_view(cb.from_user.id)
    await replace(cb, text, kb)
    await cb.answer()


@router.callback_query(F.data.startswith("cq:"))
async def cb_cart_qty(cb: CallbackQuery):
    _, item_id, delta = cb.data.split(":")
    db.cart_add(cb.from_user.id, int(item_id), int(delta))
    text, kb = cart_view(cb.from_user.id)
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except Exception:
        pass
    await cb.answer()


@router.callback_query(F.data == "cclear")
async def cb_cart_clear(cb: CallbackQuery):
    db.cart_clear(cb.from_user.id)
    text, kb = cart_view(cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)
    await cb.answer("Savat tozalandi")


# ======================= buyurtma berish =======================
class Checkout(StatesGroup):
    kind = State()
    address = State()
    pickup_time = State()
    phone = State()
    comment = State()
    receipt = State()


B_DELIVERY, B_PICKUP = "🚚 Yetkazib berish", "🏃 Olib ketish"
PICKUP_TIMES = ["⏱ Imkon qadar tez", "30 daqiqadan keyin", "1 soatdan keyin"]


def cart_summary(uid):
    rows = [r for r in db.cart(uid) if r["available"]]
    items = [[r["name"], r["price"], r["qty"]] for r in rows]
    return items, sum(p * q for _, p, q in items)


@router.callback_query(F.data == "checkout")
async def cb_checkout(cb: CallbackQuery, state: FSMContext):
    items, _ = cart_summary(cb.from_user.id)
    if not items:
        return await cb.answer("Savat bo‘sh", show_alert=True)
    await state.clear()
    tbl = db.user_table(cb.from_user.id)
    if tbl:
        await state.update_data(kind="table", table_no=tbl[0], phone="")
        await state.set_state(Checkout.comment)
        await cb.message.answer(f"🪑 {tbl[0]}-stol uchun buyurtma.\n💬 Izoh bormi? (masalan: piyozsiz, achchiq bo‘lmasin)",
                                reply_markup=rkb([[B_SKIP], [B_CANCEL]]))
        return await cb.answer()
    await state.set_state(Checkout.kind)
    await cb.message.answer("Buyurtmani qanday olasiz?", reply_markup=rkb([[B_DELIVERY, B_PICKUP], [B_CANCEL]]))
    await cb.answer()


@router.message(Checkout.kind, F.text.in_({B_DELIVERY, B_PICKUP}))
async def co_kind(m: Message, state: FSMContext):
    if m.text == B_DELIVERY:
        await state.update_data(kind="delivery")
        await state.set_state(Checkout.address)
        await m.answer("📍 Lokatsiyangizni yuboring yoki manzilni yozing:",
                       reply_markup=rkb([[KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)],
                                         [B_CANCEL]]))
    else:
        await state.update_data(kind="pickup")
        await state.set_state(Checkout.pickup_time)
        await m.answer("Qachon olib ketasiz? Tanlang yoki vaqtni yozing (masalan 13:30):",
                       reply_markup=rkb([[PICKUP_TIMES[0]], PICKUP_TIMES[1:], [B_CANCEL]]))


@router.message(Checkout.kind)
async def co_kind_bad(m: Message):
    await m.answer("Iltimos, pastdagi tugmalardan birini tanlang.")


@router.message(Checkout.address, F.location)
async def co_location(m: Message, state: FSMContext):
    await state.update_data(lat=m.location.latitude, lon=m.location.longitude, address="📍 Lokatsiya yuborildi")
    await ask_phone(m, state)


@router.message(Checkout.address, F.text)
async def co_address(m: Message, state: FSMContext):
    if len(m.text) < 5:
        return await m.answer("Manzilni to‘liqroq yozing (ko‘cha, uy, mo‘ljal).")
    await state.update_data(address=m.text, lat=None, lon=None)
    await ask_phone(m, state)


@router.message(Checkout.pickup_time, F.text)
async def co_pickup_time(m: Message, state: FSMContext):
    t = m.text.strip()
    if t not in PICKUP_TIMES and not TIME_RE.match(t):
        return await m.answer("Vaqtni 13:30 ko‘rinishida yozing yoki tugmani tanlang.")
    await state.update_data(pickup_time=t.replace(".", ":"))
    await ask_phone(m, state)


async def ask_phone(m: Message, state: FSMContext):
    await state.set_state(Checkout.phone)
    await m.answer("📱 Telefon raqamingizni yuboring:", reply_markup=PHONE_KB)


def read_phone(m: Message):
    if m.contact:
        return m.contact.phone_number
    if m.text and PHONE_RE.match(m.text.strip()):
        return m.text.strip()
    return None


@router.message(Checkout.phone)
async def co_phone(m: Message, state: FSMContext):
    phone = read_phone(m)
    if not phone:
        return await m.answer("Raqamni +998 90 123 45 67 ko‘rinishida yozing yoki tugmani bosing.")
    await state.update_data(phone=phone)
    await state.set_state(Checkout.comment)
    await m.answer("💬 Izoh bormi? (masalan: piyozsiz, 2-qavat, domofon 15)",
                   reply_markup=rkb([[B_SKIP], [B_CANCEL]]))


@router.message(Checkout.comment, F.text)
async def co_comment(m: Message, state: FSMContext):
    await state.update_data(comment="" if m.text == B_SKIP else m.text)
    data = await state.get_data()
    items, subtotal = cart_summary(m.from_user.id)
    if not items:
        await state.clear()
        return await m.answer("Savatingiz bo‘sh bo‘lib qoldi.", reply_markup=main_kb(m.from_user.id))
    fee = int(db.get_setting("delivery_fee") or 0) if data["kind"] == "delivery" else 0
    total = subtotal + fee
    await state.update_data(total=total, fee=fee)
    if data["kind"] == "table":
        return await finish_order(m, state, receipt=None)
    lines = ["🧾 <b>Buyurtmangiz:</b>\n"] + [f"• {esc(n)} × {q} = {som(p * q)}" for n, p, q in items]
    if fee:
        lines.append(f"• Yetkazib berish = {som(fee)}")
    lines.append(f"\n<b>Jami: {som(total)}</b>")
    card = db.get_setting("card")
    if card:
        owner = db.get_setting("card_owner")
        lines.append(f"\n💳 To‘lov uchun karta:\n<code>{esc(card)}</code>" + (f"\n({esc(owner)})" if owner else ""))
        lines.append(f"\nIltimos, <b>{som(total)}</b> o‘tkazing va <b>to‘lov chekining rasmini (skrinshot)</b> "
                     "shu yerga yuboring 👇")
        await state.set_state(Checkout.receipt)
        await m.answer("\n".join(lines), reply_markup=CANCEL_KB)
    else:
        await m.answer("\n".join(lines))
        await finish_order(m, state, receipt=None)


@router.message(Checkout.receipt, F.photo)
async def co_receipt(m: Message, state: FSMContext):
    await finish_order(m, state, receipt=m.photo[-1].file_id)


@router.message(Checkout.receipt, F.document)
async def co_receipt_doc(m: Message, state: FSMContext):
    await finish_order(m, state, receipt="doc:" + m.document.file_id)


@router.message(Checkout.receipt)
async def co_receipt_bad(m: Message):
    await m.answer("Iltimos, to‘lov chekining rasmini yuboring.")


async def finish_order(m: Message, state: FSMContext, receipt):
    data = await state.get_data()
    items, subtotal = cart_summary(m.from_user.id)
    if not items:
        await state.clear()
        return await m.answer("Savatingiz bo‘sh.", reply_markup=main_kb(m.from_user.id))
    fee = data.get("fee", 0)
    oid = db.create_order(
        user_id=m.from_user.id, user_name=m.from_user.full_name, kind=data["kind"], items=items,
        subtotal=subtotal, delivery_fee=fee, total=subtotal + fee, address=data.get("address"),
        lat=data.get("lat"), lon=data.get("lon"), pickup_time=data.get("pickup_time"), phone=data.get("phone", ""),
        comment=data.get("comment"), receipt=receipt, status="pay_check" if receipt else "new",
        table_no=data.get("table_no"))
    db.cart_clear(m.from_user.id)
    await state.clear()
    if data["kind"] == "table":
        await m.answer(f"✅ Buyurtma #{oid} oshxonaga yuborildi! 👨‍🍳\nTayyor bo‘lgach, {data['table_no']}-stolga "
                       "olib kelamiz. Holatini shu yerda ko‘rib turasiz.", reply_markup=main_kb(m.from_user.id))
        return await post_order(m.bot, oid)
    await m.answer(f"✅ Buyurtmangiz qabul qilindi! Raqami: <b>#{oid}</b>\n\n"
                   + ("To‘lovingiz tekshirilgach, holat haqida shu yerga xabar beramiz."
                      if receipt else "Tez orada siz bilan bog‘lanamiz."),
                   reply_markup=main_kb(m.from_user.id))
    await post_order(m.bot, oid)


# ======================= stol rejimi: ofitsiant, hisob =======================
CALL_COOLDOWN = 60          # bir stol bir xil chaqiruvni 60 soniyada bir marta yubora oladi
_last_call = {}


async def table_call(m: Message, kind):
    tbl = db.user_table(m.from_user.id)
    if not tbl:
        return await m.answer("Stol rejimi tugagan. Stoldagi QR-kodni qayta skanerlang.",
                              reply_markup=main_kb(m.from_user.id))
    n, since = tbl
    key = (m.from_user.id, kind)
    now = dt.datetime.now().timestamp()
    if now - _last_call.get(key, 0) < CALL_COOLDOWN:
        return await m.answer("⏳ So‘rovingiz yuborilgan, ofitsiant tez orada keladi.")
    _last_call[key] = now
    if kind == "waiter":
        text = f"🙋 <b>STOL {n}</b> — ofitsiant chaqirilmoqda!"
        reply = "🙋 Ofitsiant chaqirildi, hozir keladi!"
    else:
        orders = db.table_orders(m.from_user.id, n, since)
        total = sum(o["total"] for o in orders)
        lines = [f"🧾 <b>STOL {n}</b> — hisob so‘ramoqda"]
        lines += [f"• #{o['id']}: {som(o['total'])}" for o in orders]
        lines.append(f"<b>Jami (bot orqali): {som(total)}</b>" if orders else "Bot orqali buyurtma yo‘q.")
        text = "\n".join(lines)
        reply = (f"🧾 Hisob so‘raldi. Bot orqali buyurtmalaringiz: <b>{som(total)}</b>\n"
                 "Ofitsiant hisobni olib keladi. Naqd yoki karta orqali to‘lashingiz mumkin."
                 if orders else "🧾 Hisob so‘raldi, ofitsiant hozir keladi.")
    kb = ikb([[("✅ Boryapman", f"wc:{m.from_user.id}:{n}")]])
    for chat in staff_chats():
        try:
            await m.bot.send_message(chat, text, reply_markup=kb)
        except Exception as e:
            logging.warning("Chaqiruvni %s ga yuborib bo‘lmadi: %s", chat, e)
    await m.answer(reply)


@router.message(F.text == B_WAITER)
async def call_waiter(m: Message):
    await table_call(m, "waiter")


@router.message(F.text == B_BILL)
async def ask_bill(m: Message):
    await table_call(m, "bill")


@router.message(F.text == B_LEAVE)
async def leave_table(m: Message, state: FSMContext):
    await state.clear()
    db.clear_user_table(m.from_user.id)
    await m.answer("Tashrifingiz uchun rahmat! 😊 Yana kutib qolamiz.", reply_markup=main_kb(m.from_user.id))


@router.callback_query(F.data.startswith("wc:"))
async def cb_waiter_coming(cb: CallbackQuery):
    if not can_manage(cb):
        return await cb.answer("Ruxsat yo‘q", show_alert=True)
    _, uid, n = cb.data.split(":")
    try:
        await cb.message.edit_text((cb.message.html_text or cb.message.text or "")
                                   + f"\n\n✅ {esc(cb.from_user.full_name)} boryapti")
    except Exception:
        pass
    try:
        await cb.bot.send_message(int(uid), f"🏃 Ofitsiant {n}-stolga kelyapti!")
    except Exception:
        pass
    await cb.answer("Mijozga xabar berildi")


# ======================= buyurtma holatlari =======================
STATUS = {
    "new": "🆕 Yangi",
    "pay_check": "💳 To‘lov tekshirilmoqda",
    "accepted": "👨‍🍳 Qabul qilindi, tayyorlanmoqda",
    "on_way": "🚚 Yo‘lda",
    "ready": "🛍 Tayyor, olib ketishingiz mumkin",
    "served": "🍽 Stolga olib borildi",
    "done": "🎉 Yakunlandi",
    "rejected": "❌ Bekor qilindi",
}
CUSTOMER_MSG = {
    "accepted": "✅ To‘lovingiz tasdiqlandi! Buyurtma #{id} tayyorlanmoqda 👨‍🍳",
    "on_way": "🚚 Buyurtma #{id} yo‘lga chiqdi!",
    "ready": "🛍 Buyurtma #{id} tayyor! Olib ketishingiz mumkin.",
    "done": "🎉 Buyurtma #{id} yakunlandi. Yoqimli ishtaha! Yana kutib qolamiz 😊",
    "served": "🍽 Buyurtma #{id} stolingizga olib borildi. Yoqimli ishtaha! 😊",
    "rejected": "❌ Buyurtma #{id} bekor qilindi. Savollar bo‘lsa, biz bilan bog‘laning: " + "{contact}",
}


def order_text(o):
    items = json.loads(o["items"])
    if o["kind"] == "table":
        lines = [f"🪑🪑 <b>STOL {o['table_no']}</b> 🪑🪑", f"<b>Buyurtma #{o['id']}</b> — zalda",
                 f"Holat: <b>{STATUS.get(o['status'], o['status'])}</b>\n"]
        lines += [f"• {esc(n)} × {q} = {som(p * q)}" for n, p, q in items]
        lines.append(f"<b>Jami: {som(o['total'])}</b>")
        if o["comment"]:
            lines.append(f"💬 {esc(o['comment'])}")
        return "\n".join(lines)
    kind = "🚚 Yetkazib berish" if o["kind"] == "delivery" else "🏃 Olib ketish"
    lines = [f"<b>Buyurtma #{o['id']}</b> — {kind}", f"Holat: <b>{STATUS.get(o['status'], o['status'])}</b>\n"]
    lines += [f"• {esc(n)} × {q} = {som(p * q)}" for n, p, q in items]
    if o["delivery_fee"]:
        lines.append(f"• Yetkazib berish = {som(o['delivery_fee'])}")
    lines.append(f"<b>Jami: {som(o['total'])}</b>\n")
    lines.append(f"👤 {esc(o['user_name'])}  📱 {esc(o['phone'])}")
    if o["kind"] == "delivery":
        lines.append(f"📍 {esc(o['address'])}")
    else:
        lines.append(f"⏰ Olib ketish: {esc(o['pickup_time'])}")
    if o["comment"]:
        lines.append(f"💬 {esc(o['comment'])}")
    if not o["receipt"]:
        lines.append("💳 Chek yuborilmagan")
    return "\n".join(lines)


def order_kb(o):
    oid, s = o["id"], o["status"]
    if o["kind"] == "table":
        if s == "new":
            return ikb([[("👨‍🍳 Qabul qilindi", f"os:{oid}:accepted")], [("❌ Rad etish", f"os:{oid}:rejected")]])
        if s == "accepted":
            return ikb([[("🍽 Stolga olib borildi", f"os:{oid}:served")]])
        if s == "served":
            return ikb([[("✅ Yakunlandi", f"os:{oid}:done")]])
        return None
    if s in ("new", "pay_check"):
        return ikb([[("✅ To‘lov tasdiqlandi", f"os:{oid}:accepted")], [("❌ Rad etish", f"os:{oid}:rejected")]])
    if s == "accepted":
        nxt = ("🚚 Yo‘lga chiqdi", "on_way") if o["kind"] == "delivery" else ("🛍 Tayyor", "ready")
        return ikb([[(nxt[0], f"os:{oid}:{nxt[1]}")], [("❌ Bekor qilish", f"os:{oid}:rejected")]])
    if s in ("on_way", "ready"):
        return ikb([[("✅ Yakunlandi", f"os:{oid}:done")]])
    return None


async def post_order(bot: Bot, oid):
    o = db.order(oid)
    text, kb = order_text(o), order_kb(o)
    for chat in staff_chats():
        try:
            r = o["receipt"]
            if r and r.startswith("doc:"):
                msg = await bot.send_document(chat, r[4:], caption=text, reply_markup=kb)
            elif r:
                msg = await bot.send_photo(chat, r, caption=text, reply_markup=kb)
            else:
                msg = await bot.send_message(chat, text, reply_markup=kb)
            db.add_posted("order", oid, chat, msg.message_id)
            if o["lat"] is not None:
                await bot.send_location(chat, o["lat"], o["lon"], reply_to_message_id=msg.message_id)
        except Exception as e:
            logging.warning("Buyurtma #%s ni %s ga yuborib bo‘lmadi: %s", oid, chat, e)


async def refresh_posts(bot: Bot, kind, ref_id, text, kb, has_media):
    for chat, mid in db.posted(kind, ref_id):
        try:
            if has_media:
                await bot.edit_message_caption(chat_id=chat, message_id=mid, caption=text, reply_markup=kb)
            else:
                await bot.edit_message_text(text, chat_id=chat, message_id=mid, reply_markup=kb)
        except Exception as e:
            logging.debug("Tahrirlab bo‘lmadi: %s", e)


def can_manage(cb: CallbackQuery):
    return is_admin(cb.from_user.id) or (ORDERS_CHAT_ID and cb.message.chat.id == ORDERS_CHAT_ID)


ALLOWED = {"new": {"accepted", "rejected"}, "pay_check": {"accepted", "rejected"},
           "accepted": {"on_way", "ready", "served", "rejected"}, "on_way": {"done"}, "ready": {"done"},
           "served": {"done"}}


@router.callback_query(F.data.startswith("os:"))
async def cb_order_status(cb: CallbackQuery):
    if not can_manage(cb):
        return await cb.answer("Ruxsat yo‘q", show_alert=True)
    _, oid, new = cb.data.split(":")
    o = db.order(int(oid))
    if not o:
        return await cb.answer("Buyurtma topilmadi", show_alert=True)
    wrong_kind = ((new == "on_way" and o["kind"] != "delivery") or (new == "ready" and o["kind"] != "pickup")
                  or (new == "served" and o["kind"] != "table"))
    if new not in ALLOWED.get(o["status"], set()) or wrong_kind:
        return await cb.answer("Bu buyurtma holati allaqachon o‘zgargan", show_alert=True)
    db.set_order_status(o["id"], new)
    o = db.order(o["id"])
    text = order_text(o) + f"\n\n✍️ {esc(cb.from_user.full_name)}"
    await refresh_posts(cb.bot, "order", o["id"], text, order_kb(o), has_media=bool(o["receipt"]))
    msg = CUSTOMER_MSG.get(new)
    if o["kind"] == "table" and new == "accepted":
        msg = "👨‍🍳 Buyurtma #{id} qabul qilindi va tayyorlanmoqda!"
    if msg:
        try:
            await cb.bot.send_message(o["user_id"], msg.format(id=o["id"], contact=db.get_setting("contact")))
        except Exception:
            pass
    await cb.answer(STATUS[new])


@router.message(F.text == B_ORDERS)
async def my_orders(m: Message):
    orders = db.user_orders(m.from_user.id)
    if not orders:
        return await m.answer("Sizda hali buyurtmalar yo‘q.")
    lines = ["📦 <b>Oxirgi buyurtmalaringiz:</b>\n"]
    for o in orders:
        d = dt.datetime.fromtimestamp(o["created"], TZ).strftime("%d.%m %H:%M")
        lines.append(f"#{o['id']} · {d} · {som(o['total'])}\n   {STATUS.get(o['status'], o['status'])}")
    await m.answer("\n".join(lines))


# ======================= stol band qilish =======================
class Booking(StatesGroup):
    day = State()
    time = State()
    people = State()
    name = State()
    phone = State()


def day_options():
    today = dt.datetime.now(TZ).date()
    names = ["Bugun", "Ertaga", "Indinga"]
    return {f"{names[i]} ({(today + dt.timedelta(days=i)).strftime('%d.%m')})":
            (today + dt.timedelta(days=i)).strftime("%d.%m.%Y") for i in range(3)}


PEOPLE = ["1–2", "3–4", "5–6", "7–10", "10+"]


@router.message(F.text == B_BOOK)
async def bk_start(m: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Booking.day)
    opts = list(day_options())
    await m.answer("📅 Qaysi kunga stol band qilasiz?", reply_markup=rkb([[o] for o in opts] + [[B_CANCEL]]))


@router.message(Booking.day, F.text)
async def bk_day(m: Message, state: FSMContext):
    opts = day_options()
    if m.text not in opts:
        return await m.answer("Iltimos, tugmalardan birini tanlang.")
    await state.update_data(day=opts[m.text])
    await state.set_state(Booking.time)
    await m.answer("⏰ Soat nechaga? (masalan 19:00)", reply_markup=rkb([["12:00", "13:00", "18:00"],
                                                                        ["19:00", "20:00", "21:00"], [B_CANCEL]]))


@router.message(Booking.time, F.text)
async def bk_time(m: Message, state: FSMContext):
    mt = TIME_RE.match(m.text.strip())
    if not mt:
        return await m.answer("Vaqtni 19:00 ko‘rinishida yozing.")
    t = f"{int(mt.group(1)):02d}:{mt.group(2)}"
    data = await state.get_data()
    when = dt.datetime.strptime(f"{data['day']} {t}", "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
    if when < dt.datetime.now(TZ):
        return await m.answer("Bu vaqt o‘tib ketgan. Boshqa vaqtni yozing.")
    await state.update_data(time=t)
    await state.set_state(Booking.people)
    await m.answer("👥 Necha kishi bo‘lasiz?", reply_markup=rkb([PEOPLE[:3], PEOPLE[3:], [B_CANCEL]]))


@router.message(Booking.people, F.text)
async def bk_people(m: Message, state: FSMContext):
    if m.text not in PEOPLE and not m.text.strip().isdigit():
        return await m.answer("Tugmani tanlang yoki sonini yozing.")
    await state.update_data(people=m.text.strip())
    await state.set_state(Booking.name)
    await m.answer("👤 Ismingiz?", reply_markup=rkb([[m.from_user.first_name or "—"], [B_CANCEL]]))


@router.message(Booking.name, F.text)
async def bk_name(m: Message, state: FSMContext):
    await state.update_data(name=m.text.strip()[:60])
    await state.set_state(Booking.phone)
    await m.answer("📱 Telefon raqamingiz?", reply_markup=PHONE_KB)


@router.message(Booking.phone)
async def bk_phone(m: Message, state: FSMContext):
    phone = read_phone(m)
    if not phone:
        return await m.answer("Raqamni +998 90 123 45 67 ko‘rinishida yozing yoki tugmani bosing.")
    data = await state.get_data()
    bid = db.create_booking(user_id=m.from_user.id, day=data["day"], time=data["time"], people=data["people"],
                            name=data["name"], phone=phone, status="new")
    await state.clear()
    await m.answer(f"✅ So‘rovingiz yuborildi! Bron #{bid}\n"
                   f"📅 {data['day']}, ⏰ {data['time']}, 👥 {data['people']} kishi\n\n"
                   "Oshxona tasdiqlagach, shu yerga xabar keladi.", reply_markup=main_kb(m.from_user.id))
    b = db.booking(bid)
    for chat in staff_chats():
        try:
            msg = await m.bot.send_message(chat, booking_text(b), reply_markup=booking_kb(b))
            db.add_posted("booking", bid, chat, msg.message_id)
        except Exception as e:
            logging.warning("Bron #%s ni %s ga yuborib bo‘lmadi: %s", bid, chat, e)


B_STATUS = {"new": "🆕 Yangi", "confirmed": "✅ Tasdiqlandi", "rejected": "❌ Joy yo‘q"}


def booking_text(b):
    return (f"📅 <b>Stol bron #{b['id']}</b>\nHolat: <b>{B_STATUS[b['status']]}</b>\n\n"
            f"Kun: {b['day']}\nVaqt: {b['time']}\nKishi: {esc(b['people'])}\n"
            f"👤 {esc(b['name'])}  📱 {esc(b['phone'])}")


def booking_kb(b):
    if b["status"] != "new":
        return None
    return ikb([[("✅ Tasdiqlash", f"bs:{b['id']}:confirmed"), ("❌ Joy yo‘q", f"bs:{b['id']}:rejected")]])


@router.callback_query(F.data.startswith("bs:"))
async def cb_booking_status(cb: CallbackQuery):
    if not can_manage(cb):
        return await cb.answer("Ruxsat yo‘q", show_alert=True)
    _, bid, new = cb.data.split(":")
    b = db.booking(int(bid))
    if not b or b["status"] != "new":
        return await cb.answer("Bu bron allaqachon ko‘rib chiqilgan", show_alert=True)
    db.set_booking_status(b["id"], new)
    b = db.booking(b["id"])
    await refresh_posts(cb.bot, "booking", b["id"], booking_text(b) + f"\n\n✍️ {esc(cb.from_user.full_name)}",
                        None, has_media=False)
    txt = (f"✅ Bron #{b['id']} tasdiqlandi! {b['day']}, soat {b['time']} da kutamiz 😊" if new == "confirmed"
           else f"😔 Kechirasiz, {b['day']} soat {b['time']} ga bo‘sh joy yo‘q. Boshqa vaqtni tanlab ko‘ring.")
    try:
        await cb.bot.send_message(b["user_id"], txt)
    except Exception:
        pass
    await cb.answer(B_STATUS[new])


# ======================= admin panel =======================
class Adm(StatesGroup):
    cat_name = State()
    cat_rename = State()
    item_name = State()
    item_price = State()
    item_descr = State()
    item_photo = State()
    edit_price = State()
    edit_name = State()
    edit_photo = State()
    card = State()
    card_owner = State()
    fee = State()
    contact = State()
    tables = State()


def admin_home():
    fee = int(db.get_setting("delivery_fee") or 0)
    card = db.get_setting("card") or "kiritilmagan"
    tables = int(db.get_setting("tables") or 0)
    text = (f"⚙️ <b>Admin panel</b>\n\n💳 Karta: <code>{esc(card)}</code>\n🚚 Yetkazish narxi: {som(fee)}\n"
            f"🪑 Stollar: {tables or 'kiritilmagan'}")
    return text, ikb([[("📂 Bo‘limlar", "a:cats"), ("🍲 Taomlar", "a:items")],
                      [("💳 Karta", "a:card"), ("🚚 Yetkazish narxi", "a:fee")],
                      [("📞 Aloqa matni", "a:contact"), ("🪑 Stollar va QR", "a:tables")]])


@router.message(Command("admin"))
@router.message(F.text == B_ADMIN)
async def adm_home(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        return
    await state.clear()
    text, kb = admin_home()
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("a:"))
async def adm_cb(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("Ruxsat yo‘q", show_alert=True)
    parts = cb.data.split(":")
    act = parts[1]
    arg = int(parts[2]) if len(parts) > 2 and parts[2].lstrip("-").isdigit() else None
    await cb.answer()

    if act == "home":
        text, kb = admin_home()
        return await replace(cb, text, kb)

    if act == "cats":
        rows = [[(f"📂 {c['name']}", f"a:cat:{c['id']}")] for c in db.categories()]
        rows += [[("➕ Bo‘lim qo‘shish", "a:addcat")], [("⬅️ Orqaga", "a:home")]]
        return await replace(cb, "📂 <b>Bo‘limlar</b>", ikb(rows))
    if act == "addcat":
        await state.set_state(Adm.cat_name)
        return await cb.message.answer("Yangi bo‘lim nomini yozing (masalan: 🍲 Birinchi taomlar):",
                                       reply_markup=CANCEL_KB)
    if act == "cat":
        c = db.category(arg)
        if not c:
            return
        n = len(db.items(arg))
        return await replace(cb, f"📂 <b>{esc(c['name'])}</b>\nTaomlar soni: {n}",
                             ikb([[("✏️ Nomini o‘zgartirish", f"a:rencat:{arg}")],
                                  [("🗑 O‘chirish", f"a:delcat:{arg}")], [("⬅️ Orqaga", "a:cats")]]))
    if act == "rencat":
        await state.set_state(Adm.cat_rename)
        await state.update_data(cat_id=arg)
        return await cb.message.answer("Yangi nomni yozing:", reply_markup=CANCEL_KB)
    if act == "delcat":
        return await replace(cb, "⚠️ Bo‘lim va undagi <b>barcha taomlar</b> o‘chiriladi. Ishonchingiz komilmi?",
                             ikb([[("🗑 Ha, o‘chirish", f"a:delcat2:{arg}"), ("⬅️ Yo‘q", f"a:cat:{arg}")]]))
    if act == "delcat2":
        db.delete_category(arg)
        return await replace(cb, "✅ O‘chirildi.", ikb([[("⬅️ Bo‘limlar", "a:cats")]]))

    if act == "items":
        cats = db.categories()
        if not cats:
            return await replace(cb, "Avval bo‘lim qo‘shing.", ikb([[("📂 Bo‘limlar", "a:cats")]]))
        rows = [[(c["name"], f"a:icat:{c['id']}")] for c in cats] + [[("⬅️ Orqaga", "a:home")]]
        return await replace(cb, "🍲 Qaysi bo‘lim taomlari?", ikb(rows))
    if act == "icat":
        rows = [[(("✅ " if i["available"] else "⛔ ") + f"{i['name']} — {som(i['price'])}", f"a:it:{i['id']}")]
                for i in db.items(arg)]
        rows += [[("➕ Taom qo‘shish", f"a:additem:{arg}")], [("⬅️ Orqaga", "a:items")]]
        return await replace(cb, f"🍲 <b>{esc(db.category(arg)['name'])}</b>\n✅ bor · ⛔ tugagan", ikb(rows))
    if act == "additem":
        await state.set_state(Adm.item_name)
        await state.update_data(cat_id=arg)
        return await cb.message.answer("Taom nomini yozing:", reply_markup=CANCEL_KB)
    if act == "it":
        return await show_admin_item(cb, arg)
    if act == "toggle":
        it = db.item(arg)
        db.update_item(arg, available=0 if it["available"] else 1)
        return await show_admin_item(cb, arg)
    if act in ("eprice", "ename", "ephoto"):
        st = {"eprice": Adm.edit_price, "ename": Adm.edit_name, "ephoto": Adm.edit_photo}[act]
        await state.set_state(st)
        await state.update_data(item_id=arg)
        ask = {"eprice": "Yangi narxni yozing (faqat raqam, masalan 35000):",
               "ename": "Yangi nomni yozing:", "ephoto": "Yangi rasmni yuboring:"}[act]
        return await cb.message.answer(ask, reply_markup=CANCEL_KB)
    if act == "delit":
        return await replace(cb, "⚠️ Taomni o‘chirasizmi?",
                             ikb([[("🗑 Ha", f"a:delit2:{arg}"), ("⬅️ Yo‘q", f"a:it:{arg}")]]))
    if act == "delit2":
        it = db.item(arg)
        db.delete_item(arg)
        return await replace(cb, "✅ O‘chirildi.", ikb([[("⬅️ Orqaga", f"a:icat:{it['cat_id']}" if it else "a:items")]]))

    if act == "card":
        await state.set_state(Adm.card)
        return await cb.message.answer("💳 Karta raqamini yozing (masalan 8600 1234 5678 9012):",
                                       reply_markup=CANCEL_KB)
    if act == "fee":
        await state.set_state(Adm.fee)
        return await cb.message.answer("🚚 Yetkazib berish narxini yozing (bepul bo‘lsa 0):", reply_markup=CANCEL_KB)
    if act == "tables":
        n = int(db.get_setting("tables") or 0)
        return await replace(cb, f"🪑 <b>Stollar</b>: {n or 'kiritilmagan'}\n\n"
                             "Har bir stol uchun QR karta chiqaraman: chop etib stolga qo‘ying. "
                             "Mijoz kamerani tutsa, bot shu stol raqami bilan ochiladi.",
                             ikb([[("✏️ Stollar sonini kiritish", "a:settables")]]
                                 + ([[("🖨 QR kartalarni olish", "a:qr")]] if n else [])
                                 + [[("⬅️ Orqaga", "a:home")]]))
    if act == "settables":
        await state.set_state(Adm.tables)
        return await cb.message.answer("Restoranda nechta stol bor? (raqam, masalan 12)", reply_markup=CANCEL_KB)
    if act == "qr":
        return await send_qr_cards(cb)
    if act == "contact":
        await state.set_state(Adm.contact)
        return await cb.message.answer("📞 Aloqa matnini yozing (telefon, manzil, ish vaqti):", reply_markup=CANCEL_KB)


async def show_admin_item(cb: CallbackQuery, item_id):
    it = db.item(item_id)
    if not it:
        return await replace(cb, "Taom topilmadi.", ikb([[("⬅️ Orqaga", "a:items")]]))
    text = (f"<b>{esc(it['name'])}</b>\n{esc(it['descr'])}\n\n💰 {som(it['price'])}\n"
            f"Holat: {'✅ bor' if it['available'] else '⛔ tugagan'}")
    kb = ikb([[("⛔ Tugadi deb belgilash" if it["available"] else "✅ Bor deb belgilash", f"a:toggle:{item_id}")],
              [("💰 Narx", f"a:eprice:{item_id}"), ("📝 Nom", f"a:ename:{item_id}"), ("🖼 Rasm", f"a:ephoto:{item_id}")],
              [("🗑 O‘chirish", f"a:delit:{item_id}"), ("⬅️ Orqaga", f"a:icat:{it['cat_id']}")]])
    await replace(cb, text, kb, photo=it["photo"])


def parse_price(s):
    digits = re.sub(r"[\s,.'’]|so‘m|som|sum", "", s.lower())
    return int(digits) if digits.isdigit() and 0 <= int(digits) < 100_000_000 else None


async def adm_done(m: Message, state: FSMContext, text):
    await state.clear()
    await m.answer(text, reply_markup=main_kb(m.from_user.id))
    t, kb = admin_home()
    await m.answer(t, reply_markup=kb)


ADMIN_STATES = StateFilter(*Adm.__all_states__)


@router.message(ADMIN_STATES, lambda m: not is_admin(m.from_user.id))
async def adm_guard(m: Message, state: FSMContext):
    await state.clear()


@router.message(Adm.cat_name, F.text)
async def adm_cat_name(m: Message, state: FSMContext):
    db.add_category(m.text.strip()[:60])
    await adm_done(m, state, "✅ Bo‘lim qo‘shildi.")


@router.message(Adm.cat_rename, F.text)
async def adm_cat_rename(m: Message, state: FSMContext):
    db.rename_category((await state.get_data())["cat_id"], m.text.strip()[:60])
    await adm_done(m, state, "✅ Nomi o‘zgartirildi.")


@router.message(Adm.item_name, F.text)
async def adm_item_name(m: Message, state: FSMContext):
    await state.update_data(name=m.text.strip()[:60])
    await state.set_state(Adm.item_price)
    await m.answer("Narxini yozing (faqat raqam, masalan 35000):")


@router.message(Adm.item_price, F.text)
async def adm_item_price(m: Message, state: FSMContext):
    p = parse_price(m.text)
    if p is None:
        return await m.answer("Faqat raqam yozing, masalan 35000.")
    await state.update_data(price=p)
    await state.set_state(Adm.item_descr)
    await m.answer("Qisqa tavsif yozing (masalan: 400 g, mol go‘shti bilan):", reply_markup=rkb([[B_SKIP], [B_CANCEL]]))


@router.message(Adm.item_descr, F.text)
async def adm_item_descr(m: Message, state: FSMContext):
    await state.update_data(descr="" if m.text == B_SKIP else m.text.strip()[:300])
    await state.set_state(Adm.item_photo)
    await m.answer("Taom rasmini yuboring:", reply_markup=rkb([[B_SKIP], [B_CANCEL]]))


@router.message(Adm.item_photo, F.photo | (F.text == B_SKIP))
async def adm_item_photo(m: Message, state: FSMContext):
    d = await state.get_data()
    db.add_item(d["cat_id"], d["name"], d["price"], d.get("descr", ""), m.photo[-1].file_id if m.photo else None)
    await adm_done(m, state, f"✅ «{esc(d['name'])}» qo‘shildi — {som(d['price'])}")


@router.message(Adm.edit_price, F.text)
async def adm_edit_price(m: Message, state: FSMContext):
    p = parse_price(m.text)
    if p is None:
        return await m.answer("Faqat raqam yozing, masalan 35000.")
    db.update_item((await state.get_data())["item_id"], price=p)
    await adm_done(m, state, f"✅ Narx yangilandi: {som(p)}")


@router.message(Adm.edit_name, F.text)
async def adm_edit_name(m: Message, state: FSMContext):
    db.update_item((await state.get_data())["item_id"], name=m.text.strip()[:60])
    await adm_done(m, state, "✅ Nom yangilandi.")


@router.message(Adm.edit_photo, F.photo)
async def adm_edit_photo(m: Message, state: FSMContext):
    db.update_item((await state.get_data())["item_id"], photo=m.photo[-1].file_id)
    await adm_done(m, state, "✅ Rasm yangilandi.")


@router.message(Adm.card, F.text)
async def adm_card(m: Message, state: FSMContext):
    digits = re.sub(r"\D", "", m.text)
    if len(digits) != 16:
        return await m.answer("Karta raqami 16 ta raqamdan iborat bo‘lishi kerak.")
    db.set_setting("card", " ".join(digits[i:i + 4] for i in range(0, 16, 4)))
    await state.set_state(Adm.card_owner)
    await m.answer("Karta egasining ismini yozing (masalan: Abdullayev A.):", reply_markup=rkb([[B_SKIP], [B_CANCEL]]))


@router.message(Adm.card_owner, F.text)
async def adm_card_owner(m: Message, state: FSMContext):
    db.set_setting("card_owner", "" if m.text == B_SKIP else m.text.strip()[:60])
    await adm_done(m, state, "✅ Karta saqlandi.")


@router.message(Adm.fee, F.text)
async def adm_fee(m: Message, state: FSMContext):
    p = parse_price(m.text)
    if p is None:
        return await m.answer("Faqat raqam yozing (bepul bo‘lsa 0).")
    db.set_setting("delivery_fee", p)
    await adm_done(m, state, f"✅ Yetkazish narxi: {som(p)}")


@router.message(Adm.contact, F.text)
async def adm_contact(m: Message, state: FSMContext):
    db.set_setting("contact", m.text.strip()[:1000])
    await adm_done(m, state, "✅ Aloqa matni saqlandi.")


@router.message(Adm.tables, F.text)
async def adm_tables(m: Message, state: FSMContext):
    t = m.text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 200:
        return await m.answer("1 dan 200 gacha raqam yozing.")
    db.set_setting("tables", int(t))
    await adm_done(m, state, f"✅ Stollar soni: {t}. Endi «🪑 Stollar va QR» → «🖨 QR kartalarni olish».")


async def send_qr_cards(cb: CallbackQuery):
    n = int(db.get_setting("tables") or 0)
    me = await cb.bot.get_me()
    await cb.message.answer(f"🖨 {n} ta QR karta tayyorlanmoqda... Har birini A6 yoki A5 qog‘ozga chop eting.")
    files = [InputMediaDocument(media=BufferedInputFile(qr_cards.make_card(me.username, i, NAME), f"stol_{i}.png"))
             for i in range(1, n + 1)]
    for k in range(0, len(files), 10):
        await cb.bot.send_media_group(cb.message.chat.id, files[k:k + 10])
    links = [f"{i}: <code>{qr_cards.table_link(me.username, i)}</code>" for i in range(1, n + 1)]
    for k in range(0, len(links), 40):
        head = "📲 NFC stikerlar uchun havolalar (stikerga «URL» sifatida yozing):\n" if k == 0 else ""
        await cb.message.answer(head + "\n".join(links[k:k + 40]))


@router.message(ADMIN_STATES)
async def adm_wrong(m: Message):
    await m.answer("Kutilgan ma'lumot emas. Qaytadan yuboring yoki «❌ Bekor qilish»ni bosing.")


@router.message(StateFilter(None))
async def fallback(m: Message):
    if m.chat.type == "private":
        await m.answer("Pastdagi menyudan tanlang 👇", reply_markup=main_kb(m.from_user.id))


# ======================= ishga tushirish =======================
async def main():
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN topilmadi: .env fayliga yozing (README ga qarang).")
    if not ADMIN_IDS:
        logging.warning("ADMIN_IDS bo‘sh — admin panel hech kimga ochilmaydi.")
    db.init()
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
