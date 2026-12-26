#!/usr/bin/env python3
"""Ovozli hisobchi: xarajat, qarz, oylik va kassani ovozdan yozadigan, ko'p mijozli Telegram bot.

    python3 hisobchi/bot.py

Sozlamalar muhitdan yoki hisobchi/.env fayldan olinadi (chatga va gitga yozilmaydi):
    HISOBCHI_BOT_TOKEN     @BotFather bergan token (kanal botidan ALOHIDA bot)
    GEMINI_API_KEY         ovoz va gapni tushunish uchun (bepul tarifi bor)
    HISOBCHI_ADMIN         sizning Telegram id raqamingiz (botga /id yozsangiz aytadi)
    HISOBCHI_TOLOV         obuna narxi va to'lov yo'li, mijozga shu matn ko'rinadi
    HISOBCHI_SINOV_KUN     bepul sinov (standart 14 kun)
    HISOBCHI_KUNLIK_LIMIT  bitta biznesdan kuniga nechta xabar (standart 40)
    HISOBCHI_DATA          bazalar papkasi (standart: hisobchi/data)
    ANTHROPIC_API_KEY, ELEVENLABS_API_KEY   GEMINI_API_KEY o'rniga pullik yo'l
"""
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
import mijozlar
import ovoz
import tushunish

log = logging.getLogger("hisobchi")
API = "https://api.telegram.org"
MAX_ATTEMPTS = 5
MAX_VOICE_SECONDS = 600
LIMIT_WAIT = 600  # AI limiti tugaganda necha soniyada bir qayta uriniladi
KEYBOARD = {"resize_keyboard": True, "is_persistent": True,
            "keyboard": [["📊 Bugun", "🔔 Kimga pul berish kerak"], ["💸 Qarzlar", "👥 Oyliklar"], ["📅 Hafta", "🗓 Oy"]]}
HELP = """Assalomu alaykum! Men ovozli hisobchiman.

Ish orasida 🎙 tugmasini bosib, oddiy gapiring:
• «Bozordan o'n kilo go'sht oldim, to'qqiz yuz ming»
• «Akmaldan ikki millionlik guruch oldim nasiyaga, juma kuni beraman»
• «Dilshodga besh yuz ming avans berdim»
• «Dilshodning oyligi besh million, har oyning beshinchisida»
• «Kassa olti million ikki yuz bo'ldi»
• «Bugun kimga pul berishim kerak?»
• «Go'sht to'qqiz yuz emas, to'qqiz yuz ellik edi»

Ertalab kimga pul berish kerakligini, kechqurun kassani o'zim eslataman.

/taklif sherik yoki xodimni shu daftarga qo'shish
/azolar kim ko'ra olishini boshqarish
/fayl hamma yozuvlar Excel uchun
/obuna muddat va to'lov
/ochirish daftarni butunlay o'chirish"""
ROZILIK = """Assalomu alaykum! Men ovozli hisobchiman: xarajat, qarz, oylik va kassani ovozingizdan yozib boraman.

Boshlashdan oldin bilib qo'ying:
• Xabarlaringiz {ai} yuboriladi, matnga aylantirib hisobga yozish uchun.{bepul}
• Yozuvlar bot serverida saqlanadi. /ochirish buyrug'i daftarni butunlay o'chiradi.
• Karta raqami, parol va pasport ma'lumotini yubormang.
• Bu ichki hisob, soliq hisoboti o'rnini bosmaydi.

{kun} kun bepul sinaysiz."""
BEPUL_OGOHLANTIRISH = " Hozir bepul tarif ishlaydi: Google xabarlardan o'z mahsulotlarini yaxshilashda foydalanishi va ularni xodimlari ko'rishi mumkin."


class TelegramError(RuntimeError):
    """Xato matnida URL bo'lmaydi: unda bot tokeni bor."""

    @property
    def gone(self):
        """Odam botni bloklagan yoki akkaunti yo'q: qayta urinish foydasiz."""
        return any(t in str(self) for t in ("bot was blocked", "user is deactivated", "chat not found"))


def setting(name, default):
    return os.environ.get(name, "").strip() or default


def is_admin(chat_id):
    return str(chat_id) == setting("HISOBCHI_ADMIN", "")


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


def send(chat_id, text, buttons=None):
    """buttons: [[(yozuv, callback_data)]] oxirgi bo'lak ostida chiqadi."""
    chunks = [text[i:i + 4000] for i in range(0, len(text), 4000)]
    for i, chunk in enumerate(chunks):
        markup = {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in row] for row in buttons]} \
            if buttons and i == len(chunks) - 1 else KEYBOARD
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

def tell_admin(text):
    if setting("HISOBCHI_ADMIN", ""):
        try:
            send(setting("HISOBCHI_ADMIN", ""), text)
        except TelegramError as e:  # admin xabari mijozga xizmatni to'xtatmasin
            log.error("admin: %s", e)


