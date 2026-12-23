"""hisobchi (oshxona hisobchisi boti) testlari. Telegram va Claude o'rnida soxta javoblar; haqiqiy xizmatlarga so'rov ketmaydi.

    pip install -r hisobchi/requirements.txt pytest && pytest tests/test_hisobchi.py
"""
import json
import sys
import threading
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hisobchi"))
pytest.importorskip("anthropic")
import baza  # noqa: E402
import bot  # noqa: E402
import ovoz  # noqa: E402
import tushunish  # noqa: E402
from tushunish import Natija, Yozuv  # noqa: E402

TODAY = date(2026, 12, 23)  # chorshanba
OWNER = 777


def y(turi, summa, kim=None, izoh="", sana=TODAY, muddat=None, kategoriya="boshqa", oylik_kuni=None, shubhali=False):
    return Yozuv(turi=turi, summa=summa, kategoriya=kategoriya, kim=kim, izoh=izoh, sana=sana, muddat=muddat, oylik_kuni=oylik_kuni, shubhali=shubhali)


def n(*yozuvlar, ochirish=(), sorov="yoq", savol=None):
    return Natija(yozuvlar=list(yozuvlar), ochirish=list(ochirish), sorov=sorov, savol=savol)


@pytest.fixture
def db():
    return baza.connect(":memory:")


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
def tg(db, monkeypatch):
    """Soxta Telegram: yuborilgan so'rovlar ro'yxati."""
    calls = []
    monkeypatch.setenv("HISOBCHI_KOD", "maxfiy-kod")
    monkeypatch.setattr(bot, "api", lambda method, files=None, **p: calls.append((method, p)) or {})
    monkeypatch.setattr(bot, "download", lambda file_id: b"ogg")
    return calls


def msg(i, text=None, chat=OWNER, when=datetime(2026, 12, 23, 11, 0, tzinfo=baza.TASHKENT)):
    m = {"message_id": i, "date": int(when.timestamp()), "chat": {"id": chat, "type": "private"}, "from": {"id": chat, "first_name": "Ega"}}
    return {"update_id": i, "message": m | ({"text": text} if text else {"voice": {"file_id": "f", "duration": 9}})}


def texts(calls):
    return [p["text"] for m, p in calls if m == "sendMessage"]


def join(db, tg):
    bot.handle_update(db, msg(1, "/start maxfiy-kod"))
    tg.clear()


def test_stranger_is_refused_and_nothing_is_stored(db, tg):
    for i, t in enumerate(["/start", "/start xato", "go'sht 900 ming", "📊 Bugun", "/fayl"]):
        bot.handle_update(db, msg(i, t, chat=5))
    assert len(tg) == 5 and all("shaxsiy bot" in t for t in texts(tg))
    assert db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0


def test_voice_is_recorded_once_and_can_be_undone(db, tg, monkeypatch):
    join(db, tg)
    monkeypatch.setattr(ovoz, "transcribe", lambda audio, names: "go'shtga to'qqiz yuz")
    monkeypatch.setattr(tushunish, "understand", lambda *a: n(y("harajat", 900_000, izoh="go'sht", shubhali=True)))
    for _ in range(2):  # Telegram bir xabarni ikki marta bersa ham
        bot.handle_update(db, msg(2))
        bot.process_pending(db)
    assert len(baza.rows(db, ["harajat"])) == 1 and len(tg) == 1
    text, markup = tg[0][1]["text"], tg[0][1]["reply_markup"]
    assert "go'sht: 900 000 ❓" in text and "Eshitganim: «go'shtga to'qqiz yuz»" in text
    data = markup["inline_keyboard"][0][0]["callback_data"]
    bot.handle_update(db, {"update_id": 9, "callback_query": {"id": "q", "from": {"id": 5}, "data": data}})
    assert len(baza.rows(db, ["harajat"])) == 1  # begona odam o'chira olmaydi
    bot.handle_update(db, {"update_id": 9, "callback_query": {"id": "q", "from": {"id": OWNER}, "data": data}})
    assert baza.rows(db, ["harajat"]) == []


