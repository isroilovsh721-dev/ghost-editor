"""Mijozlar (bizneslar), a'zolar, obuna va sarf: umumiy baza. Pul yozuvlari bu yerda EMAS.

Har biznesning hisobi alohida faylda turadi (data/daftarlar/<id>.db), shuning uchun
bir mijozning so'rovi boshqa mijozning yozuvini ko'ra olmaydi.
"""
import secrets
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import baza

SCHEMA = """
CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, owner INTEGER, created TEXT,
    until TEXT,                         -- obuna yoki sinovning oxirgi kuni (shu kun ham kiradi)
    invite TEXT,                        -- bir martalik taklif kodi
    deleted INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS members (chat_id INTEGER PRIMARY KEY, biz INTEGER, name TEXT);
CREATE TABLE IF NOT EXISTS usage (
    biz INTEGER, day TEXT, messages INTEGER DEFAULT 0, tokens_in INTEGER DEFAULT 0, tokens_out INTEGER DEFAULT 0,
    PRIMARY KEY (biz, day));
"""


class Mijozlar:
    def __init__(self, folder):
        self.folder = Path(folder) / "daftarlar"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(Path(folder) / "mijozlar.db")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self._open = {}

    def daftar(self, biz):
        if biz not in self._open:
            self._open[biz] = baza.connect(self.folder / f"{biz}.db")
        return self._open[biz]

    # ---------- biznes va a'zolar ----------

    def get(self, biz):
        return self.db.execute("SELECT * FROM businesses WHERE id=? AND deleted=0", (biz,)).fetchone()

    def all(self):
        return self.db.execute("SELECT * FROM businesses WHERE deleted=0 ORDER BY id").fetchall()

    def of(self, chat_id):
        """Shu odam qaysi biznesda? Bir odam = bitta biznes."""
        m = self.db.execute("SELECT biz FROM members WHERE chat_id=?", (chat_id,)).fetchone()
        return self.get(m["biz"]) if m else None

    def members(self, biz):
        return self.db.execute("SELECT * FROM members WHERE biz=? ORDER BY rowid", (biz,)).fetchall()

    def create(self, chat_id, name, today, trial_days):
        """Yangi biznes. Daftarini o'chirib qayta ochgan odamga sinov muddati qaytadan berilmaydi."""
        old = self.db.execute("SELECT MAX(until) FROM businesses WHERE owner=?", (chat_id,)).fetchone()[0]
        until = old or (today + timedelta(days=trial_days - 1)).isoformat()
        with self.db:
            biz = self.db.execute("INSERT INTO businesses (name, owner, created, until) VALUES (?,?,?,?)",
                                  (name, chat_id, today.isoformat(), until)).lastrowid
            self.db.execute("INSERT INTO members VALUES (?,?,?)", (chat_id, biz, name))
        return self.get(biz)

    def new_invite(self, biz):
        code = secrets.token_urlsafe(16)
        with self.db:
            self.db.execute("UPDATE businesses SET invite=? WHERE id=?", (code, biz))
        return code

    def join(self, chat_id, name, code):
        """Taklif kodi bilan qo'shiladi; kod bir marta ishlaydi. -> biznes yoki None"""
        b = self.db.execute("SELECT * FROM businesses WHERE invite=? AND deleted=0", (code,)).fetchone()
        if b:
            with self.db:
                self.db.execute("INSERT INTO members VALUES (?,?,?)", (chat_id, b["id"], name))
                self.db.execute("UPDATE businesses SET invite=NULL WHERE id=?", (b["id"],))
        return b

    def remove_member(self, biz, chat_id):
        with self.db:
            return self.db.execute("DELETE FROM members WHERE biz=? AND chat_id=? AND chat_id<>(SELECT owner FROM businesses WHERE id=?)",
                                   (biz, chat_id, biz)).rowcount > 0

    def delete(self, biz):
        """Daftar faylini butunlay o'chiradi. Faqat ega va muddat qoladi (sinov ikki marta olinmasin)."""
        self.daftar(biz).close()
        del self._open[biz]
        (self.folder / f"{biz}.db").unlink()
        with self.db:
            self.db.execute("DELETE FROM members WHERE biz=?", (biz,))
            self.db.execute("UPDATE businesses SET deleted=1, invite=NULL, name=NULL WHERE id=?", (biz,))

    # ---------- obuna va sarf ----------

    def extend(self, biz, days, today):
        """Obunani uzaytiradi: tugamagan bo'lsa oxiridan, tugagan bo'lsa bugundan boshlab. -> oxirgi kun"""
        start = max(date.fromisoformat(self.get(biz)["until"]), today - timedelta(days=1))
        until = start + timedelta(days=days)
        with self.db:
            self.db.execute("UPDATE businesses SET until=? WHERE id=?", (until.isoformat(), biz))
        return until

    def add_usage(self, biz, day, messages=0, tokens_in=0, tokens_out=0):
        with self.db:
            self.db.execute("INSERT INTO usage VALUES (?,?,?,?,?) ON CONFLICT DO UPDATE SET messages=messages+excluded.messages, "
                            "tokens_in=tokens_in+excluded.tokens_in, tokens_out=tokens_out+excluded.tokens_out",
                            (biz, day.isoformat(), messages, tokens_in, tokens_out))

    def usage(self, biz, since):
        return self.db.execute("SELECT COALESCE(SUM(messages),0) messages, COALESCE(SUM(tokens_in),0) tokens_in, "
                               "COALESCE(SUM(tokens_out),0) tokens_out FROM usage WHERE biz=? AND day>=?", (biz, since.isoformat())).fetchone()


def days_left(b, today):
    """0 = bugun oxirgi kun, manfiy = tugagan."""
    return (date.fromisoformat(b["until"]) - today).days
