---
name: yangi-hodim
description: Jamoaga yangi AI hodim (agent) qo'shish. Foydalanuvchi "yangi hodim qo'sh", "hodim kerak", "yangi agent yarat" desa yoki /yangi-hodim yozsa ishlating.
---

# Yangi hodim qo'shish

Foydalanuvchi jamoaga yangi AI hodim qo'shmoqchi. Hodim — `.claude/agents/<nom>.md` faylidagi alohida agent.

## Qadamlar

1. **Ma'lumot yig'ish.** Foydalanuvchidan quyidagilarni bil (agar xabarda bo'lmasa, bitta xabarda so'ra):
   - Hodim nomi (masalan: "tiktok", "dizayner", "tarjimon")
   - U qanday ishlarni qiladi (1–3 gap yetadi)
   Qolganini (uslub, qoidalar) o'zing oqilona to'ldir.

2. **Takrorni tekshirish.** `.claude/agents/` papkasini ko'r. Shu nomli yoki shu ishni qiladigan hodim bo'lsa, foydalanuvchiga ayt va uni yangilashni taklif qil.

3. **Fayl yaratish.** `.claude/agents/<nom>.md` — nom faqat kichik lotin harflari va `-` bilan. Mavjud hodimlar (`instagram.md`, `youtube.md`, `telegram.md`) bilan bir xil tuzilishda yoz:

   ```markdown
   ---
   name: <nom>
   description: <Hodim kimligi>. <Qachon unga topshirish kerak>. Foydalanuvchi "<kalit so'zlar>" desa ishlating.
   tools: Read, Write, Edit, Glob, Grep, WebSearch, WebFetch
   ---

   Sen — jamoaning **<lavozim>** hodimisan. Har doim **o'zbek tilida** (lotin yozuvida) javob ber, agar boshqa til so'ralmasa.

   ## Vazifalaring
   - ...

   ## Ish tartibi
   1. ...

   ## Qoidalar
   - Soxta raqam yoki yolg'on ma'lumot yozma.
   - Ish tugagach, oxirida 1–2 qatorda nima qilganingni va keyingi qadamni yoz.
   ```

   `description` — eng muhim qism: bosh agent qaysi ishni kimga berishni shu orqali tanlaydi. Unda aniq kalit so'zlar bo'lsin.
   Hodimga kod yozish yoki buyruq bajarish kerak bo'lsa, `tools` ga `Bash` qo'sh.

4. **Ro'yxatni yangilash.** `.claude/JAMOA.md` dagi jadvalga yangi qator qo'sh.

5. **Saqlash.** O'zgarishni commit qil va joriy branchga push qil.

6. **Xabar berish.** Foydalanuvchiga o'zbek tilida qisqa ayt: hodim yaratildi, u nima qiladi va qanday chaqiriladi (masalan: *"<nom> hodimi, ... qil"*). Yangi hodim keyingi sessiyada to'liq ishlay boshlashi mumkinligini ham ayt.
