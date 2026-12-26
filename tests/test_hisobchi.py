"""hisobchi (oshxona hisobchisi boti) testlari. Telegram, Gemini va Claude o'rnida soxta javoblar; haqiqiy xizmatlarga so'rov ketmaydi.

    pip install -r hisobchi/requirements.txt pytest && pytest tests/test_hisobchi.py
"""
import base64
import json
import sys
import threading
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hisobchi"))
pytest.importorskip("pydantic")
import baza  # noqa: E402
import bot  # noqa: E402
import mijozlar  # noqa: E402
import ovoz  # noqa: E402
import tushunish  # noqa: E402
from tushunish import Javob, Natija, Yozuv  # noqa: E402

TODAY = date(2026, 12, 23)  # chorshanba
OWNER = 777
OTHER = 888
ADMIN = 999
NOW = datetime(2026, 12, 23, 11, 0, tzinfo=baza.TASHKENT)


def y(turi, summa, kim=None, izoh="", sana=TODAY, muddat=None, kategoriya="boshqa", oylik_kuni=None, shubhali=False):
    return Yozuv(turi=turi, summa=summa, kategoriya=kategoriya, kim=kim, izoh=izoh, sana=sana, muddat=muddat, oylik_kuni=oylik_kuni, shubhali=shubhali)


def n(*yozuvlar, ochirish=(), sorov="yoq", savol=None):
    return Natija(yozuvlar=list(yozuvlar), ochirish=list(ochirish), sorov=sorov, savol=savol)


def j(natija, matn="matn"):
    return Javob(natija, matn, 100, 10)


@pytest.fixture
def db():
    return baza.connect(":memory:")


@pytest.fixture
def mj(tmp_path):
    return mijozlar.Mijozlar(tmp_path)


def put(db, *entries, msg=1, delete=(), today=TODAY):
    with db:
        return baza.save(db, msg, entries, delete, today)


# ---------- hisob ----------

def test_day_report_counts_only_cash_that_left(db):
    put(db, y("harajat", 900_000, izoh="go'sht 10 kg", kategoriya="mahsulot"), y("harajat", 250_000, kategoriya="mahsulot"),
        y("oylik_tolov", 500_000, "Dilshod"), y("qarz", 2_000_000, "Akmal", muddat=date(2026, 12, 25)), y("kassa", 6_200_000))
    text = baza.day_report(db, TODAY)
    assert "Kassa: 6 200 000" in text and "Chiqdi: 1 650 000" in text and "Qoldi: 4 550 000" in text
    assert "Qarzga olindi: 2 000 000" in text


def test_no_balance_is_shown_without_kassa(db):
    put(db, y("harajat", 100_000))
    text = baza.day_report(db, TODAY)
    assert "hali aytilmagan" in text and "Qoldi" not in text


def test_period_report_warns_about_days_without_kassa(db):
    put(db, y("harajat", 100_000, sana=date(2026, 12, 21)), y("kassa", 1_000_000), y("harajat", 50_000))
    assert "1 kunning kassasi yozilmagan" in baza.report(db, date(2026, 12, 21), TODAY, "Hafta")


def test_payment_closes_earliest_due_debt_first(db):
    put(db, y("qarz", 1_000_000, "Akmal", muddat=date(2026, 12, 30)), y("qarz", 2_000_000, "Akmal", muddat=date(2026, 12, 25)),
        y("qarz_tolov", 2_500_000, "akmal"))
    assert [(d["left"], d["due"]) for d in baza.debts(db)] == [(500_000, date(2026, 12, 30))]
    assert baza.balance(db, "AKMAL") == 500_000


def test_apostrophe_variants_are_one_person(db):
    put(db, y("qarz", 100, "Ma’mur"), y("qarz_tolov", 100, "Maʼmur"))
    assert baza.debts(db) == []


