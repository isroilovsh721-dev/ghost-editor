# Storytelling video pipeline (9:16, Uzbek)

Rasm + matn + ElevenLabs diktor ovozidan Reels/Shorts uchun storytelling video yasash.

- `timeline.py` — rasmlar (`IMGS`), sahnalar matni, kamera harakatlari, ovoz uzunliklari va pauza segmentlari (`NEW_DUR`, `SEGS`).
- `render.py` — kadrlar: Ken Burns, karaoke subtitr, intro hook, shtamp, "QIZIQ FAKT" badge, final konfetti, outro CTA, progress bar.
  `python3 render.py out.mp4 [t0 t1]` yoki `python3 render.py frame.png t`.
- `audio.py` — kinematografik fon (torli pad + violonchel), yumshoq SFX, diktor ovozi (`audio/v0..v10.mp3`: intro, 1–9 sahna, outro), musiqa ducking → `mix.wav`.
- Yakun: qismlarni concat + `mix.wav`, `loudnorm=I=-14`, x264 crf 25, maxrate 6M (GitHub 100 MB chegarasi).

Yangi hikoya uchun `IMGS`, `SCENES` (matn, kamera, effektlar) va ovoz vaqtlarini almashtiring.
