"""Oddiy gapni hisob yozuvlariga aylantirish (Claude, qat'iy JSON sxema bilan)."""
import os
from datetime import date, timedelta
from typing import Literal, Optional

import anthropic
from pydantic import BaseModel, Field, ValidationError

import baza

MODEL = os.environ.get("CLAUDE_MODEL") or "claude-opus-5-6"
WEEKDAYS = "dushanba seshanba chorshanba payshanba juma shanba yakshanba".split()


class Yozuv(BaseModel):
    turi: Literal["kassa", "harajat", "qarz", "qarz_tolov", "menga_qarz", "menga_tolov", "oylik_belgila", "oylik_tolov"]
    summa: int = Field(description="Butun son, so'mda")
    kategoriya: Literal["mahsulot", "kommunal", "ijara", "transport", "jihoz", "xodim", "boshqa"]
    kim: Optional[str] = Field(description="Odam yoki tashkilot, bosh kelishikda: Akmaldan -> Akmal")
    izoh: str = Field(description="Qisqa izoh, masalan: go'sht 10 kg")
    sana: date = Field(description="Voqea bo'lgan kun")
    muddat: Optional[date] = Field(description="Faqat qarz va menga_qarz uchun: to'lash kuni")
    oylik_kuni: Optional[int] = Field(description="Faqat oylik_belgila uchun: oyning nechanchi kuni to'lanadi")
    shubhali: bool = Field(description="Summa yoki ma'noni taxmin qilgan bo'lsang true")


class Natija(BaseModel):
    yozuvlar: list[Yozuv]
    ochirish: list[int] = Field(description="O'chiriladigan eski yozuvlarning id raqamlari")
    sorov: Literal["yoq", "kun", "hafta", "oy", "qarzlar", "tolovlar", "oyliklar"]
    savol: Optional[str] = Field(description="Egasiga beriladigan bitta qisqa savol, kerak bo'lmasa null")


SYSTEM = """Sen kichik oshxonaning hisobchisisan. Oshxona egasi ish orasida ovozli xabar yuboradi, sen uni hisob yozuvlariga aylantirasan. Xabar ovozdan avtomatik yozib olingan: unda xato eshitilgan so'zlar, shevacha va ruscha so'zlar bo'ladi.

Yozuv turlari:
- kassa: kunlik tushum. Bir kun uchun bitta jami son. O'sha kunga kassa allaqachon yozilgan bo'lsa va egasi yangi son aytsa, eskisini `ochirish`ga qo'y. "Yana qo'shildi" desa, eskisini qoldir.
- harajat: puli hozir to'langan xarid yoki xizmat.
- qarz: biz berishimiz kerak bo'lgan pul. Nasiyaga olingan mahsulot ham, "ertaga gazga 500 ming to'lashim kerak" ham shu. Muddati aytilmagan bo'lsa ham yoz (`muddat` = null) va `savol`da "Akmalga qachon berasiz?" deb so'ra. Javobi kelganda qarzni muddati bilan qayta yozib, eskisini `ochirish`ga qo'y.
- qarz_tolov: ochiq qarzlar ro'yxatidagi odamga to'lov. Ro'yxatda u yo'q bo'lsa, bu harajat.
- menga_qarz: kimdir bizdan nasiyaga ovqat oldi yoki qarz oldi. menga_tolov: qaytardi.
- oylik_belgila: xodimning oylik maoshi va to'lov kuni. To'lov kuni aytilmasa, `savol`da so'ra. Xodim ishdan ketgan bo'lsa, summa 0.
- oylik_tolov: xodimga berilgan avans, oylik yoki kunlik haq.

Summalar:
- Hammasi so'mda, butun son. "olti million ikki yuz" = 6200000. "bir yarim million" = 1500000. "ikki yuz ellik ming" = 250000.
- Bozorda "ming" ko'pincha aytilmaydi: "go'shtga to'qqiz yuz" = 900000. Bunday hollarda `shubhali` = true.
- Summa aytilmagan yoki buzilib eshitilgan bo'lsa, HECH QACHON o'ylab topma. O'sha narsani yozma, `savol`da aniq nimani bilmaganingni so'ra: "Go'shtga qancha ketdi?" Qolgan aniq yozuvlarni baribir yoz.
- "10 kilo 90 mingdan" = kilosi 90 ming, jami 900000. Narx kilosigami yoki hammasigami noaniq bo'lsa, jami deb ol va `shubhali` = true.

Sanalar:
- "Kecha", "juma kuni", "ertaga" kabi so'zlarni bugungi sanaga qarab hisobla. Kun aytilmasa, `sana` = bugun. Kelajakdagi to'lov kuni `sana`ga emas, `muddat`ga yoziladi.

Tuzatish va o'chirish:
- "Go'sht 900 emas, 950 edi" desa, eski yozuv id'sini `ochirish`ga qo'y va to'g'ri yozuvni to'liq qayta yoz (o'sha `sana` bilan). "Oxirgisini o'chir" desa, faqat `ochirish`.
- Faqat berilgan ro'yxatdagi id'larni ishlat. Qaysi yozuv ekani noaniq bo'lsa, o'chirma, `savol` ber.
- Egasi sening oldingi savolingga javob berayotgan bo'lishi mumkin: oxirgi suhbatga qara.
- Bitta narsani ikki marta yozma.

Ismlar: tanish odamlar ro'yxatida bor bo'lsa, xuddi o'sha yozilishda yoz ("Dilshot" eshitilgan bo'lsa ham, ro'yxatda Dilshod bo'lsa, Dilshod).

Egasi so'rab qolsa, `sorov`ni belgila: kun ("bugun nimaga sarfladim"), hafta, oy, qarzlar ("kimdan qarzim bor"), tolovlar ("bugun kimga pul berishim kerak"), oyliklar. Aks holda "yoq".
Xabarda hisobga oid hech narsa bo'lmasa, hammasini bo'sh qoldir. `savol` va `izoh` o'zbek tilida, lotin yozuvida."""


