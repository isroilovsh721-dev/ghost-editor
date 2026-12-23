# Ferrari vs Lamborghini — 9:16 storytelling (qisqa format ~75 s). 2026-12-23.
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no badges, no watermark.\n\nScene: ")
FERU = ("Ferruccio (a stocky, energetic stick-figure Italian industrialist: round white head, thick wavy dark hair "
        "combed back, bushy dark mustache, white shirt with rolled-up sleeves, brown suspenders and dark trousers)")
ENZO = ("Enzo (a tall, proud stick-figure car boss: round white head, swept-back silver-white hair, dark tinted "
        "sunglasses, elegant dark grey suit with a light blue shirt)")
TRAC = "small 1950s orange farm tractors with big black rear wheels (no badges)"
RED = "a gleaming red 1960s Italian grand-touring sports car with round headlights (no badges, no logos)"
BULLCAR = ("a low, wedge-shaped bright orange-yellow 1960s mid-engine supercar with louvered rear window and "
           "pop-up eyelash headlights (no badges, no logos)")

SCENES = [
 ("s00", "[dramatically] Ferrari bitta traktorchini kamsitdi... va o‘z qo‘li bilan eng ashaddiy raqibini yaratdi!",
  f"Dramatic split composition: on the left {RED} glowing under a spotlight; on the right a giant angry charging black fighting bull made of smoke and sparks; in the middle {FERU} in front of a small orange tractor, glaring with clenched fists. Stormy orange sky, cinematic tension.",
  {"hook": True, "trig": "va"}),
 ("s01", "Dehqon o‘g‘li Ferruccio Lamborghini urushdan keyin eski harbiy texnikadan traktor yasaydi.",
  f"A dusty 1940s Italian countryside workshop: young {FERU} welds old army truck parts into a small orange tractor; piles of military scrap, oil cans and tools around; golden wheat fields and poplar trees outside the open barn doors.",
  {"stamp": ["1948-YIL", "ITALIYA"]}),
 ("s02", "Traktorlari xit bo‘ladi va u juda boyib ketadi.",
  f"A busy 1950s factory yard full of rows of {TRAC} being loaded onto trucks; {FERU}, now in a smart suit, proudly counts a thick stack of banknotes while happy stick-figure farmers drive tractors away.",
  {}),
 ("s03", "Boy odam nima qiladi? Albatta, Ferrari sotib oladi!",
  f"{FERU} in a sharp suit and driving gloves proudly leans on {RED} parked in front of an elegant villa; a little crowd of stick-figure neighbours admire it. Sunny Italian afternoon.",
  {}),
 ("s04", "Ammo uning Ferrarisi tez-tez buzilardi.",
  f"{RED} broken down on a country road with smoke coming from under the open hood; {FERU} stands beside it, hands on hips, very annoyed; a farmer on a small orange tractor passes by, smiling.",
  {}),
 ("s05", "Ochib qarasa — ichidagi detal uning traktoridagi bilan bir xil ekan! Faqat narxi ancha qimmat.",
  f"Inside a tractor workshop: two identical round metal clutch discs on a workbench, one taken from {RED} and one from a small orange tractor; {FERU} holds a magnifying glass, his jaw dropped in shock; a mechanic stick figure in blue overalls points at the two identical parts.",
  {"badge": "QIZIQ FAKT", "shake": 6}),
 ("s06", "Ferruccio maslahat bermoqchi bo‘lib, Enzo Ferrarining oldiga boradi.",
  f"A grand 1960s Italian car factory office with tall windows over a production line of red sports cars; {FERU} walks in confidently holding the clutch disc; behind a big desk sits {ENZO}, arms crossed, looking unimpressed.",
  {}),
 ("s07", "[dramatically] Rivoyatlarga ko‘ra Enzo shunday deydi: «Sen traktoringni hayda. Mashina yasashni menga qo‘yib ber!»",
  f"Close-up confrontation: {ENZO} points dismissively at the door with a scornful smile; {FERU} stands frozen, face red with anger, steam puffing from his ears, clutching the disc. Dramatic shadows.",
  {"punch": True, "shake": 10, "trig": "sen"}),
 ("s08", "Ferrari muxlisi bo‘lgan do‘stingizga bu videoni hoziroq yuboring!",
  "Two stick-figure friends (round white heads; one in a red hoodie, one in a green jacket) on a cozy sofa; one shows his smartphone screen to the other, who drops his jaw in surprise. A small toy race car on the coffee table. Cozy room, warm lamp light.",
  {}),
 ("s09", "Ferruccio jahl bilan qaror qiladi: «Ferraridan ham zo‘r mashina yasayman!»",
  f"Night scene: {FERU} slams his fist on a drafting table covered with sketches of sleek sports cars, a fierce determined look; a lamp lights his face, a framed photo of a tractor on the wall behind him.",
  {}),
 ("s10", "Ming to‘qqiz yuz oltmish uchinchi yili u o‘z avtomobil kompaniyasini ochadi.",
  f"A brand-new modern 1960s car factory being opened in the flat Italian countryside; {FERU} cuts a ribbon in front of it; far away on the horizon, a second factory with red cars, and a tiny stick-figure {ENZO.split(' (')[0]} in sunglasses watching through binoculars.",
  {"stamp": ["1963-YIL", "ITALIYA"]}),
 ("s11", "Ferrarida ot bo‘lsa, unda — jangovar buqa! Chunki Ferruccio Buqa burjida tug‘ilgan edi.",
  f"Split image: on the left a proud prancing black horse standing on its hind legs; on the right a powerful golden fighting bull lowering its horns, ready to charge; between them {FERU} grinning and pointing at the bull. A starry sky with the Taurus constellation above the bull.",
  {"badge": "QIZIQ FAKT"}),
 ("s12", "Ming to‘qqiz yuz oltmish oltinchi yili Miura chiqadi. Uni dunyodagi birinchi superkar deb atashadi!",
  f"A 1960s international motor show stage: {BULLCAR} revealed under bright spotlights and camera flashes; a huge crowd of amazed stick figures with open mouths; {FERU} stands proudly beside the car.",
  {"stamp": ["1966-YIL", "MIURA"], "flash": True}),
 ("s13", "Bugun ham Lamborghini mashinalari jangovar buqalar sharafiga nom oladi.",
  f"A modern sleek showroom: a row of futuristic angular supercars (orange, green, yellow, purple; no badges, no logos) and above each one a ghostly painted image of a different fighting bull; stick-figure visitors take photos with smartphones.",
  {}),
 ("s14", "Mana shunday... bitta haqorat dunyoga eng ashaddiy raqobatni sovg‘a qildi.",
  f"Sunset on an empty mountain road: {RED} and {BULLCAR} side by side at a starting line, engines roaring, dust flying; in the sky above them the faint shapes of a prancing horse and a charging bull facing each other. Epic, cinematic.",
  {"punchline": True, "trig": "haqorat"}),
]
OUTRO_VO = ("Ferrari yoki Lamborghini? Izohda yozing! "
            "Har kuni yangi brend tarixi — hoziroq «Kreator Abdulaziz» sahifasiga obuna bo‘ling va videoni "
            "do‘stlaringizga yuboring!")