def handle_update(mj, u):
    """Tez javoblarni darhol beradi; hisobga oid xabarni daftarga qo'yadi (process keyin ishlaydi)."""
    if "callback_query" in u:
        return handle_button(mj, u["callback_query"])
    m = u.get("message")
    if not m or m["chat"]["type"] != "private":
        return
    chat_id, text = m["chat"]["id"], m.get("text", "")
    today = baza.business_day(baza.now())
    command, _, arg = text.partition(" ")
    if command == "/id":
        return send(chat_id, f"Sizning id: {chat_id}")
    if is_admin(chat_id) and admin_command(mj, chat_id, command, arg, today):
        return
    b = mj.of(chat_id)
    if not b:
        name = m["from"].get("first_name", "")
        if command == "/start" and arg and (b := mj.join(chat_id, name, arg.strip())):
            send(chat_id, HELP)
            return send(b["owner"], f"👤 {name} daftaringizga qo'shildi. Kerak bo'lmasa: /azolar")
        note = "Bu taklif havolasi eskirgan. Yangisini so'rang yoki o'z daftaringizni oching.\n\n" if arg and command == "/start" else ""
        intro = ROZILIK.format(ai="Google Gemini'ga" if tushunish.gemini() else "Anthropic va ovozni taniydigan xizmatga",
                               bepul=BEPUL_OGOHLANTIRISH if tushunish.gemini() and setting("GEMINI_PULLIK", "") != "1" else "",
                               kun=setting("HISOBCHI_SINOV_KUN", "14"))
        return send(chat_id, note + intro, [[("✅ Roziman, boshlaymiz", "rozi")]])
    db, owner = mj.daftar(b["id"]), b["owner"] == chat_id
    if text in BUTTONS:
        send(chat_id, answer(db, BUTTONS[text], today))
    elif command == "/fayl":
        send_csv(db, chat_id)
    elif command == "/obuna":
        send(chat_id, subscription_text(b, today))
    elif command in ("/taklif", "/azolar", "/ochirish") and not owner:
        send(chat_id, "Buni faqat daftar egasi qila oladi.")
    elif command == "/taklif":
        send(chat_id, f"Sherigingizga shu havolani yuboring, u bir marta ishlaydi:\nhttps://t.me/{api('getMe')['username']}?start={mj.new_invite(b['id'])}"
                      "\n\n⚠️ Havolani bosgan odam hamma hisobni ko'radi va yozadi.")
    elif command == "/azolar":
        others = [x for x in mj.members(b["id"]) if x["chat_id"] != chat_id]
        send(chat_id, "Daftarni ko'ra oladiganlar. Chiqarish uchun bosing:" if others else "Daftarni faqat siz ko'rasiz. Qo'shish: /taklif",
             [[(f"❌ {x['name'] or x['chat_id']}", f"chiqar:{x['chat_id']}")] for x in others])
    elif command == "/ochirish":
        send(chat_id, "⚠️ Hamma yozuv butunlay o'chadi, qaytarib bo'lmaydi. Avval /fayl bilan nusxa oling.",
             [[("🗑 Ha, hammasini o'chir", f"daftar_ochir:{b['id']}")]])
    elif text.startswith("/"):
        send(chat_id, HELP)
    elif "voice" not in m and not text:
        send(chat_id, "Hozircha faqat ovozli xabar va matnni tushunaman 🎙")
    elif mijozlar.days_left(b, today) < 0:
        send(chat_id, "❗️ YOZILMADI.\n\n" + subscription_text(b, today))
    elif "voice" in m and m["voice"]["duration"] > MAX_VOICE_SECONDS:
        send(chat_id, "❗️ Ovoz juda uzun, YOZILMADI. 10 daqiqadan qisqa qilib qayta yuboring.")
    elif mj.usage(b["id"], today)["messages"] >= int(setting("HISOBCHI_KUNLIK_LIMIT", "40")):
        send(chat_id, "❗️ Bugungi xabarlar limiti tugadi, bu xabar YOZILMADI. Ertaga qayta yuboring.")
    else:
        with db:
            new = db.execute("INSERT OR IGNORE INTO messages (chat_id, message_id, payload) VALUES (?,?,?)",
                             (chat_id, m["message_id"], json.dumps(m))).rowcount
        if new:
            mj.add_usage(b["id"], today, messages=1)