def test_unclear_amount_asks_and_records_nothing(db, tg, monkeypatch):
    join(db, tg)
    monkeypatch.setattr(tushunish, "understand", lambda *a: n(savol="Go'shtga qancha ketdi?"))
    bot.handle_update(db, msg(2, "go'sht oldim to'qqirizmi"))
    bot.process_pending(db)
    assert texts(tg) == ["❓ Go'shtga qancha ketdi?"] and "inline_keyboard" not in tg[0][1]["reply_markup"]


def test_failure_is_announced_retried_without_new_stt_then_given_up_loudly(db, tg, monkeypatch):
    join(db, tg)
    stt, clock = [], [1000.0]
    monkeypatch.setattr(bot.time, "time", lambda: clock[0])
    monkeypatch.setattr(ovoz, "transcribe", lambda *a: stt.append(1) or "matn")

    def fail(*a):
        raise tushunish.NotUnderstood("x")
    monkeypatch.setattr(tushunish, "understand", fail)
    bot.handle_update(db, msg(2))
    bot.process_pending(db)
    bot.process_pending(db)  # vaqti kelmaguncha qayta urinmaydi
    assert len(texts(tg)) == 1 and "qayta urinaman" in texts(tg)[0]
    for _ in range(10):
        clock[0] += 3600
        bot.process_pending(db)
    assert len(stt) == 1 and len(texts(tg)) == 2 and "hisobga TUSHMADI" in texts(tg)[1]


def test_reply_is_resent_but_entry_is_not_duplicated_when_telegram_is_down(db, tg, monkeypatch):
    join(db, tg)
    monkeypatch.setattr(tushunish, "understand", lambda *a: n(y("harajat", 5)))
    ok = bot.api

    def down(*a, **k):
        raise bot.TelegramError("sendMessage: ConnectionError")
    bot.handle_update(db, msg(2, "x"))
    monkeypatch.setattr(bot, "api", down)
    bot.process_pending(db)
    monkeypatch.setattr(bot, "api", ok)
    bot.process_pending(db)
    assert len(baza.rows(db, ["harajat"])) == 1 and len(texts(tg)) == 1


def test_token_never_reaches_error_text(monkeypatch):
    monkeypatch.setenv("HISOBCHI_BOT_TOKEN", "123:SECRET")
    monkeypatch.setattr(bot, "API", "http://127.0.0.1:9")
    for call in (lambda: bot.api("getMe"), lambda: bot.download("x")):
        with pytest.raises(bot.TelegramError) as e:
            call()
        assert "SECRET" not in str(e.value) and e.value.__cause__ is None


def test_reminders_fire_once_and_kassa_nag_stops(db, tg):
    join(db, tg)
    put(db, y("qarz", 2_000_000, "Akmal", muddat=TODAY))

    def at(h, minute=0):
        tg.clear()
        bot.run_reminders(db, datetime(2026, 12, 23, h, minute, tzinfo=baza.TASHKENT))
        return texts(tg)
    assert at(8, 59) == []
    assert "Akmal: 2 000 000, bugun" in at(9)[0]
    assert at(9, 5) == []
    assert at(13) == []  # bugun yozuv bor, tushki eslatma kerak emas
    assert "kassa qancha" in at(22)[0]
    put(db, y("kassa", 1))
    assert at(23) == []


def test_monthly_report_comes_with_file(db, tg):
    join(db, tg)
    put(db, y("kassa", 10))
    bot.run_reminders(db, datetime(2027, 1, 1, 9, 0, tzinfo=baza.TASHKENT))
    assert "Dekabr" in texts(tg)[0] and "sendDocument" in [m for m, _ in tg]


# ---------- Claude so'rovi (haqiqiy SDK, soxta server) ----------

@pytest.fixture
def claude(monkeypatch):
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
    assert r.yozuvlar[0].muddat == date(2026, 12, 25) and r.ochirish == [3]
    schema = seen[0]["output_config"]["format"]["schema"]
    assert seen[0]["output_config"]["effort"] == "low" and schema["additionalProperties"] is False


@pytest.mark.parametrize("bad", [{"stop": "refusal"}, {"stop": "schema_enforcement_failed", "text": '{"yozuvlar": ['}, {"text": '{"a": 1}'}])
def test_unusable_answer_becomes_not_understood(claude, bad):
    claude[1].update(bad)
    with pytest.raises(tushunish.NotUnderstood):
        tushunish.understand("gap", "daftar", set())