COVER = (f"Thumbnail-style composition: {RED} on the left and {BULLCAR} on the right, nose to nose in the centre, "
         "behind them a black prancing horse and a golden charging bull clash head-on with sparks flying; "
         "deep dark navy background with dramatic orange and red rim light. Keep the top fifth of the image and a "
         "lower-third band plain and calm (space for a title). Bold, high contrast, eye-catching.")

VOICE_SUBS = [("Ferruccio", "Ferruchcho"), ("Lamborghini", "Lamborgini"), ("Ferrarisi", "Ferrarisi")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

if __name__ == "__main__":
    out = ["FERRARI vs LAMBORGHINI — rasm promptlari (9:16, vertikal)",
           "Har bir promptni generatorga to‘liq qo‘ying. Rasmlarni shu raqamlar bilan nomlab yuboring (01.png, 02.png ...).", ""]
    for i, (k, n, p, fx) in enumerate(SCENES, 1):
        out += [f"===== {i:02d} =====", STYLE + p, ""]
    out += ["===== OBLOJKA =====", STYLE + COVER, ""]
    open("prompts.txt", "w").write("\n".join(out))
    import re
    words = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", n))) for _, n, _, _ in SCENES) + len(OUTRO_VO.split())
    print("scenes", len(SCENES), "words", words)