def handle_button(mj, q):
    chat_id, data = q["from"]["id"], q.get("data", "")
    today = baza.business_day(baza.now())
    b = mj.of(chat_id)
    action, _, arg = data.partition(":")
    owner = b is not None and b["owner"] == chat_id
    note = ""
    if action == "rozi" and not b:
        name = q["from"].get("first_name", "")
        b = mj.create(chat_id, name, today, int(setting("HISOBCHI_SINOV_KUN", "14")))
        send(chat_id, HELP)
        tell_admin(f"🆕 Yangi mijoz #{b['id']}: {name}, {baza.fmt_day(date.fromisoformat(b['until']))}gacha")
    elif action == "undo" and b:
        biz, _, msg_id = arg.partition(":")
        if biz == str(b["id"]):  # tugma boshqa daftarniki bo'lsa, tegilmaydi
            done = baza.undo(mj.daftar(b["id"]), int(msg_id)) > 0
            note = "O'chirildi" if done else "Allaqachon o'chirilgan"
            if done and q.get("message"):
                api("editMessageText", chat_id=q["message"]["chat"]["id"], message_id=q["message"]["message_id"],
                    text="🗑 O'CHIRILDI\n\n" + q["message"].get("text", "")[:3900])
    elif action == "chiqar" and owner:
        note = "Chiqarildi" if mj.remove_member(b["id"], int(arg)) else "Allaqachon chiqarilgan"
    elif action == "daftar_ochir" and owner and arg == str(b["id"]):
        mj.delete(b["id"])
        api("sendMessage", chat_id=chat_id, text="🗑 Daftar butunlay o'chirildi. Yangisini ochish: /start", reply_markup={"remove_keyboard": True})
    api("answerCallbackQuery", callback_query_id=q["id"], text=note)


def subscription_text(b, today):
    left, until = mijozlar.days_left(b, today), baza.fmt_day(date.fromisoformat(b["until"]))
    state = f"Obuna muddati {until} kuni tugagan. Eski yozuvlar joyida: hisobotlar va /fayl ishlayveradi." if left < 0 else \
        f"Obuna {until}gacha, bugun oxirgi kun." if left == 0 else f"Obuna {until}gacha, {left} kun qoldi."
    return f"💳 {state}\n\n{setting('HISOBCHI_TOLOV', 'Uzaytirish uchun bot egasiga yozing.')}\n\nMijoz raqamingiz: {b['id']}"


def admin_command(mj, chat_id, command, arg, today):
    """/mijozlar va /obuna <raqam> <kun>. Admin pul yozuvlarini ko'rmaydi, faqat muddat va sarfni. -> bajarildimi"""
    if command == "/mijozlar":
        lines = []
        for b in mj.all():
            u, left = mj.usage(b["id"], today - timedelta(days=29)), mijozlar.days_left(b, today)
            lines.append(f"#{b['id']} {b['name']}: " + (f"{left} kun qoldi" if left >= 0 else "tugagan ⚠️")
                         + f", 30 kunda {u['messages']} xabar, token {baza.som(u['tokens_in'])} / {baza.som(u['tokens_out'])}")
        send(chat_id, "\n".join(lines) or "Hali mijoz yo'q.")
        return True
    if command == "/obuna" and arg:
        parts = arg.split()
        if len(parts) != 2 or not all(p.isdecimal() for p in parts) or not mj.get(int(parts[0])) or not 1 <= int(parts[1]) <= 3650:
            send(chat_id, "Shunday yozing: /obuna <mijoz raqami> <kun>. Raqamlar: /mijozlar")
            return True
        biz = int(parts[0])
        until = baza.fmt_day(mj.extend(biz, int(parts[1]), today))
        send(chat_id, f"✅ #{biz} obunasi {until}gacha uzaytirildi.")
        send(mj.get(biz)["owner"], f"✅ Obunangiz {until}gacha uzaytirildi. Rahmat!")
        return True
    return False


def send_csv(db, chat_id):
    api("sendDocument", files={"document": ("hisob.csv", baza.to_csv(db), "text/csv")}, chat_id=chat_id, caption="Hamma yozuvlar (Excel'da ochiladi)")


# ---------- hisobga yozish ----------

def process(mj, biz, db, row):
    """Ovoz -> matn -> yozuvlar -> javob. Yozuvlar va javob bitta tranzaksiyada saqlanadi, shuning uchun ikki marta yozilmaydi."""
    m = json.loads(row["payload"])
    today = baza.business_day(datetime.fromtimestamp(m["date"], baza.TASHKENT))  # qayta urinishda ham aytilgan kun olinadi
    ctx, allowed, people = tushunish.context(db, today, row["id"])
    text, audio = row["text"] or m.get("text"), None
    if not text:
        audio = download(m["voice"]["file_id"])
        if not tushunish.gemini():
            text, audio = ovoz.transcribe(audio, people), None
            with db:
                db.execute("UPDATE messages SET text=? WHERE id=?", (text, row["id"]))
    result = None
    if text or audio:
        result, text, tokens_in, tokens_out = tushunish.understand(text, ctx, allowed, audio)
        mj.add_usage(biz, baza.business_day(baza.now()), tokens_in=tokens_in, tokens_out=tokens_out)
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


