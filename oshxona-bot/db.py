"""SQLite ma'lumotlar bazasi: menyu, savat, buyurtmalar, stol bronlari, sozlamalar."""
import json
import sqlite3
import time
from contextlib import closing

DB_PATH = "oshxona.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    pos INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cat_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    descr TEXT NOT NULL DEFAULT '',
    price INTEGER NOT NULL,
    photo TEXT,
    available INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS cart (
    user_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    qty INTEGER NOT NULL,
    PRIMARY KEY (user_id, item_id)
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    user_name TEXT,
    kind TEXT NOT NULL,              -- delivery | pickup
    items TEXT NOT NULL,             -- JSON: [[name, price, qty], ...]
    subtotal INTEGER NOT NULL,
    delivery_fee INTEGER NOT NULL DEFAULT 0,
    total INTEGER NOT NULL,
    address TEXT,
    lat REAL, lon REAL,
    pickup_time TEXT,
    phone TEXT,
    comment TEXT,
    receipt TEXT,                    -- to'lov cheki rasmi (file_id)
    status TEXT NOT NULL,
    created INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    time TEXT NOT NULL,
    people TEXT NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    status TEXT NOT NULL,
    created INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS posted (      -- buyurtma/bron xabarlari qaysi chatlarga yuborilgani
    kind TEXT NOT NULL,                  -- order | booking
    ref_id INTEGER NOT NULL,
    chat_id INTEGER NOT NULL,
    message_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS user_tables (  -- mijoz QR/NFC orqali qaysi stolda o'tirgani
    user_id INTEGER PRIMARY KEY,
    table_no INTEGER NOT NULL,
    since INTEGER NOT NULL
);
"""

DEFAULT_SETTINGS = {
    "card": "",                 # to'lov uchun karta raqami
    "card_owner": "",           # karta egasi
    "delivery_fee": "0",
    "contact": "📞 Aloqa uchun ma'lumot hali kiritilmagan.",
    "tables": "0",              # stollar soni (QR kartalar uchun); 0 = hali kiritilmagan
}
TABLE_TTL = 4 * 3600            # stol rejimi 4 soatdan keyin o'z-o'zidan tugaydi


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def init():
    with closing(conn()) as c, c:
        c.executescript(SCHEMA)
        cols = {r[1] for r in c.execute("PRAGMA table_info(orders)")}
        if "table_no" not in cols:
            c.execute("ALTER TABLE orders ADD COLUMN table_no INTEGER")
        for k, v in DEFAULT_SETTINGS.items():
            c.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (k, v))


# ---------- sozlamalar ----------
def get_setting(key):
    with closing(conn()) as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r["value"] if r else DEFAULT_SETTINGS.get(key, "")


def set_setting(key, value):
    with closing(conn()) as c, c:
        c.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (key, str(value)))


# ---------- menyu ----------
def categories():
    with closing(conn()) as c:
        return c.execute("SELECT * FROM categories ORDER BY pos, id").fetchall()


def category(cat_id):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM categories WHERE id=?", (cat_id,)).fetchone()


def add_category(name):
    with closing(conn()) as c, c:
        pos = c.execute("SELECT COALESCE(MAX(pos), 0) + 1 FROM categories").fetchone()[0]
        return c.execute("INSERT INTO categories(name, pos) VALUES (?, ?)", (name, pos)).lastrowid


def rename_category(cat_id, name):
    with closing(conn()) as c, c:
        c.execute("UPDATE categories SET name=? WHERE id=?", (name, cat_id))


def delete_category(cat_id):
    with closing(conn()) as c, c:
        c.execute("DELETE FROM categories WHERE id=?", (cat_id,))


def items(cat_id, only_available=False):
    q = "SELECT * FROM items WHERE cat_id=?" + (" AND available=1" if only_available else "") + " ORDER BY id"
    with closing(conn()) as c:
        return c.execute(q, (cat_id,)).fetchall()


def item(item_id):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()


def add_item(cat_id, name, price, descr="", photo=None):
    with closing(conn()) as c, c:
        return c.execute("INSERT INTO items(cat_id, name, descr, price, photo) VALUES (?, ?, ?, ?, ?)",
                         (cat_id, name, descr, price, photo)).lastrowid


def update_item(item_id, **fields):
    allowed = {"name", "descr", "price", "photo", "available", "cat_id"}
    fields = {k: v for k, v in fields.items() if k in allowed}
    if not fields:
        return
    sets = ", ".join(f"{k}=?" for k in fields)
    with closing(conn()) as c, c:
        c.execute(f"UPDATE items SET {sets} WHERE id=?", (*fields.values(), item_id))


def delete_item(item_id):
    with closing(conn()) as c, c:
        c.execute("DELETE FROM items WHERE id=?", (item_id,))


# ---------- savat ----------
def cart(user_id):
    with closing(conn()) as c:
        return c.execute(
            "SELECT i.id, i.name, i.price, i.available, ct.qty FROM cart ct JOIN items i ON i.id = ct.item_id "
            "WHERE ct.user_id=? ORDER BY i.name", (user_id,)).fetchall()


def cart_add(user_id, item_id, delta=1):
    with closing(conn()) as c, c:
        c.execute("INSERT INTO cart(user_id, item_id, qty) VALUES (?, ?, 0) "
                  "ON CONFLICT(user_id, item_id) DO NOTHING", (user_id, item_id))
        c.execute("UPDATE cart SET qty = qty + ? WHERE user_id=? AND item_id=?", (delta, user_id, item_id))
        c.execute("DELETE FROM cart WHERE user_id=? AND qty <= 0", (user_id,))


def cart_qty(user_id, item_id):
    with closing(conn()) as c:
        r = c.execute("SELECT qty FROM cart WHERE user_id=? AND item_id=?", (user_id, item_id)).fetchone()
    return r["qty"] if r else 0


def cart_clear(user_id):
    with closing(conn()) as c, c:
        c.execute("DELETE FROM cart WHERE user_id=?", (user_id,))


# ---------- buyurtmalar ----------
def create_order(**o):
    o.setdefault("created", int(time.time()))
    o["items"] = json.dumps(o["items"], ensure_ascii=False)
    keys = ", ".join(o)
    with closing(conn()) as c, c:
        return c.execute(f"INSERT INTO orders({keys}) VALUES ({', '.join('?' * len(o))})",
                         tuple(o.values())).lastrowid


def order(order_id):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()


def user_orders(user_id, limit=5):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT ?",
                         (user_id, limit)).fetchall()


def set_order_status(order_id, status):
    with closing(conn()) as c, c:
        c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))


# ---------- bronlar ----------
def create_booking(**b):
    b.setdefault("created", int(time.time()))
    keys = ", ".join(b)
    with closing(conn()) as c, c:
        return c.execute(f"INSERT INTO bookings({keys}) VALUES ({', '.join('?' * len(b))})",
                         tuple(b.values())).lastrowid


def booking(booking_id):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM bookings WHERE id=?", (booking_id,)).fetchone()


def set_booking_status(booking_id, status):
    with closing(conn()) as c, c:
        c.execute("UPDATE bookings SET status=? WHERE id=?", (status, booking_id))


# ---------- yuborilgan xabarlar ----------
def add_posted(kind, ref_id, chat_id, message_id):
    with closing(conn()) as c, c:
        c.execute("INSERT INTO posted VALUES (?, ?, ?, ?)", (kind, ref_id, chat_id, message_id))


def posted(kind, ref_id):
    with closing(conn()) as c:
        return c.execute("SELECT chat_id, message_id FROM posted WHERE kind=? AND ref_id=?",
                         (kind, ref_id)).fetchall()


# ---------- stol rejimi ----------
def set_user_table(user_id, table_no):
    with closing(conn()) as c, c:
        r = c.execute("SELECT table_no, since FROM user_tables WHERE user_id=?", (user_id,)).fetchone()
        if r and r["table_no"] == table_no and time.time() - r["since"] <= TABLE_TTL:
            return  # o'sha stolning QR'ini qayta skanerlash hisobni nolga tushirmaydi
        c.execute("INSERT OR REPLACE INTO user_tables VALUES (?, ?, ?)", (user_id, table_no, int(time.time())))


def user_table(user_id):
    """(stol raqami, qachondan) yoki None — muddati o'tgan bo'lsa None."""
    with closing(conn()) as c:
        r = c.execute("SELECT table_no, since FROM user_tables WHERE user_id=?", (user_id,)).fetchone()
    if not r or time.time() - r["since"] > TABLE_TTL:
        return None
    return r["table_no"], r["since"]


def clear_user_table(user_id):
    with closing(conn()) as c, c:
        c.execute("DELETE FROM user_tables WHERE user_id=?", (user_id,))


def table_orders(user_id, table_no, since):
    with closing(conn()) as c:
        return c.execute("SELECT * FROM orders WHERE user_id=? AND kind='table' AND table_no=? AND created>=? "
                         "AND status!='rejected' ORDER BY id", (user_id, table_no, since)).fetchall()
