# Daily Instagram stories (@creator.abdulaziz)

The owner asked for 5–6 stories every day so the brand-history account feels alive.
Standing permission: render and post them without asking. Talk to the owner in Uzbek (Latin).
Instagram via Picsart: platform `instagram`, accountId `6b1ee933808417d3269bea5e`, `instagram: {contentType: "story"}`.
Do NOT use ElevenLabs (or any paid generator) for these cards: they are drawn locally with PIL, then turned into
12 s videos with background music from `music/` (the owner's own Suno tracks; never add other music).

## Daily set (Asia/Tashkent, +05:00)
| time | card | file |
|---|---|---|
| 09:00 | Bilasizmi? brand fact | dayN_1_fact.mp4 |
| 12:30 | Viktorina question (3 options) | dayN_2_quiz.mp4 |
| 15:00 | To‘g‘ri javob | dayN_3_answer.mp4 |
| 18:00 | Kun iqtibosi (founder quote) | dayN_4_quote.mp4 |
| 21:30 | Keyingi qaysi brend? (DM call) | dayN_5_next.mp4 |
The 6th story is the 13.5 s teaser of the day's video ~20 min after the 19:50 Reel (separate workflow).

## Daily run
1. Read `log.md`; the next day index is last row's day + 1.
2. If that index is beyond `content.json` → write 7 new days first (see Content rules) and append them.
3. `python3 storytelling-video/ig_stories/make_cards.py storytelling-video/ig_stories/content.json storytelling-video/ig_stories/out --day N`
4. Make a contact sheet of the 5 cards and look at it: no text overflow, nothing cut off.
   Then `python3 storytelling-video/ig_stories/make_videos.py storytelling-video/ig_stories/out --day N`
   (5 × 12 s mp4 with music, ~20 s total). Check each is 12 s and has an audio stream.
5. `picsart_upload_local_files` (the 5 mp4 files), run the curl per file, take `response.url`.
6. `picsart_social_publish` once per card (`mediaItems: [{type: "video", url}]`) with `scheduledFor` = today's time `+05:00`, `timezone: "Asia/Tashkent"`.
   A time already past → `publishNow: true`. Never re-send a call that errored: check `picsart_social_post_status` first.
7. Add a row to `log.md`, commit, push the branch.
8. Report briefly in Uzbek.

## Content rules
- Uzbek Latin, ‘ for o‘/g‘, « » quotes. Short: fact ≤ 25 words, quiz question ≤ 14 words, options ≤ 22 chars.
- Only well-documented facts about famous brands and founders; if unsure, leave it out. Never repeat a fact,
  quiz or quote already in `content.json`.
- Quotes: only ones reliably attributed to that person.
- No logos or brand imagery; text only.