def test_due_text_lists_overdue_today_tomorrow_only(db):
    put(db, y("qarz", 1, "Kech", muddat=date(2026, 12, 20)), y("qarz", 2, "Bugun", muddat=TODAY),
        y("qarz", 3, "Ertaga", muddat=date(2026, 12, 24)), y("qarz", 4, "Keyin", muddat=date(2026, 12, 25)), y("qarz", 5, "Muddatsiz"))
    text = baza.due_text(db, TODAY)
    assert "3 kun kechikdi" in text and "Bugun: 2, bugun" in text and "Ertaga: 3, ertaga" in text
    assert "Keyin" not in text and "Muddatsiz" not in text
    assert "Muddatsiz: 5, muddati aytilmagan" in baza.debts_text(db, TODAY)


def test_salary_subtracts_advances_and_survives_late_payment(db):
    put(db, y("oylik_tolov", 300_000, "Dilshod", sana=date(2026, 12, 4)))   # o'tgan davr: hisobga kirmaydi
    put(db, y("oylik_tolov", 200_000, "Dilshod", sana=date(2026, 12, 10)))  # shu davr, oylik belgilanishidan oldin
    put(db, y("oylik_belgila", 5_000_000, "Dilshod", oylik_kuni=5), y("oylik_tolov", 500_000, "Dilshod"))
    s = baza.salaries(db, TODAY)[0]
    assert s["owed"] < 0 and s["next"] == date(2027, 1, 5) and s["next_owed"] == 4_300_000
    assert baza.salaries(db, date(2027, 1, 5))[0]["owed"] == 4_300_000
    put(db, y("oylik_tolov", 4_300_000, "Dilshod", sana=date(2027, 1, 7)), today=date(2027, 1, 7))  # 2 kun kechikib
    s = baza.salaries(db, date(2027, 1, 7))[0]
    assert s["owed"] == 0 and s["next_owed"] == 5_000_000


def test_payday_31_falls_on_last_day_of_short_month(db):
    put(db, y("oylik_belgila", 100, "A", oylik_kuni=31, sana=date(2027, 2, 1)), today=date(2027, 2, 1))
    assert baza.salaries(db, date(2027, 2, 27))[0]["owed"] == 0
    assert baza.salaries(db, date(2027, 2, 28))[0]["owed"] == 100


def test_raise_applies_from_its_day_and_leaver_disappears(db):
    put(db, y("oylik_belgila", 100, "A", oylik_kuni=1, sana=date(2026, 11, 1)), y("oylik_belgila", 150, "A", oylik_kuni=1, sana=date(2026, 11, 15)))
    assert baza.salaries(db, date(2026, 12, 1))[0]["owed"] == 250
    put(db, y("oylik_tolov", 250, "A"), y("oylik_belgila", 0, "A", oylik_kuni=1))
    assert baza.salaries(db, TODAY) == []


def test_undo_restores_what_a_correction_deleted(db):
    (old,), _ = put(db, y("harajat", 900_000), msg=1)
    put(db, y("harajat", 950_000), msg=2, delete=[old["id"]])
    assert [r["amount"] for r in baza.rows(db, ["harajat"])] == [950_000]
    assert baza.undo(db, 2) == 1
    assert [r["amount"] for r in baza.rows(db, ["harajat"])] == [900_000]
    assert baza.undo(db, 2) == 0


def test_business_day_after_midnight_and_future_day_clamped(db):
    assert baza.business_day(datetime(2026, 12, 24, 1, 30, tzinfo=baza.TASHKENT)) == TODAY
    put(db, y("harajat", 5, sana=date(2026, 12, 30)))
    assert baza.rows(db, ["harajat"])[0]["day"] == "2026-12-23"


def test_dative():
    assert [baza.ga(x) for x in ("Akmal", "Oybek", "Toshloq")] == ["Akmalga", "Oybekka", "Toshloqqa"]


# ---------- bot ----------

