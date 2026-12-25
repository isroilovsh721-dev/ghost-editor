# Pepsi vs Coca-Cola — 9:16 storytelling (~55 s). 2026-12-25.
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no labels, no watermark.\n\nScene: ")
CALEB = ("Caleb (a friendly stick-figure 1890s pharmacist: round white head, neatly parted dark brown hair, thick dark "
         "mustache, small round spectacles, white pharmacist coat over a waistcoat, black bow tie)")
GUTH = ("Guth (a sharp, cunning stick-figure 1930s businessman: round white head, slicked-back black hair, thin pencil "
        "mustache, round wire glasses, navy double-breasted pinstripe suit, red tie)")
BOSS = ("the Red boss (a proud stick-figure rival cola boss: round white head, grey hair, red three-piece suit, "
        "holding a cigar)")
BLUE = "a plain glass bottle of dark cola with a plain blue cap and a blue band (no text, no logo)"
RED = "a plain glass bottle of dark cola with a plain red cap and a red band (no text, no logo)"

SCENES = [
 ("s00", "[dramatically] Coca-Cola Pepsini uch marta sotib olishi mumkin edi... va uch marta ham «yo‘q» dedi!",
  f"Dramatic split composition: on the left a giant {BLUE} glowing; on the right a giant {RED} glowing; in the middle {BOSS} raises his open palm in a firm 'stop, no' gesture, three big red X marks floating above his head. Dramatic stormy sky split blue and red.",
  {"hook": True, "trig": "va"}),
 ("s01", "Ming sakkiz yuz to‘qson uchinchi yil. Amerikadagi kichik dorixonada Caleb Bradham yangi ichimlik o‘ylab topadi.",
  f"A cozy 1890s small-town American pharmacy with wooden shelves of glass jars and a marble soda fountain counter; {CALEB} mixes a dark fizzy drink in a glass beaker, bubbles rising, warm gas-lamp light.",
  {"stamp": ["1893-YIL", "AQSH"]}),
 ("s02", "Uning ilk nomi... «Brad's Drink» edi! Besh yildan so‘ng esa u Pepsi-Cola deb ataladi.",
  f"{CALEB} proudly serves glasses of dark fizzy cola over the soda fountain counter to a line of happy 1890s stick-figure customers in bowler hats and long dresses. Warm, cheerful mood.",
  {"badge": "QIZIQ FAKT"}),
 ("s03", "Ish yurishib ketadi. Lekin keyin u shunday xato qiladiki, hammasini yo‘qotadi...",
  f"{CALEB} stands smiling in a growing bottling room full of wooden crates of {BLUE.replace('a plain', 'plain').replace('bottle', 'bottles')}, while a huge dark shadow of a falling sugar sack looms over him from behind. Ominous mood.",
  {}),
 ("s04", "Urushdan keyin shakar narxi osmonga chiqadi. Bradham qimmat shakar g‘amlaydi, narx esa qulab tushadi. Ming to‘qqiz yuz yigirma uchinchi yil — Pepsi bankrot!",
  f"A 1920s warehouse stacked to the ceiling with white sugar sacks; a giant red arrow chart painted on the wall crashes downward; {CALEB}, now older, sits on a sugar sack holding his head in despair, empty pockets turned out, a single coin rolling away.",
  {"stamp": ["1923-YIL", "BANKROT"], "shake": 8}),
 ("s05", "[dramatically] Manbalarga ko‘ra, Pepsini raqibi Coca-Colaga sotmoqchi bo‘lishadi. Javob esa: «Kerak emas!»",
  f"A grand 1920s corporate office with red curtains; {BOSS} sits behind a huge desk, leaning back with his feet up, waving his cigar dismissively at a nervous stick-figure salesman holding out {BLUE}. Scornful mood, dramatic shadows.",
  {"punch": True, "shake": 6, "trig": "javob"}),
 ("s06", "Ming to‘qqiz yuz o‘ttiz birinchi yil — yana bankrotlik. Hammasi tugadi... deb o‘ylaysizmi?",
  f"A dusty, empty 1930s bottling plant at dusk: idle machines, cobwebs, scattered empty bottles with blue caps, a heavy chain and padlock across the door; rain outside the tall windows. Sad, quiet mood.",
  {"stamp": ["1931-YIL", "YANA BANKROT"]}),
 ("s07", "Brendni shirinlik do‘konlari egasi Charles Guth sotib oladi va bitta ayyor g‘oyani o‘ylab topadi.",
  f"{GUTH} in a candy store full of colorful sweets jars, holding {BLUE}, a glowing light bulb above his head, sly grin.",
  {"badge": "AYYOR G‘OYA"}),
 ("s08", "Katta shisha! Xuddi o‘sha besh sentga — ikki baravar ko‘p ichimlik! Inqiroz yillarida odamlar Pepsiga yopiriladi.",
  f"A 1930s Depression-era street corner stand: a big tall {BLUE} next to a small short {RED}, a single shiny nickel coin in front of each; a long line of excited stick-figure workers in flat caps reaching for the big blue-capped bottle; {GUTH} grinning beside the stand.",
  {"flash": True}),
 ("s09", "Keyinroq «Pepsi Challenge» boshlanadi: odamlar ko‘zi bog‘liq holda ikkalasini tatib ko‘radi. Shunday qilib Cola urushi boshlanadi!",
  "A 1970s shopping mall table: a blindfolded stick-figure woman with big curly hair sips from one of two identical plain paper cups, surprised happy face; a crowd of stick figures in 1970s clothes watches; behind them a big plain banner split half blue and half red.",
  {"stamp": ["1975-YIL", "COLA URUSHI"]}),
 ("s10", "Bugun ikkalasi ham dunyo giganti. Coca-Cola esa o‘sha «yo‘q»larni hali ham eslasa kerak...",
  "A modern supermarket aisle, epic symmetrical composition: the left shelves fully stocked with plain blue-capped cola bottles and blue cans, the right shelves with plain red-capped cola bottles and red cans (no text, no logos); stick-figure shoppers with carts; dramatic overhead lights.",
  {"punchline": True, "trig": "coca"}),
]
OUTRO_VO = ("Siz qaysi birini tanlaysiz: Pepsi yoki Cola? Izohda yozing! "
            "Har kuni yangi brend tarixi — hoziroq «Kreator Abdulaziz» sahifasiga obuna bo‘ling va videoni "
            "do‘stlaringizga yuboring!")

