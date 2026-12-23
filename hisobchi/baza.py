"""Hisob daftari: SQLite baza, qarz va oylik hisobi, hisobot matnlari.

Bitta bot = bitta oshxona. Yozuv turlari (entries.kind):
    kassa          kunlik tushum (kun bo'yicha jami)
    harajat        hozir to'langan xarajat
    qarz           biz berishimiz kerak bo'lgan pul (nasiyaga olingan mahsulot, to'lanadigan ijara...)
    qarz_tolov     shu qarzni to'laganimiz
    menga_qarz     bizga berishlari kerak bo'lgan pul (nasiyaga ovqat)
    menga_tolov    shuni qaytarishgani
    oylik_belgila  xodimning oyligi va to'lov kuni
    oylik_tolov    xodimga berilgan avans, oylik yoki kunlik
"""
import calendar
import csv
import io
import sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

TASHKENT = timezone(timedelta(hours=5))
DAY_START_HOUR = 4  # yarim tundan keyin yozilgani ham o'sha ish kuniga tushadi
CASH_OUT = ("harajat", "qarz_tolov", "oylik_tolov")
MONTHS = "yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr".split()

SCHEMA = """
CREATE TABLE IF NOT EXISTS members (chat_id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS sent (key TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY, chat_id INTEGER, message_id INTEGER, payload TEXT,
    status TEXT DEFAULT 'yangi',        -- yangi -> yozildi (javob ketmagan) -> tayyor | xato (qayta uriniladi) | tashlandi
    attempts INTEGER DEFAULT 0, retry_at REAL DEFAULT 0, text TEXT, reply TEXT, undoable INTEGER DEFAULT 0,
    UNIQUE (chat_id, message_id));
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY, msg_id INTEGER, kind TEXT, amount INTEGER, category TEXT, person TEXT,
    note TEXT, day TEXT, due TEXT, payday INTEGER,
    deleted_by INTEGER);                -- NULL: amalda; aks holda qaysi xabar o'chirgani
"""


def now():
    return datetime.now(TASHKENT)


def business_day(t):
    return (t - timedelta(hours=DAY_START_HOUR)).date()


def connect(path):
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def key(name):
    """Ismni solishtirish uchun: harf kattaligi va apostrof turi farq qilmaydi."""
    for ch in "ʻʼ‘’`":
        name = name.replace(ch, "'")
    return name.strip().casefold()


def rows(db, kinds, since=None, until=None):
    q = f"SELECT * FROM entries WHERE deleted_by IS NULL AND kind IN ({','.join('?' * len(kinds))})"
    args = list(kinds)
    if since:
        q, args = q + " AND day >= ?", args + [since.isoformat()]
    if until:
        q, args = q + " AND day <= ?", args + [until.isoformat()]
    return db.execute(q + " ORDER BY day, id", args).fetchall()


# ---------- yozish ----------

def save(db, msg_id, entries, delete_ids, today):
    """Yozuvlarni qo'shadi va eskilarini o'chiradi. Tranzaksiyani chaqiruvchi ochadi. -> (yangi, o'chirilgan) qatorlar."""
    deleted = []
    for i in delete_ids:
        row = db.execute("SELECT * FROM entries WHERE id=? AND deleted_by IS NULL", (i,)).fetchone()
        if row:
            db.execute("UPDATE entries SET deleted_by=? WHERE id=?", (msg_id, i))
            deleted.append(row)
    added = []
    for e in entries:
        if e.summa < 0 or (e.summa == 0 and e.turi != "oylik_belgila"):
            continue
        person = (e.kim or "").strip()
        if not person and e.turi not in ("kassa", "harajat"):
            person = e.izoh.strip() or "noma'lum"
        payday = min(max(e.oylik_kuni or 1, 1), 31) if e.turi == "oylik_belgila" else None
        cur = db.execute(
            "INSERT INTO entries (msg_id, kind, amount, category, person, note, day, due, payday) VALUES (?,?,?,?,?,?,?,?,?)",
            (msg_id, e.turi, e.summa, e.kategoriya, person or None, e.izoh.strip(), min(e.sana, today).isoformat(),
             e.muddat.isoformat() if e.muddat else None, payday))
        added.append(db.execute("SELECT * FROM entries WHERE id=?", (cur.lastrowid,)).fetchone())
    return added, deleted