@pytest.fixture
def tg(monkeypatch):
    """Soxta Telegram: yuborilgan so'rovlar ro'yxati."""
    calls = []
    for name in ("HISOBCHI_TOLOV", "HISOBCHI_SINOV_KUN", "HISOBCHI_KUNLIK_LIMIT", "GEMINI_PULLIK", "ELEVENLABS_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HISOBCHI_ADMIN", str(ADMIN))
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(baza, "now", lambda: NOW)
    monkeypatch.setattr(bot, "api", lambda method, files=None, **p: calls.append((method, p)) or {"username": "hisob_bot"})
    monkeypatch.setattr(bot, "download", lambda file_id: b"ogg")
    return calls


def msg(i, text=None, chat=OWNER):
    m = {"message_id": i, "date": int(NOW.timestamp()), "chat": {"id": chat, "type": "private"}, "from": {"id": chat, "first_name": f"Odam{chat}"}}
    return {"update_id": i, "message": m | ({"text": text} if text else {"voice": {"file_id": "f", "duration": 9}})}


def press(mj, data, chat=OWNER):
    bot.handle_update(mj, {"update_id": 9, "callback_query": {"id": "q", "from": {"id": chat, "first_name": f"Odam{chat}"}, "data": data}})


def texts(calls, chat=None):
    return [p["text"] for m, p in calls if m == "sendMessage" and (chat is None or str(p["chat_id"]) == str(chat))]


def buttons(call):
    return [b["callback_data"] for row in call[1]["reply_markup"].get("inline_keyboard", []) for b in row]


def join(mj, tg, chat=OWNER):
    """Yangi biznes ochadi -> (biznes, daftari)"""
    press(mj, "rozi", chat)
    tg.clear()
    return mj.of(chat), mj.daftar(mj.of(chat)["id"])


def says(monkeypatch, natija, matn="matn"):
    monkeypatch.setattr(tushunish, "understand", lambda *a: j(natija, matn))


def test_nothing_is_stored_before_consent(mj, tg):
    for i, t in enumerate(["/start", "/start xato", "go'sht 900 ming", "📊 Bugun", "/fayl"]):
        bot.handle_update(mj, msg(i, t))
    assert len(tg) == 5 and all("Google Gemini" in t and "xodimlari ko'rishi mumkin" in t for t in texts(tg))
    assert mj.all() == [] and buttons(tg[0]) == ["rozi"]
    press(mj, "rozi")
    press(mj, "rozi")  # ikki marta bosilsa ham bitta biznes
    assert len(mj.all()) == 1 and len(texts(tg, ADMIN)) == 1
    assert mj.all()[0]["until"] == "2027-01-05"  # bugun bilan 14 kun


def test_businesses_never_see_or_touch_each_other(mj, tg, monkeypatch):
    (a, da), (b, db_) = join(mj, tg), join(mj, tg, OTHER)
    seen = []
    monkeypatch.setattr(tushunish, "understand", lambda text, ctx, ids, audio: seen.append((text, ctx, ids)) or j(n(y("qarz", 700, "Maxfiyjon"))))
    bot.handle_update(mj, msg(1, "birinchi"))
    bot.process_pending(mj)
    undo = buttons(tg[-1])[0]
    bot.handle_update(mj, msg(1, "ikkinchi", chat=OTHER))
    bot.process_pending(mj)
    assert "Maxfiyjon" not in seen[1][1] and "birinchi" not in seen[1][1] and seen[1][2] == set()
    press(mj, undo, OTHER)  # ikkalasida ham 1-raqamli xabar bor
    assert len(baza.rows(da, ["qarz"])) == len(baza.rows(db_, ["qarz"])) == 1
    tg.clear()
    put(da, y("qarz", 5, "Faqat A", muddat=TODAY), msg=5)
    bot.run_reminders(mj, NOW.replace(hour=9))
    assert "Faqat A" in "".join(texts(tg, OWNER)) and "Faqat A" not in "".join(texts(tg, OTHER))