COVER = (f"Thumbnail-style composition: {BLUE} on the left and {RED} on the right clash in the centre like two boxers, "
         f"splashes of dark cola and fizz exploding between them; behind them {BOSS} looks shocked, cigar falling from "
         "his mouth. Deep dark background with dramatic blue and red rim light. Keep the top fifth of the image and a "
         "lower-third band plain and calm (space for a title). Bold, high contrast, eye-catching.")

VOICE_SUBS = [("Coca-Colaga", "Koka-Kolaga"), ("Coca-Cola", "Koka-Kola"), ("Pepsi-Cola", "Pepsi-Kola"),
              ("Cola", "Kola"), ("Caleb Bradham", "Keleb Bredhem"), ("Bradham", "Bredhem"),
              ("Brad's Drink", "Breds Drink"), ("Charles Guth", "Charlz Gut"), ("Challenge", "Chellenj")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

if __name__ == "__main__":
    import json, re
    out = {k: STYLE + p for k, n, p, fx in SCENES}; out["cover"] = STYLE + COVER
    json.dump(out, open("prompts.json", "w"), ensure_ascii=False, indent=1)
    tts = {k: voice_text(n) for k, n, p, fx in SCENES}; tts["out"] = voice_text(OUTRO_VO)
    json.dump(tts, open("tts_text.json", "w"), ensure_ascii=False, indent=1)
    print(sum(len(v) for v in tts.values()), "chars")
    for k, v in tts.items(): print(k, v)