def undo(db, msg_id):
    """Bitta xabar qilgan hamma ishni qaytaradi: yozganini o'chiradi, o'chirganini tiklaydi."""
    with db:
        db.execute("UPDATE entries SET deleted_by=NULL WHERE deleted_by=? AND msg_id<>?", (msg_id, msg_id))
        return db.execute("UPDATE entries SET deleted_by=? WHERE msg_id=? AND deleted_by IS NULL", (msg_id, msg_id)).rowcount


# ---------- hisob ----------

def debts(db, kinds=("qarz", "qarz_tolov")):
    """Yopilmagan qarzlar, muddati yaqini birinchi. To'lov avval muddati eng yaqin qarzni yopadi."""
    owe, pay = kinds
    paid = defaultdict(int)
    for r in rows(db, [pay]):
        paid[key(r["person"])] += r["amount"]
    out = []
    for r in sorted(rows(db, [owe]), key=lambda r: (r["due"] or "9999", r["day"], r["id"])):
        k = key(r["person"])
        cover = min(paid[k], r["amount"])
        paid[k] -= cover
        if r["amount"] > cover:
            out.append({"person": r["person"], "left": r["amount"] - cover, "note": r["note"],
                        "due": date.fromisoformat(r["due"]) if r["due"] else None})
    return out


def balance(db, person, kinds=("qarz", "qarz_tolov")):
    sign = {kinds[0]: 1, kinds[1]: -1}
    return sum(sign[r["kind"]] * r["amount"] for r in rows(db, kinds) if key(r["person"]) == key(person))


def is_payday(d, payday):
    return d.day == min(payday, calendar.monthrange(d.year, d.month)[1])


def salaries(db, today):
    """Har bir xodim: hozirgacha berilmagan oylik (owed), keyingi to'lov kuni (next) va o'sha kungi jami (next_owed)."""
    settings, names = defaultdict(list), {}
    for r in rows(db, ["oylik_belgila"]):
        settings[key(r["person"])].append((date.fromisoformat(r["day"]), r["amount"], r["payday"]))
        names[key(r["person"])] = r["person"]
    out = []
    for k, sets in settings.items():
        def at(d):
            return [s for s in sets if s[0] <= d][-1]

        def accrued(until):
            total, d = 0, sets[0][0]
            while d <= until:
                if is_payday(d, at(d)[2]):
                    total += at(d)[1]
                d += timedelta(days=1)
            return total

        # oylik belgilanishidan oldin, lekin shu davrda berilgan avans ham hisobga olinadi
        start = sets[0][0] - timedelta(days=1)
        while not is_payday(start, sets[0][2]):
            start -= timedelta(days=1)
        paid = sum(r["amount"] for r in rows(db, ["oylik_tolov"], since=start + timedelta(days=1)) if key(r["person"]) == k)
        nxt = today + timedelta(days=1)
        while not is_payday(nxt, at(nxt)[2]):
            nxt += timedelta(days=1)
        out.append({"person": names[k], "salary": sets[-1][1], "owed": accrued(today) - paid,
                    "next": nxt, "next_owed": accrued(nxt) - paid})
    return [s for s in out if s["salary"] or s["owed"] > 0]


# ---------- matn ----------

def som(n):
    return f"{n:,}".replace(",", " ")


def fmt_day(d):
    return f"{d.day}-{MONTHS[d.month - 1]}"


def ga(name):
    """Jo'nalish kelishigi: Akmalga, Oybekka, Toshloqqa."""
    last = name[-1:].lower()
    return name + (last + "a" if last in ("k", "q") else "ga")


def due_label(due, today):
    if not due:
        return "muddati aytilmagan"
    late = (today - due).days
    if late > 0:
        return f"{fmt_day(due)}, {late} kun kechikdi ⚠️"
    return "bugun" if late == 0 else "ertaga" if late == -1 else fmt_day(due)


def entry_line(r):
    who, note = r["person"], r["note"]
    label = {
        "kassa": "Kassa", "harajat": note or r["category"],
        "qarz": f"{ga(who or '')} qarz", "qarz_tolov": f"Qarz to'landi: {who}",
        "menga_qarz": f"Bizga qarz: {who}", "menga_tolov": f"Qarzini qaytardi: {who}",
        "oylik_belgila": f"Oylik belgilandi: {who}", "oylik_tolov": f"Xodimga berildi: {who}",
    }[r["kind"]]
    extra = []
    if note and r["kind"] not in ("harajat", "kassa") and key(note) != key(who or ""):
        extra.append(note)
    if r["due"]:
        extra.append(f"muddat {fmt_day(date.fromisoformat(r['due']))}")
    if r["kind"] == "oylik_belgila":
        extra.append(f"har oyning {r['payday']}-kuni")
    return f"{label}: {som(r['amount'])}" + (f" ({', '.join(extra)})" if extra else "")