def process_pending(mj):
    for b in mj.all():
        process_business(mj, b["id"], mj.daftar(b["id"]))


def process_business(mj, biz, db):
    t = time.time()
    for row in db.execute("SELECT * FROM messages WHERE status='yangi' OR (status IN ('xato','limit') AND retry_at<=?) ORDER BY id", (t,)).fetchall():
        try:
            process(mj, biz, db, row)
        except tushunish.LimitTugadi as e:  # xabar aybdor emas: urinish sanalmaydi, limit ochilguncha kutadi
            log.warning("mijoz %s, xabar %s: %s", biz, row["id"], e)
            with db:
                db.execute("UPDATE messages SET status='limit', retry_at=? WHERE id=?", (t + LIMIT_WAIT, row["id"]))
            if row["status"] != "limit":
                try:
                    send(row["chat_id"], "⏳ Hozir navbat ko'p. Xabaringiz saqlandi, o'zim yozib, javob beraman. Qayta yubormang.")
                except TelegramError as te:
                    log.error("%s", te)
        except Exception as e:  # bitta yomon xabar botni to'xtatmasin; xato yashirilmaydi, egasiga aytiladi
            n = row["attempts"] + 1
            log.error("mijoz %s, xabar %s, %s-urinish: %s: %s", biz, row["id"], n, type(e).__name__, e)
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
            send(row["chat_id"], row["reply"], [[("❌ Noto'g'ri, o'chirish", f"undo:{biz}:{row['id']}")]] if row["undoable"] else None)
        except TelegramError as e:
            log.error("mijoz %s, javob ketmadi (%s): %s", biz, row["id"], e)
            if not e.gone:
                break  # keyingi aylanishda qayta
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


def run_reminders(mj, t):
    today = baza.business_day(t)
    for b in mj.all():
        db, left = mj.daftar(b["id"]), mijozlar.days_left(b, today)
        chats = [m["chat_id"] for m in mj.members(b["id"])]
        if left >= 0:
            for name, build, with_csv in reminders(db, t):
                for chat_id in chats:
                    remind(db, f"{name}:{today}:{chat_id}", chat_id, build, with_csv)
        if left in (3, 0, -1) and 10 <= t.hour < 20:
            remind(db, f"obuna:{b['until']}:{left}", b["owner"], lambda: subscription_text(b, today))


def remind(db, k, chat_id, build, with_csv=False):
    if db.execute("SELECT 1 FROM sent WHERE key=?", (k,)).fetchone():
        return
    text = build()
    if not text:
        return
    try:
        send(chat_id, text)
        if with_csv:
            send_csv(db, chat_id)
    except TelegramError as e:
        log.error("eslatma %s: %s", k, e)
        if not e.gone:
            return
    with db:
        db.execute("INSERT INTO sent VALUES (?)", (k,))


def load_env(path):
    """Oddiy .env: KALIT=qiymat qatorlari. Muhitda bori ustun turadi."""
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            k, eq, v = line.partition("=")
            if eq and not k.strip().startswith("#"):
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    load_env(Path(__file__).resolve().parent / ".env")
    if not setting("HISOBCHI_BOT_TOKEN", ""):
        sys.exit("HISOBCHI_BOT_TOKEN yo'q. hisobchi/.env faylga yozing.")
    if not tushunish.gemini():
        if not setting("ANTHROPIC_API_KEY", ""):
            sys.exit("GEMINI_API_KEY yo'q. hisobchi/.env faylga yozing.")
        if not setting("ELEVENLABS_API_KEY", "") and not importlib.util.find_spec("faster_whisper"):
            sys.exit("Ovozni tushunish uchun ELEVENLABS_API_KEY qo'ying yoki requirements-mahalliy.txt ni o'rnating.")
    if not setting("HISOBCHI_ADMIN", ""):
        log.warning("HISOBCHI_ADMIN yo'q: obunani uzaytirib bo'lmaydi. Botga /id yozing va raqamni .env ga qo'ying.")
    mj = mijozlar.Mijozlar(setting("HISOBCHI_DATA", "") or Path(__file__).resolve().parent / "data")
    log.info("@%s ishga tushdi, AI: %s", api("getMe")["username"], "Gemini" if tushunish.gemini() else "Claude")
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
                handle_update(mj, u)
            except Exception as e:  # bitta mijozning xabari boshqalarnikini to'xtatmasin
                log.error("update %s: %s: %s", u["update_id"], type(e).__name__, e)
            offset = u["update_id"] + 1
        process_pending(mj)
        run_reminders(mj, baza.now())


if __name__ == "__main__":
    main()
