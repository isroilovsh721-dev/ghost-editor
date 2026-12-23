#!/usr/bin/env python3
"""Oshxona hisobchisi: ovozli xabardan xarajat, qarz, oylik va kassani yozib boradigan Telegram bot.

    python3 hisobchi/bot.py

Muhit o'zgaruvchilari (chatga yozilmaydi):
    HISOBCHI_BOT_TOKEN   @BotFather bergan token (kanal botidan ALOHIDA bot)
    HISOBCHI_KOD         kirish kodi: egasi t.me/<bot>?start=<kod> havolasini bir marta bosadi
    ANTHROPIC_API_KEY    gapni tushunish uchun
    ELEVENLABS_API_KEY   ovozni matnga aylantirish uchun (bo'lmasa: ovoz.py dagi bepul model)
    HISOBCHI_DB          baza fayli (standart: hisobchi/data/hisob.db)
"""
import hmac
import importlib.util
import json
import logging
import os
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

import baza
import ovoz
import tushunish

log = logging.getLogger("hisobchi")
API = "https://api.telegram.org"
MAX_ATTEMPTS = 5
MAX_VOICE_SECONDS = 600
KEYBOARD = {"resize_keyboard": True, "is_persistent": True,
            "keyboard": [["📊 Bugun", "🔔 Kimga pul berish kerak"], ["💸 Qarzlar", "👥 Oyliklar"], ["📅 Hafta", "🗓 Oy"]]}
HELP = """Assalomu alaykum! Men oshxona hisobchisiman.

Ish orasida 🎙 tugmasini bosib, oddiy gapiring:
• «Bozordan o'n kilo go'sht oldim, to'qqiz yuz ming»
• «Akmaldan ikki millionlik guruch oldim nasiyaga, juma kuni beraman»
• «Dilshodga besh yuz ming avans berdim»
• «Dilshodning oyligi besh million, har oyning beshinchisida»
• «Kassa olti million ikki yuz bo'ldi»
• «Bugun kimga pul berishim kerak?»
• «Go'sht to'qqiz yuz emas, to'qqiz yuz ellik edi»

Ertalab kimga pul berish kerakligini, kechqurun kassani o'zim eslataman."""


class TelegramError(RuntimeError):
    """Xato matnida URL bo'lmaydi: unda bot tokeni bor."""


def _token():
    return os.environ["HISOBCHI_BOT_TOKEN"].strip()


def api(method, files=None, **params):
    try:
        r = requests.post(f"{API}/bot{_token()}/{method}", timeout=70, **({"data": params, "files": files} if files else {"json": params}))
        data = r.json()
    except (requests.RequestException, ValueError) as e:
        raise TelegramError(f"{method}: {type(e).__name__}") from None
    if not data.get("ok"):
        raise TelegramError(f"{method}: {data.get('description')}")
    return data["result"]


def download(file_id):
    path = api("getFile", file_id=file_id)["file_path"]
    try:
        r = requests.get(f"{API}/file/bot{_token()}/{path}", timeout=70)
    except requests.RequestException as e:
        raise TelegramError(f"fayl: {type(e).__name__}") from None
    if r.status_code != 200:
        raise TelegramError(f"fayl: HTTP {r.status_code}")
    return r.content


def send(chat_id, text, undo_id=None):
    chunks = [text[i:i + 4000] for i in range(0, len(text), 4000)]
    for i, chunk in enumerate(chunks):
        markup = {"inline_keyboard": [[{"text": "❌ Noto'g'ri, o'chirish", "callback_data": f"undo:{undo_id}"}]]} \
            if undo_id and i == len(chunks) - 1 else KEYBOARD
        api("sendMessage", chat_id=chat_id, text=chunk, reply_markup=markup)


# ---------- hisobotlar ----------