def report(db, since, until, title):
    kassa_rows = rows(db, ["kassa"], since, until)
    out_rows = rows(db, CASH_OUT, since, until)
    kassa, spent = sum(r["amount"] for r in kassa_rows), sum(r["amount"] for r in out_rows)
    groups = defaultdict(int)
    for r in out_rows:
        groups[{"qarz_tolov": "qarz to'lovi", "oylik_tolov": "oylik va avans"}.get(r["kind"], r["category"])] += r["amount"]
    lines = [f"📊 {title}", f"Kassa: {som(kassa)}" if kassa_rows else "Kassa: hali aytilmagan", f"Chiqdi: {som(spent)}"]
    lines += [f"   • {g}: {som(a)}" for g, a in sorted(groups.items(), key=lambda x: -x[1])]
    if kassa_rows:
        lines.append(f"Qoldi: {som(kassa - spent)} so'm")
    missing = sorted({r["day"] for r in out_rows} - {r["day"] for r in kassa_rows})
    if since != until and missing:
        lines.append(f"⚠️ {len(missing)} kunning kassasi yozilmagan, shuning uchun «Qoldi» to'liq emas.")
    credit = sum(r["amount"] for r in rows(db, ["qarz"], since, until))
    if credit:
        lines.append(f"Qarzga olindi: {som(credit)} (hali kassadan chiqmagan)")
    return "\n".join(lines)


def day_report(db, day):
    return report(db, day, day, fmt_day(day))


def debts_text(db, today):
    mine, theirs = debts(db), debts(db, ("menga_qarz", "menga_tolov"))
    lines = []
    if mine:
        lines.append(f"💸 Biz berishimiz kerak: {som(sum(d['left'] for d in mine))}")
        lines += [f"   • {d['person']}: {som(d['left'])}, {due_label(d['due'], today)}" for d in mine]
    if theirs:
        lines.append(f"🤝 Bizga berishlari kerak: {som(sum(d['left'] for d in theirs))}")
        lines += [f"   • {d['person']}: {som(d['left'])}" + (f", {due_label(d['due'], today)}" if d["due"] else "") for d in theirs]
    return "\n".join(lines) or "Qarz yo'q 👍"


def salaries_text(db, today):
    lines = []
    for s in salaries(db, today):
        if s["owed"] > 0:
            lines.append(f"   • {s['person']}: hozir {som(s['owed'])} berish kerak ⚠️")
        else:
            lines.append(f"   • {s['person']}: {fmt_day(s['next'])} kuni {som(max(s['next_owed'], 0))} (oyligi {som(s['salary'])})")
    return "👥 Oyliklar\n" + "\n".join(lines) if lines else \
        "Xodimlar oyligi hali yozilmagan. Masalan, ayting: «Dilshodning oyligi besh million, har oyning beshinchisida»."


def due_text(db, today):
    """Bugun kimga pul berish kerak: muddati kelgan va o'tgan qarzlar, oyliklar, ertangi qarzlar."""
    items = [d for d in debts(db) if d["due"] and d["due"] <= today + timedelta(days=1)]
    lines = [f"   • {d['person']}: {som(d['left'])}, {due_label(d['due'], today)}" for d in items]
    lines += [f"   • {s['person']} (oylik): {som(s['owed'])}" for s in salaries(db, today) if s["owed"] > 0]
    return "🔔 Pul berish kerak:\n" + "\n".join(lines) if lines else ""


def to_csv(db):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["sana", "tur", "summa", "kategoriya", "kim", "izoh", "muddat"])
    for r in db.execute("SELECT * FROM entries WHERE deleted_by IS NULL ORDER BY day, id"):
        w.writerow([r["day"], r["kind"], r["amount"], r["category"], r["person"] or "", r["note"], r["due"] or ""])
    return buf.getvalue().encode("utf-8-sig")  # Excel o'zbekcha harflarni to'g'ri ochishi uchun