def test_voice_is_recorded_once_and_can_be_undone(mj, tg, monkeypatch):
    b, db = join(mj, tg)
    says(monkeypatch, n(y("harajat", 900_000, izoh="go'sht", shubhali=True)), "go'shtga to'qqiz yuz")
    for _ in range(2):  # Telegram bir xabarni ikki marta bersa ham
        bot.handle_update(mj, msg(2))
        bot.process_pending(mj)
    assert len(baza.rows(db, ["harajat"])) == 1 and len(tg) == 1
    assert "go'sht: 900 000 ❓" in tg[0][1]["text"] and "Eshitganim: «go'shtga to'qqiz yuz»" in tg[0][1]["text"]
    assert tuple(mj.usage(b["id"], TODAY)) == (1, 100, 10)
    data = buttons(tg[0])[0]
    press(mj, data, 5)
    assert len(baza.rows(db, ["harajat"])) == 1  # begona odam o'chira olmaydi
    press(mj, data)
    assert baza.rows(db, ["harajat"]) == []


def test_unclear_amount_asks_and_records_nothing(mj, tg, monkeypatch):
    join(mj, tg)
    says(monkeypatch, n(savol="Go'shtga qancha ketdi?"))
    bot.handle_update(mj, msg(2, "go'sht oldim to'qqirizmi"))
    bot.process_pending(mj)
    assert texts(tg) == ["❓ Go'shtga qancha ketdi?"] and buttons(tg[0]) == []


def test_failure_is_announced_retried_without_new_stt_then_given_up_loudly(mj, tg, monkeypatch):
    join(mj, tg)
    monkeypatch.delenv("GEMINI_API_KEY")
    stt, clock = [], [1000.0]
    monkeypatch.setattr(bot.time, "time", lambda: clock[0])
    monkeypatch.setattr(ovoz, "transcribe", lambda *a: stt.append(1) or "matn")

    def fail(*a):
        raise tushunish.NotUnderstood("x")
    monkeypatch.setattr(tushunish, "understand", fail)
    bot.handle_update(mj, msg(2))
    bot.process_pending(mj)
    bot.process_pending(mj)  # vaqti kelmaguncha qayta urinmaydi
    assert len(texts(tg)) == 1 and "qayta urinaman" in texts(tg)[0]
    for _ in range(10):
        clock[0] += 3600
        bot.process_pending(mj)
    assert len(stt) == 1 and len(texts(tg)) == 2 and "hisobga TUSHMADI" in texts(tg)[1]


def test_exhausted_free_quota_delays_but_never_loses_a_message(mj, tg, monkeypatch):
    _, db = join(mj, tg)
    clock = [1000.0]
    monkeypatch.setattr(bot.time, "time", lambda: clock[0])

    def full(*a):
        raise tushunish.LimitTugadi("429")
    monkeypatch.setattr(tushunish, "understand", full)
    bot.handle_update(mj, msg(2))
    for _ in range(100):  # ~17 soat
        bot.process_pending(mj)
        clock[0] += bot.LIMIT_WAIT
    assert len(texts(tg)) == 1 and "saqlandi" in texts(tg)[0]
    says(monkeypatch, n(y("harajat", 5)))
    bot.process_pending(mj)
    assert len(baza.rows(db, ["harajat"])) == 1 and "Yozdim" in texts(tg)[1]


def test_reply_is_resent_but_entry_is_not_duplicated_when_telegram_is_down(mj, tg, monkeypatch):
    _, db = join(mj, tg)
    says(monkeypatch, n(y("harajat", 5)))
    ok, tried = bot.api, []

    def down(error):
        def f(*a, **k):
            tried.append(1)
            raise bot.TelegramError(error)
        return f
    bot.handle_update(mj, msg(2, "x"))
    monkeypatch.setattr(bot, "api", down("sendMessage: ConnectionError"))
    bot.process_pending(mj)
    monkeypatch.setattr(bot, "api", ok)
    bot.process_pending(mj)
    assert len(baza.rows(db, ["harajat"])) == 1 and len(texts(tg)) == 1
    bot.handle_update(mj, msg(3, "x"))
    tried.clear()
    monkeypatch.setattr(bot, "api", down("sendMessage: Forbidden: bot was blocked by the user"))
    bot.process_pending(mj)
    bot.process_pending(mj)
    assert len(tried) == 1  # botni bloklagan mijozga cheksiz urinmaydi