def answer(db, what, today):
    monday = today - timedelta(days=today.weekday())
    return {
        "kun": lambda: baza.day_report(db, today),
        "hafta": lambda: baza.report(db, monday, today, f"Shu hafta ({baza.fmt_day(monday)}dan)"),
        "oy": lambda: baza.report(db, today.replace(day=1), today, baza.MONTHS[today.month - 1].capitalize()),
        "qarzlar": lambda: baza.debts_text(db, today),
        "tolovlar": lambda: baza.due_text(db, today) or "Bugun va ertaga muddati kelgan to'lov yo'q 👍",
        "oyliklar": lambda: baza.salaries_text(db, today),
    }[what]()


BUTTONS = {"📊 Bugun": "kun", "🔔 Kimga pul berish kerak": "tolovlar", "💸 Qarzlar": "qarzlar", "👥 Oyliklar": "oyliklar",
           "📅 Hafta": "hafta", "🗓 Oy": "oy"}


# ---------- kiruvchi xabarlar ----------

def is_member(db, chat_id):
    return db.execute("SELECT 1 FROM members WHERE chat_id=?", (chat_id,)).fetchone() is not None


def handle_update(db, u):
    """Tez javoblarni darhol beradi; hisobga oid xabarni bazaga qo'yadi (process keyin ishlaydi)."""
    if "callback_query" in u:
        q = u["callback_query"]
        if is_member(db, q["from"]["id"]) and q.get("data", "").startswith("undo:"):
            done = undo_message(db, int(q["data"][5:]))
            api("answerCallbackQuery", callback_query_id=q["id"], text="O'chirildi" if done else "Allaqachon o'chirilgan")
            if done and q.get("message"):
                api("editMessageText", chat_id=q["message"]["chat"]["id"], message_id=q["message"]["message_id"],
                    text="🗑 O'CHIRILDI\n\n" + q["message"].get("text", "")[:3900])
        return
    m = u.get("message")
    if not m or m["chat"]["type"] != "private":
        return
    chat_id, text = m["chat"]["id"], m.get("text", "")
    if text.startswith("/start"):
        code = text[6:].strip()
        if code and hmac.compare_digest(code.encode(), os.environ["HISOBCHI_KOD"].strip().encode()):
            with db:
                db.execute("INSERT OR IGNORE INTO members VALUES (?,?)", (chat_id, m["from"].get("first_name", "")))
        send(chat_id, HELP) if is_member(db, chat_id) else api("sendMessage", chat_id=chat_id, text="Bu shaxsiy bot. Kirish havolasini egasidan oling.")
        return
    if not is_member(db, chat_id):
        api("sendMessage", chat_id=chat_id, text="Bu shaxsiy bot. Kirish havolasini egasidan oling.")
    elif text in BUTTONS:
        send(chat_id, answer(db, BUTTONS[text], baza.business_day(baza.now())))
    elif text == "/fayl":
        send_csv(db, chat_id)
    elif text.startswith("/"):
        send(chat_id, HELP)
    elif "voice" in m and m["voice"]["duration"] > MAX_VOICE_SECONDS:
        send(chat_id, "❗️ Ovoz juda uzun, YOZILMADI. 10 daqiqadan qisqa qilib qayta yuboring.")
    elif "voice" in m or text:
        with db:
            db.execute("INSERT OR IGNORE INTO messages (chat_id, message_id, payload) VALUES (?,?,?)", (chat_id, m["message_id"], json.dumps(m)))
    else:
        send(chat_id, "Hozircha faqat ovozli xabar va matnni tushunaman 🎙")


def undo_message(db, msg_id):
    return baza.undo(db, msg_id) > 0


def send_csv(db, chat_id):
    api("sendDocument", files={"document": ("hisob.csv", baza.to_csv(db), "text/csv")}, chat_id=chat_id, caption="Hamma yozuvlar (Excel'da ochiladi)")


# ---------- hisobga yozish ----------

