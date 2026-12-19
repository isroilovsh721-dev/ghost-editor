"""menu.txt dan menyuni bazaga yuklaydi. Qayta ishga tushirsa — narxlarni yangilaydi, takrorlamaydi.

    python import_menu.py            # menu.txt ni yuklash
    python import_menu.py boshqa.txt
"""
import sys

import db

LQ = "\u2018"  # o‘, g‘ uchun chiroyli apostrof


def nice(s):
    return s.replace("'", LQ).strip()


def main(path="menu.txt"):
    db.init()
    cats = {c["name"]: c["id"] for c in db.categories()}
    cat_id, added, updated, hidden = None, 0, 0, 0
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or (line.startswith("#") and not line.startswith("##")):
            continue
        if line.startswith("##"):
            name = nice(line[2:])
            cat_id = cats.get(name) or db.add_category(name)
            cats[name] = cat_id
            continue
        if cat_id is None or "=" not in line:
            print("Tushunilmadi, o'tkazib yuborildi:", line)
            continue
        name, price = line.rsplit("=", 1)
        name = nice(name)
        price = int("".join(ch for ch in price if ch.isdigit()) or 0)
        same = [i for i in db.items(cat_id) if i["name"] == name]
        if same:
            db.update_item(same[0]["id"], price=price, available=int(price > 0))
            updated += 1
        else:
            iid = db.add_item(cat_id, name, price)
            if price <= 0:
                db.update_item(iid, available=0)
            added += 1
        hidden += price <= 0
    print(f"Tayyor: {added} ta yangi, {updated} ta yangilandi. Narxsiz (yashirin): {hidden} ta.")


if __name__ == "__main__":
    main(*sys.argv[1:2])