# ---------- obuna, taklif, o'chirish ----------

def test_expired_business_reads_but_cannot_record_until_admin_extends(mj, tg, monkeypatch):
    b, db = join(mj, tg)
    monkeypatch.setenv("HISOBCHI_TOLOV", "Oyiga 1 so'm")
    monkeypatch.setattr(baza, "now", lambda: NOW + timedelta(days=13))
    bot.handle_update(mj, msg(1, "oxirgi kun"))
    assert tg == []
    monkeypatch.setattr(baza, "now", lambda: NOW + timedelta(days=14))
    bot.handle_update(mj, msg(2, "kech"))
    assert "YOZILMADI" in texts(tg)[0] and "Oyiga 1 so'm" in texts(tg)[0]
    bot.handle_update(mj, msg(3, "📊 Bugun"))
    assert "Kassa" in texts(tg)[1]
    assert db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 1
    bot.handle_update(mj, msg(4, f"/obuna {b['id']} 30"))  # mijoz o'zini uzaytira olmaydi
    assert mj.get(b["id"])["until"] == "2027-01-05"
    bot.handle_update(mj, msg(5, f"/obuna {b['id']} 30", chat=ADMIN))
    assert mj.get(b["id"])["until"] == "2027-02-04" and "uzaytirildi" in texts(tg, OWNER)[-1]
    bot.handle_update(mj, msg(6, f"/obuna {b['id']} 30", chat=ADMIN))  # tugamagan muddat kuymaydi
    assert mj.get(b["id"])["until"] == "2027-03-06"


@pytest.mark.parametrize("bad", ["1", "99 30", "1 -5", "1 0", "a b"])
def test_bad_admin_input_changes_nothing(mj, tg, bad):
    b, _ = join(mj, tg)
    bot.handle_update(mj, msg(1, f"/obuna {bad}", chat=ADMIN))
    assert "Shunday yozing" in texts(tg)[0] and mj.get(b["id"])["until"] == b["until"]


def test_expiry_notice_comes_once_and_daily_nags_stop(mj, tg):
    join(mj, tg)
    for day in range(0, 20):
        for _ in range(2):
            bot.run_reminders(mj, NOW + timedelta(days=day))
    assert [t.split("\n")[0] for t in texts(tg)] == ["💳 Obuna 5-yanvargacha, 3 kun qoldi.", "💳 Obuna 5-yanvargacha, bugun oxirgi kun.",
                                                    "💳 Obuna muddati 5-yanvar kuni tugagan. Eski yozuvlar joyida: hisobotlar va /fayl ishlayveradi."]
    tg.clear()
    bot.run_reminders(mj, NOW.replace(hour=22) + timedelta(days=20))
    assert tg == []


def test_daily_limit_protects_shared_quota(mj, tg, monkeypatch):
    _, db = join(mj, tg)
    monkeypatch.setenv("HISOBCHI_KUNLIK_LIMIT", "2")
    for i in range(3):
        bot.handle_update(mj, msg(i, "x"))
    assert db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 2 and "limiti tugadi" in texts(tg)[0]


def test_invite_works_once_and_owner_can_remove(mj, tg):
    b, _ = join(mj, tg)
    bot.handle_update(mj, msg(1, "/taklif"))
    code = texts(tg)[0].split("?start=")[1].split()[0]
    bot.handle_update(mj, msg(2, f"/start {code}", chat=OTHER))
    bot.handle_update(mj, msg(3, f"/start {code}", chat=5))
    assert mj.of(OTHER)["id"] == b["id"] and mj.of(5) is None
    tg.clear()
    for c in ("/taklif", "/azolar", "/ochirish"):
        bot.handle_update(mj, msg(4, c, chat=OTHER))
    assert all("faqat daftar egasi" in t for t in texts(tg))
    press(mj, f"chiqar:{OWNER}", OTHER)
    press(mj, f"chiqar:{OWNER}")
    assert mj.of(OWNER) is not None  # egasi chiqib ketmaydi
    press(mj, f"chiqar:{OTHER}")
    assert mj.of(OTHER) is None