def process(db, row):
    """Ovoz -> matn -> yozuvlar -> javob. Yozuvlar va javob bitta tranzaksiyada saqlanadi, shuning uchun ikki marta yozilmaydi."""
    m = json.loads(row["payload"])
    today = baza.business_day(datetime.fromtimestamp(m["date"], baza.TASHKENT))  # qayta urinishda ham aytilgan kun olinadi
    ctx, allowed, people = tushunish.context(db, today, row["id"])
    text = row["text"] or m.get("text")
    if not text:
        text = ovoz.transcribe(download(m["voice"]["file_id"]), people)
        with db:
            db.execute("UPDATE messages SET text=? WHERE id=?", (text, row["id"]))
    result = tushunish.understand(text, ctx, allowed) if text else None
    with db:
        reply, undoable = "", False
        if result:
            added, deleted = baza.save(db, row["id"], result.yozuvlar, result.ochirish, today)
            reply, undoable = build_reply(db, result, added, deleted, today), bool(added or deleted)
        reply = reply or "🤔 Hisobga oid narsa topmadim, hech narsa yozilmadi. Qayta aytib yuboring."
        if "voice" in m:
            reply += f"\n\n🎙 Eshitganim: «{text or 'hech narsa'}»"
        db.execute("UPDATE messages SET status='yozildi', text=?, reply=?, undoable=? WHERE id=?", (text or "", reply, int(undoable), row["id"]))


def build_reply(db, result, added, deleted, today):
    parts = []
    if deleted:
        parts.append("🗑 O'chirdim:\n" + "\n".join(f"   • {baza.entry_line(r)}" for r in deleted))
    if added:
        unsure = {(e.turi, e.summa) for e in result.yozuvlar if e.shubhali}
        lines = []
        for r in added:
            day = "" if r["day"] == today.isoformat() else f" [{baza.fmt_day(date.fromisoformat(r['day']))}]"
            lines.append(f"   • {baza.entry_line(r)}{day}" + (" ❓ shu to'g'rimi?" if (r["kind"], r["amount"]) in unsure else ""))
        parts.append("✅ Yozdim:\n" + "\n".join(lines))
    for person in dict.fromkeys(r["person"] for r in added + deleted if r["kind"] in ("qarz", "qarz_tolov")):
        left = baza.balance(db, person)
        parts.append(f"{baza.ga(person)} jami qarz: {baza.som(left)}" if left > 0 else f"{person}: qarz yopildi 👍" if left == 0
                     else f"⚠️ {baza.ga(person)} qarzdan {baza.som(-left)} ortiq berilgan")
    if result.savol:
        parts.append(f"❓ {result.savol}")
    if result.sorov != "yoq":
        parts.append(answer(db, result.sorov, today))
    else:
        parts += [baza.day_report(db, date.fromisoformat(d)) for d in sorted({r["day"] for r in added if r["kind"] == "kassa"})]
    return "\n\n".join(parts)


def process_pending(db):
    t = time.time()
    for row in db.execute("SELECT * FROM messages WHERE status='yangi' OR (status='xato' AND retry_at<=?) ORDER BY id", (t,)).fetchall():
        try:
            process(db, row)
        except Exception as e:  # bitta yomon xabar botni to'xtatmasin; xato yashirilmaydi, egasiga aytiladi
            n = row["attempts"] + 1
            log.error("xabar %s, %s-urinish: %s: %s", row["id"], n, type(e).__name__, e)
            final = n >= MAX_ATTEMPTS
            with db:
                db.execute("UPDATE messages SET status=?, attempts=?, retry_at=? WHERE id=?",
                           ("tashlandi" if final else "xato", n, t + 60 * 2 ** n, row["id"]))
            if final or n == 1:
                try:
                    send(row["chat_id"], "❗️ Bu xabarni yozib bo'lmadi, hisobga TUSHMADI. Iltimos, qayta yuboring." if final
                         else "⏳ Hozircha yozib bo'lmadi, bir necha daqiqada o'zim qayta urinaman.")
                except TelegramError as te:
                    log.error("%s", te)
    for row in db.execute("SELECT * FROM messages WHERE status='yozildi' ORDER BY id").fetchall():
        try:
            send(row["chat_id"], row["reply"], undo_id=row["id"] if row["undoable"] else None)
        except TelegramError as e:
            log.error("javob ketmadi (%s), keyingi aylanishda qayta: %s", row["id"], e)
            break
        with db:
            db.execute("UPDATE messages SET status='tayyor' WHERE id=?", (row["id"],))


