#!/usr/bin/env python3
"""Telegram kanaliga navbatdagi videoni joylash.

Ishlatish:
    python3 telegram/post.py            # navbatdagi postni joylaydi
    python3 telegram/post.py --dry-run  # nima joylanishini ko'rsatadi, yubormaydi
    python3 telegram/post.py --check    # bot tokeni va kanalga admin huquqini tekshiradi
    python3 telegram/post.py --extra    # extra_posts.json dan navbatdagi matn/so'rovnoma postini joylaydi

Bot tokeni TELEGRAM_BOT_TOKEN muhit o'zgaruvchisidan olinadi (muhit sozlamalarida
egasi o'zi kiritadi, chatga yozilmaydi). Tokenni hech qachon chop etma.

Fayllar (shu papkada):
    posts.json  - [{"slug", "video", "caption_html"}], chiqarish tartibida
    videos.json - {"<video>": "https://...mp4"} yoki repodagi fayl yo'li
    log.md      - joylangan postlar jurnali (slug bo'yicha takrorlanmaydi)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CHANNEL = "@creator_abdulaziz_ai"
MAX_BYTES = 48 * 1024 * 1024  # Bot API upload limiti 50 MB
TASHKENT = timezone(timedelta(hours=5))


def api(method, **kw):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        sys.exit("TELEGRAM_BOT_TOKEN topilmadi: muhit sozlamalariga qo'shing va yangi sessiya oching.")
    r = requests.post(f"https://api.telegram.org/bot{token}/{method}", timeout=600, **kw)
    data = r.json()
    if not data.get("ok"):
        sys.exit(f"Telegram xatosi ({method}): {data.get('description')}")
    return data["result"]


def posted_slugs():
    log = HERE / "log.md"
    if not log.exists():
        return set()
    return set(re.findall(r"^\| [^|]+ \| ([\w-]+) \|", log.read_text(), re.M))


def fetch_video(src, workdir):
    if src.startswith("git:"):  # git:<branch>:<path> - boshqa branchdagi fayl
        _, branch, rel = src.split(":", 2)
        subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", branch], check=True)
        out = Path(workdir) / "src.mp4"
        with open(out, "wb") as f:
            subprocess.run(["git", "-C", str(REPO), "show", f"origin/{branch}:{rel}"], stdout=f, check=True)
        src = str(out)
    path = Path(src) if not src.startswith("http") else None
    if path is None:
        out = Path(workdir) / "src.mp4"
        with requests.get(src, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(out, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        path = out
    elif not path.is_absolute():
        path = REPO / path
    if path.stat().st_size <= MAX_BYTES:
        return path
    # 48 MB dan katta bo'lsa, sifatni saqlab siqamiz
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())
    vbit = int((MAX_BYTES * 8 * 0.92) / dur) - 128_000
    small = Path(workdir) / "small.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-c:v", "libx264",
                    "-preset", "medium", "-b:v", str(vbit), "-maxrate", str(vbit), "-bufsize", str(vbit * 2),
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(small)], check=True)
    return small


def video_meta(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", str(path)])
    j = json.loads(out)
    s = j["streams"][0]
    return s["width"], s["height"], int(float(j["format"]["duration"]))


def log_post(slug, link):
    log = HERE / "log.md"
    if not log.exists():
        log.write_text("# Telegram kanal jurnali (@creator_abdulaziz_ai)\n\n| sana (Toshkent) | slug | havola |\n|---|---|---|\n")
    with open(log, "a") as f:
        f.write(f"| {datetime.now(TASHKENT):%Y-%m-%d %H:%M} | {slug} | {link} |\n")


def post_extra(dry):
    posts = json.loads((HERE / "extra_posts.json").read_text())
    done = posted_slugs()
    nxt = next((p for p in posts if p["slug"] not in done), None)
    if nxt is None:
        print("Navbatda post qolmadi.")
        return
    if dry:
        print(f"Navbatdagi: {nxt['slug']} ({nxt['type']})\n\n{nxt.get('text_html') or nxt.get('question')}")
        for o in nxt.get("options", []):
            print(" -", o)
        return
    if nxt["type"] == "poll":
        msg = api("sendPoll", json={"chat_id": CHANNEL, "question": nxt["question"],
                                    "options": [{"text": o} for o in nxt["options"]], "is_anonymous": True})
    else:
        msg = api("sendMessage", json={"chat_id": CHANNEL, "text": nxt["text_html"], "parse_mode": "HTML",
                                       "link_preview_options": {"is_disabled": True}})
    link = f"https://t.me/{CHANNEL.lstrip('@')}/{msg['message_id']}"
    log_post(nxt["slug"], link)
    print(f"Joylandi: {nxt['slug']} -> {link}")


def main():
    args = sys.argv[1:]
    if "--extra" in args:
        post_extra("--dry-run" in args)
        return
    if "--check" in args:
        me = api("getMe")
        admins = api("getChatAdministrators", data={"chat_id": CHANNEL})
        mine = [a for a in admins if a["user"]["id"] == me["id"]]
        ok = bool(mine) and mine[0].get("can_post_messages", True)
        yes, no = "ha", "yo'q"
        print(f"Bot: @{me['username']}. Kanalda admin: {yes if mine else no}. Post qila oladi: {yes if ok else no}.")
        return
    posts = json.loads((HERE / "posts.json").read_text())
    videos = json.loads((HERE / "videos.json").read_text())
    done = posted_slugs()
    nxt = next((p for p in posts if p["slug"] not in done), None)
    if nxt is None:
        print("Navbatda post qolmadi.")
        return
    src = videos.get(nxt["video"])
    if not src:
        sys.exit(f"'{nxt['video']}' videosi uchun manba videos.json da yo'q.")
    if "--dry-run" in args:
        print(f"Navbatdagi: {nxt['slug']} | video: {src}\n\n{nxt['caption_html']}")
        return
    with tempfile.TemporaryDirectory() as wd:
        path = fetch_video(src, wd)
        w, h, d = video_meta(path)
        with open(path, "rb") as f:
            msg = api("sendVideo", data={"chat_id": CHANNEL, "caption": nxt["caption_html"], "parse_mode": "HTML",
                                         "supports_streaming": "true", "width": w, "height": h, "duration": d},
                      files={"video": ("video.mp4", f, "video/mp4")})
    link = f"https://t.me/{CHANNEL.lstrip('@')}/{msg['message_id']}"
    log_post(nxt["slug"], link)
    print(f"Joylandi: {nxt['slug']} -> {link}")


if __name__ == "__main__":
    main()