def test_delete_removes_file_and_does_not_renew_trial(mj, tg, monkeypatch):
    b, db = join(mj, tg)
    put(db, y("harajat", 5))
    path = mj.folder / f"{b['id']}.db"
    assert path.exists()
    press(mj, f"daftar_ochir:{b['id']}", OTHER)
    assert path.exists()
    press(mj, f"daftar_ochir:{b['id']}")
    assert not path.exists() and mj.of(OWNER) is None and mj.all() == []
    monkeypatch.setattr(baza, "now", lambda: NOW + timedelta(days=30))
    new, db2 = join(mj, tg)
    assert new["id"] != b["id"] and new["until"] == b["until"] and baza.rows(db2, ["harajat"]) == []


def test_admin_list_has_no_ledger_data(mj, tg):
    _, db = join(mj, tg)
    put(db, y("qarz", 123_456, "Akmal"))
    bot.handle_update(mj, msg(1, "/mijozlar", chat=ADMIN))
    assert "14 kun qoldi" not in texts(tg)[0] and "13 kun qoldi" in texts(tg)[0]
    assert "123" not in texts(tg)[0] and "Akmal" not in texts(tg)[0]


def test_env_file_does_not_override_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("BOR_EDI", "eski")
    monkeypatch.setenv("YANGI_X", "")
    monkeypatch.delenv("YANGI_X")
    (tmp_path / ".env").write_text("\ufeff# izoh=1\nBOR_EDI=yangi\nYANGI_X = 'a=b'\n", encoding="utf-8")
    bot.load_env(tmp_path / ".env")
    import os
    assert os.environ["BOR_EDI"] == "eski" and os.environ.pop("YANGI_X") == "a=b"


def test_token_never_reaches_error_text(monkeypatch):
    monkeypatch.setenv("HISOBCHI_BOT_TOKEN", "123:SECRET")
    monkeypatch.setattr(bot, "API", "http://127.0.0.1:9")
    for call in (lambda: bot.api("getMe"), lambda: bot.download("x")):
        with pytest.raises(bot.TelegramError) as e:
            call()
        assert "SECRET" not in str(e.value) and e.value.__cause__ is None


def test_reminders_fire_once_and_kassa_nag_stops(mj, tg):
    _, db = join(mj, tg)
    put(db, y("qarz", 2_000_000, "Akmal", muddat=TODAY))

    def at(h, minute=0):
        tg.clear()
        bot.run_reminders(mj, datetime(2026, 12, 23, h, minute, tzinfo=baza.TASHKENT))
        return texts(tg)
    assert at(8, 59) == []
    assert "Akmal: 2 000 000, bugun" in at(9)[0]
    assert at(9, 5) == []
    assert at(13) == []  # bugun yozuv bor, tushki eslatma kerak emas
    assert "kassa qancha" in at(22)[0]
    put(db, y("kassa", 1))
    assert at(23) == []


def test_monthly_report_comes_with_file(mj, tg):
    _, db = join(mj, tg)
    put(db, y("kassa", 10))
    bot.run_reminders(mj, datetime(2027, 1, 1, 9, 0, tzinfo=baza.TASHKENT))
    assert "Dekabr" in texts(tg)[0] and "sendDocument" in [m for m, _ in tg]


# ---------- Gemini so'rovi (soxta server) ----------

@pytest.fixture
def gemini(monkeypatch):
    seen, replies = [], []

    class R:
        def __init__(self, code, data):
            self.status_code, self.data, self.text = code, data, "xato"

        def json(self):
            return self.data

    def post(url, json, headers, timeout):
        seen.append((url.split("/")[-1], json, headers))
        return R(*replies.pop(0))
    monkeypatch.setenv("GEMINI_API_KEY", "MAXFIY")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.setattr(tushunish.requests, "post", post)
    return seen, replies