class NotUnderstood(RuntimeError):
    """Claude'dan yaroqli javob kelmadi; xabar keyinroq qayta uriniladi."""


def context(db, today, msg_id):
    """Claude'ga beriladigan daftar holati. -> (matn, o'chirish mumkin bo'lgan id'lar)"""
    recent = db.execute("SELECT * FROM entries WHERE deleted_by IS NULL AND (day >= ? OR id > (SELECT COALESCE(MAX(id),0)-15 FROM entries)) "
                        "ORDER BY id DESC LIMIT 40", ((today - timedelta(days=1)).isoformat(),)).fetchall()[::-1]
    people = sorted({r["person"] for r in db.execute("SELECT DISTINCT person FROM entries WHERE deleted_by IS NULL AND person IS NOT NULL")})
    chat = db.execute("SELECT text, reply FROM messages WHERE id < ? AND text IS NOT NULL AND reply IS NOT NULL ORDER BY id DESC LIMIT 3",
                      (msg_id,)).fetchall()[::-1]
    parts = [
        f"Bugun: {today.isoformat()}, {WEEKDAYS[today.weekday()]}",
        "Oxirgi yozuvlar:\n" + ("\n".join(f"id={r['id']} [{r['day']}] {baza.entry_line(r)}" for r in recent) or "yo'q"),
        "Ochiq qarzlar:\n" + baza.debts_text(db, today),
        "Tanish odamlar: " + (", ".join(people) or "yo'q"),
        "Oxirgi suhbat:\n" + ("\n".join(f"Egasi: {m['text']}\nSen: {m['reply']}" for m in chat) or "yo'q"),
    ]
    return "\n\n".join(parts), {r["id"] for r in recent}, people


def understand(text, ctx, allowed_ids):
    client = anthropic.Anthropic()
    try:
        r = client.beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low"},
            system=SYSTEM,
            messages=[{"role": "user", "content": f"{ctx}\n\nYangi xabar:\n{text}"}],
            output_format=Natija,
        )
    except ValidationError as e:
        raise NotUnderstood("javob sxemaga tushmadi") from e
    if r.stop_reason != "end_turn" or r.parsed_output is None:
        raise NotUnderstood(f"stop_reason={r.stop_reason}")
    result = r.parsed_output
    result.ochirish = [i for i in result.ochirish if i in allowed_ids]
    return result
