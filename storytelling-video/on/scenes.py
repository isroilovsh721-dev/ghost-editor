# On (On Cloud) — 9:16 storytelling (ssenariy + rasm promptlari)
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no watermark.\n\nScene: ")
OLI = ("Olivier (an athletic stick-figure runner: round white head, short sandy-blond hair, light stubble, "
       "red running singlet with a white stripe, black running shorts)")
OLI_BIZ = ("Olivier (an athletic stick-figure founder: round white head, short sandy-blond hair, light stubble, "
           "navy zip-up sports jacket, jeans, white running shoes)")
DAVID = ("David (a stick-figure businessman: round white head, short dark hair, black-rimmed glasses, "
         "white shirt with a navy blazer)")
CASPAR = ("Caspar (a stick-figure marketer: round white head, wavy light-brown hair, short brown beard, "
          "grey knit sweater)")
ROGER = ("Roger (a tall elegant stick-figure tennis champion: round white head, wavy dark-brown hair with a "
         "white headband, white polo shirt, white shorts)")

SCENES = [
 ("s00", "[dramatically] Milliardlab dollarlik bu krossovka... oddiy bog‘ shlangidan boshlangan.",
  "A single sleek white running shoe with a sole made of hollow tube-like pods sits on a glowing pedestal under a golden spotlight, coins and banknotes swirling around it; on the floor in front of the pedestal lies a cut-up green garden hose with a pair of scissors. Dramatic museum-like light.",
  {"hook": True, "trig": "bog‘"}),
 ("s01", "Olivye Bernxard — Shveysariyalik professional sportchi, Ironman musobaqalari g‘olibi.",
  f"{OLI} crosses a finish line in a scenic Swiss mountain triathlon race, arms raised, snowy Alps and a blue lake behind him, crowd with red flags cheering.",
  {"stamp": ["SHVEYSARIYA", "OLIVYE BERNXARD"]}),
 ("s02", "Ammo yillar o‘tib, yugurish uning oyoqlariga og‘riq bera boshlaydi.",
  f"{OLI} sits on a bench beside a mountain running trail holding his aching knee, an ice pack on his ankle, red pain lines around his leg, grey cloudy sky. Tired, worried mood.",
  {}),
 ("s03", "Bir kuni u oddiy bog‘ shlangini bo‘laklarga kesib, krossovka tagiga yopishtiradi.",
  f"A cluttered Swiss garage workshop: {OLI} sits at a workbench, cutting a green garden hose into short rings with big scissors and gluing the rings in a row onto the sole of an old running shoe. Glue tube, tape, tools around. Warm lamp light.",
  {"stamp": ["2009-YIL", "BIRINCHI PROTOTIP"]}),
 ("s04", "[excited] Yugurib ko‘radi — va xuddi bulut ustida yugurayotgandek his qiladi!",
  f"{OLI} joyfully runs along a mountain road wearing the shoes with green hose rings under the soles; under his feet puffy white clouds appear with every step, sun rays bursting through, birds flying. Light, dreamy mood.",
  {"flash": True, "trig": "bulut"}),
 ("s05", "U ixtirosini katta sport brendiga ko‘rsatadi. Ular esa... rad etishadi.",
  f"A big glossy corporate office: stern stick-figure executives in dark suits sit behind a long desk with arms crossed, one pushing the hose-soled shoe back across the table. {OLI} stands in front of them, disappointed. Cold blue light.",
  {"shake": 8}),
 ("s06", "Olivye taslim bo‘lmaydi. Ikki do‘sti — Devid va Kaspar bilan birga o‘z kompaniyasini ochadi.",
  f"A small bright Zurich apartment turned into an office: {OLI_BIZ}, {DAVID} and {CASPAR} stand around a kitchen table covered with shoe sketches and prototypes, putting their hands together in a team handshake. Morning light, hopeful mood.",
  {}),
 ("s07", "Ikki ming o‘ninchi yil, Syurix. Brend nomi juda oddiy: «On».",
  f"A charming old Zurich street with a river, a church spire and trams. {OLI_BIZ}, {DAVID} and {CASPAR} proudly stand in front of a tiny new shop with a blank sign, holding boxes of running shoes.",
  {"stamp": ["2010-YIL", "SYURIX"]}),
 ("s08", "Shlang o‘rniga ichi bo‘sh «bulut» yostiqchali maxsus taglik yaratiladi.",
  f"A clean engineering lab: a big cutaway diagram-like illustration of a running shoe sole with hollow cloud-shaped pods that squash and spring back, motion lines; {OLI_BIZ} points at it while a stick-figure engineer in a white lab coat takes notes.",
  {}),
 ("s09", "Birinchi yiliyoq On xalqaro sport ko‘rgazmasida mukofot oladi.",
  f"A big busy sports trade fair hall with booths: {OLI_BIZ}, {DAVID} and {CASPAR} on a small stage holding a shiny glass trophy, confetti falling, a small crowd applauding.",
  {"flash": True}),
 ("s10", "Yuguruvchilar uni bir-biriga maqtay boshlaydi. Do‘konlar birin-ketin On’ni so‘rashadi.",
  "A city park running path full of stick-figure runners wearing white shoes with pod soles, chatting and pointing at each other's shoes; in the background a row of sports shop windows with shoe displays and small queues at the doors. Sunny, lively mood.",
  {}),
 ("s11", "Ikki ming o‘n to‘qqizinchi yil. Tennis afsonasi Rojer Federer On’ga sherik bo‘ladi!",
  f"{ROGER} shakes hands with {OLI_BIZ} on a tennis court with snowy Swiss mountains behind; {DAVID} and {CASPAR} clap beside them, camera flashes.",
  {"stamp": ["2019-YIL", "FEDERER"], "flash": True}),
 ("s12", "U shunchaki reklama yuzi emas: kompaniyaga o‘z pulini tikadi va krossovkalar dizaynida qatnashadi.",
  f"A design studio: {ROGER} sits at a big table sketching a clean white tennis-style sneaker on paper, shoe prototypes and fabric swatches around him; a stack of gold coins next to the sketches. Bright creative light.",
  {"badge": "QIZIQ FAKT"}),
 ("s13", "Ikki ming yigirma birinchi yil. On Nyu-York fond birjasiga chiqadi.",
  f"The grand columned facade of a New York stock exchange building decorated with big Swiss red-and-white flags; {OLI_BIZ}, {DAVID}, {CASPAR} and {ROGER} stand on the steps waving, confetti falling, yellow taxis in the street.",
  {"stamp": ["2021-YIL", "NYU-YORK BIRJASI"]}),
 ("s14", "[excited] Bir kunda yetti yuz million dollardan ortiq sarmoya yig‘iladi!",
  "A giant trading floor with huge screens showing a green arrow shooting up; stick-figure traders cheering and throwing papers in the air, golden coins and banknotes raining down. Explosive celebratory mood.",
  {"punch": True, "flash": True, "shake": 8, "trig": "yetti"}),
 ("s15", "Bugun On krossovkalarini sportchilar ham, yulduzlar ham kiyadi. Hammasi esa... bitta bog‘ shlangidan boshlangan.",
  f"Golden-hour city marathon: hundreds of stick-figure runners wearing white pod-soled shoes stream across a bridge toward a giant glowing billboard (blank) on a skyscraper; in the foreground {OLI} smiles and holds up a small cut ring of green garden hose to the camera.",
  {"punchline": True, "trig": "bitta"}),
]
OUTRO_VO = ("Sizga yoqdimi? Bunday qiziqarli tarixlarni o‘tkazib yubormaslik uchun «Kreator Abdulaziz» "
            "sahifamizga obuna bo‘ling, layk bosing va do‘stlaringizga ulashing!")

VOICE_SUBS = [("On’ni", "Onni"), ("On’ga", "Onga"), ("«On»", "«On»")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

SUNO = ("Style: cinematic documentary underscore, airy piano, soft strings, light running-rhythm percussion, "
        "Swiss alpine feel, hopeful build, uplifting energetic ending, no vocals\n"
        "Instrumental: ON\nLength: ~2 minutes (shorter is fine, I will loop/trim)")
if __name__ == "__main__":
    out = ["ON (ON CLOUD) — rasm promptlari (9:16, vertikal)",
           "Har bir promptni generatorga to‘liq qo‘ying. Rasmlarni shu raqamlar bilan nomlab yuboring (01.png, 02.png ...).", ""]
    for i, (k, n, p, fx) in enumerate(SCENES, 1):
        out += [f"===== {i:02d} =====", STYLE + p, ""]
    out += ["===== SUNO (musiqa) =====", SUNO, ""]
    open("prompts.txt", "w").write("\n".join(out))
    import re
    words = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", n))) for _, n, _, _ in SCENES) + len(OUTRO_VO.split())
    print("scenes", len(SCENES), "words", words)