def answer(result, finish="STOP"):
    text = result if isinstance(result, str) else json.dumps(result)
    return 200, {"candidates": [{"finishReason": finish, "content": {"parts": [{"text": "o'y", "thought": True}, {"text": text}]}}],
                 "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 7, "thoughtsTokenCount": 3}}


def test_gemini_hears_voice_and_falls_back_to_second_model(gemini):
    seen, replies = gemini
    data = json.loads(n(y("qarz", 2_000_000, "Akmal", muddat=date(2026, 12, 25)), ochirish=[3, 99]).model_dump_json()) | {"eshitilgan": " guruch oldim "}
    replies += [(429, {}), answer(data)]
    r = tushunish.understand(None, "daftar", {3}, b"OGG")
    assert r.matn == "guruch oldim" and r.natija.ochirish == [3] and (r.tokens_in, r.tokens_out) == (50, 10)
    assert [s[0] for s in seen] == ["gemini-3.8-flash:generateContent", "gemini-3.5-flash-lite:generateContent"]
    assert base64.b64decode(seen[0][1]["contents"][0]["parts"][1]["inlineData"]["data"]) == b"OGG"
    assert "eshitilgan" in seen[0][1]["generationConfig"]["responseFormat"]["text"]["schema"]["properties"]


@pytest.mark.parametrize("replies_, error", [
    ([(429, {}), (429, {})], tushunish.LimitTugadi), ([(429, {}), (503, {})], tushunish.LimitTugadi), ([(503, {}), (503, {})], tushunish.NotUnderstood),
    ([(400, {})], tushunish.NotUnderstood), ([answer("{}")], tushunish.NotUnderstood), ([answer("{", "MAX_TOKENS")], tushunish.NotUnderstood),
    ([(200, {"promptFeedback": {}})], tushunish.NotUnderstood)])
def test_gemini_errors_are_sorted_into_wait_or_retry(gemini, replies_, error):
    gemini[1].extend(replies_)
    with pytest.raises(error) as e:
        tushunish.understand("gap", "daftar", set())
    assert "MAXFIY" not in str(e.value)


# ---------- Claude so'rovi (haqiqiy SDK, soxta server) ----------

@pytest.fixture
def claude(monkeypatch):
    pytest.importorskip("anthropic")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    seen, reply = [], {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
            body = json.dumps({"id": "m", "type": "message", "role": "assistant", "model": "x", "stop_reason": reply.get("stop", "end_turn"),
                               "stop_sequence": None, "content": [{"type": "text", "text": reply["text"]}] if reply.get("text") else [],
                               "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    s = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    monkeypatch.setenv("ANTHROPIC_BASE_URL", f"http://127.0.0.1:{s.server_port}")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    yield seen, reply
    s.shutdown()


def test_understand_parses_and_ignores_ids_it_was_not_shown(claude):
    seen, reply = claude
    reply["text"] = n(y("qarz", 2_000_000, "Akmal", "guruch", muddat=date(2026, 12, 25)), ochirish=[3, 99]).model_dump_json()
    r = tushunish.understand("gap", "daftar", {3})
    assert r.natija.yozuvlar[0].muddat == date(2026, 12, 25) and r.natija.ochirish == [3]
    schema = seen[0]["output_config"]["format"]["schema"]
    assert seen[0]["output_config"]["effort"] == "low" and schema["additionalProperties"] is False


@pytest.mark.parametrize("bad", [{"stop": "refusal"}, {"stop": "schema_enforcement_failed", "text": '{"yozuvlar": ['}, {"text": '{"a": 1}'}])
def test_unusable_answer_becomes_not_understood(claude, bad):
    claude[1].update(bad)
    with pytest.raises(tushunish.NotUnderstood):
        tushunish.understand("gap", "daftar", set())
