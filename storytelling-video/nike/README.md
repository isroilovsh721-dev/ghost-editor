# Nike tarixi — stick-figure brand-history short (9:16)

Pipeline for the "Nike tarixi" video (Uzbek, 1080x1920, 30 fps).

- `scenes.py` — narration, image prompts and per-scene effects (27 scenes + outro CTA).
- `fetch.py` — downloads ElevenLabs images/voice from a saved status JSON into `img/` and `audio/`, writes `words.json` (per-word timings).
- `timeline.py` — scene timing from the voice clips (sped up 1.1x).
- `render.py` — frames: Ken Burns, karaoke captions, stamps, badges, outro with the @creator.abdulaziz Instagram CTA and watermark.
  `python3 render.py out.mp4 t0 t1` or `python3 render.py frame.png t`.
- `mix.py` — voice + music + SFX with ducking → `mix.wav`.

Fonts come from `../fonts`. Media (img/, audio/, mp4) is not committed.
Render in 4 parallel chunks, concat, then mux with `mix.wav`,
`loudnorm=I=-14`, `libx264 -b:v 3.6M` to stay under 70 MB.