# ---------- eslatmalar ----------

def reminders(db, t):
    """Shu daqiqada yuborilishi kerak bo'lgan eslatmalar: [(nom, matn, csv kerakmi)]. Bo'sh matn yuborilmaydi."""
    today, hm = baza.business_day(t), t.hour * 60 + t.minute
    out = []

    def at(name, hour, build, minute=0, with_csv=False):
        start = hour * 60 + minute
        if start <= hm < start + 120:  # bot o'chib yongan bo'lsa ham 2 soat ichida yetkazadi
            out.append((name, build, with_csv))

    no_cash = not baza.rows(db, ["kassa"], today, today)
    at("ertalab", 9, lambda: baza.due_text(db, today))
    if today.weekday() == 0:
        at("hafta", 9, lambda: baza.report(db, today - timedelta(days=7), today - timedelta(days=1), "O'tgan hafta")
           + "\n\n" + baza.debts_text(db, today))
    if today.day == 1:
        last = today - timedelta(days=1)
        at("oy", 9, lambda: baza.report(db, last.replace(day=1), last, baza.MONTHS[last.month - 1].capitalize()), with_csv=True)
    if not baza.rows(db, baza.CASH_OUT + ("qarz",), today, today):
        at("tush", 13, lambda: "🛒 Bugun hali xarajat yozilmadi. Bozorga qancha ketdi? 🎙 Ovozda ayting.")
    at("kech", 22, lambda: baza.day_report(db, today) + ("\n\n🎙 Bugun kassa qancha bo'ldi? Yana qanday xarajat yoki qarz bor edi?" if no_cash
                                                          else "\n\n🎙 Yozilmay qolgan xarajat yoki qarz bormi?"))
    if no_cash:
        at("kech2", 23, lambda: "🔔 Bugungi kassa hali yozilmadi. Bir og'iz ayting: «Kassa ... bo'ldi».")
    return out


def run_reminders(db, t):
    for name, build, with_csv in reminders(db, t):
        for member in db.execute("SELECT chat_id FROM members").fetchall():
            k = f"{name}:{baza.business_day(t)}:{member['chat_id']}"
            if db.execute("SELECT 1 FROM sent WHERE key=?", (k,)).fetchone():
                continue
            text = build()
            if not text:
                continue
            try:
                send(member["chat_id"], text)
                if with_csv:
                    send_csv(db, member["chat_id"])
            except TelegramError as e:
                log.error("eslatma %s: %s", name, e)
                continue
            with db:
                db.execute("INSERT INTO sent VALUES (?)", (k,))


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    missing = [k for k in ("HISOBCHI_BOT_TOKEN", "HISOBCHI_KOD", "ANTHROPIC_API_KEY") if not os.environ.get(k, "").strip()]
    if missing:
        sys.exit("Muhit o'zgaruvchisi yo'q: " + ", ".join(missing))
    if not os.environ.get("ELEVENLABS_API_KEY") and not importlib.util.find_spec("faster_whisper"):
        sys.exit("Ovozni tushunish uchun ELEVENLABS_API_KEY qo'ying yoki requirements-mahalliy.txt ni o'rnating.")
    db = baza.connect(os.environ.get("HISOBCHI_DB") or Path(__file__).resolve().parent / "data" / "hisob.db")
    me = api("getMe")
    log.info("@%s ishga tushdi, ovoz: %s", me["username"], "ElevenLabs" if os.environ.get("ELEVENLABS_API_KEY") else "mahalliy Whisper")
    offset = 0
    while True:
        try:
            updates = api("getUpdates", offset=offset, timeout=25, allowed_updates=["message", "callback_query"])
        except TelegramError as e:
            log.error("%s", e)
            time.sleep(5)
            updates = []
        for u in updates:
            try:
                handle_update(db, u)
            except TelegramError as e:
                log.error("%s", e)
            offset = u["update_id"] + 1
        process_pending(db)
        run_reminders(db, baza.now())


if __name__ == "__main__":
    main()
