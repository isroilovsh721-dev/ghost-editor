# Twix — 9:16 storytelling (ssenariy + rasm promptlari). Obunachi buyurtmasi, 2026-12-19.
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no watermark.\n\nScene: ")
FORREST = ("Forrest (a determined stick-figure businessman: round white head, slicked-back dark hair, thin dark "
           "mustache, 1930s grey three-piece suit with a tie)")
CHEF = ("the candy maker (a cheerful stick-figure confectioner: round white head, tall white chef hat, white apron, "
        "small brown mustache)")
BAR = ("two identical side-by-side chocolate-covered biscuit bars, one bitten to show its layers of pale crunchy "
       "biscuit, golden gooey caramel and milk chocolate")
GOLD = "a shiny plain gold wrapper with no writing"

SCENES = [
 ("s00", "[dramatically] Nega bu shokolad har doim ikkita bo‘lib keladi? Va nega uni bir vaqtlar butunlay boshqa nom bilan sotishgan?",
  f"A giant close-up of {BAR}, half out of {GOLD}, floating in dramatic golden light; a tiny puzzled stick-figure (round white head, red hoodie) stands below scratching his head, big question-mark-shaped swirls of caramel around him.",
  {"hook": True, "trig": "boshqa"}),
 ("s01", "Hammasi Angliyaning Slau shahrida boshlanadi. Ming to‘qqiz yuz o‘ttiz ikkinchi yili Forrest Mars shu yerda kichik shokolad fabrikasini ochadi.",
  f"A foggy 1930s English town street with red-brick houses; {FORREST} proudly unlocks the doors of a small red-brick candy factory with a tall chimney. Morning mist, warm lamp light.",
  {"stamp": ["1932-YIL", "SLAU, ANGLIYA"]}),
 ("s02", "Inglizlar choy bilan pechenye yeyishni juda yaxshi ko‘rishadi.",
  "A cozy English living room: a stick-figure family (round white heads; father in a cardigan, mother with a bun, a small child) sit at a table with a teapot, cups of tea and a plate of biscuits, dunking biscuits into tea, smiling. Rainy window behind them.",
  {}),
 ("s03", "Shunda g‘oya tug‘iladi: pechenye, karamel va shokoladni bittaga birlashtirsa-chi?",
  f"In a small factory test kitchen {CHEF} holds a biscuit in one hand and a spoon dripping golden caramel in the other, a pot of melted milk chocolate bubbling beside him; a glowing light bulb appears above his head. Warm light, excited mood.",
  {}),
 ("s04", "Ming to‘qqiz yuz oltmish yettinchi yil. Twix dunyoga keladi: qarsildoq pechenye, yopishqoq karamel va sut shokoladi!",
  f"A shiny 1960s factory conveyor belt carrying rows of chocolate-covered biscuit bars; {CHEF} and stick-figure workers in white caps cheer; in the front, {BAR} glow like treasure. Sparkles, bright happy light.",
  {"stamp": ["1967-YIL", "TWIX TUG‘ILDI"], "flash": True}),
 ("s05", "Eng muhimi — bitta qadoqda ikkita tayoqcha. Bittasi o‘zingizga, bittasi do‘stingizga. Aytgancha, bu videoni ham shirinlikni yaxshi ko‘radigan do‘stingizga yuboring!",
  f"Two stick-figure friends (round white heads; one in a red hoodie, one in a yellow sweater) sit on a park bench sharing {BAR} from {GOLD}, each happily holding one bar. Autumn park, soft sunset light.",
  {}),
 ("s06", "Nomi qayerdan kelgan? Buni aniq hech kim bilmaydi. Taxminlarga ko‘ra, inglizcha «twin» — egizak va «biscuit» — pechenye so‘zlaridan.",
  f"Two cute twin biscuit bars with tiny happy faces, identical, hugging each other on a white plate; around them floating hand-drawn question marks and a tiny stick-figure professor (round white head, white beard, round glasses) thinking with a hand on his chin.",
  {"badge": "QIZIQ FAKT"}),
 ("s07", "Ming to‘qqiz yuz yetmish to‘qqizinchi yili Twix Amerikaga yetib boradi va katta muvaffaqiyat qozonadi.",
  f"A bright 1970s American supermarket checkout: excited stick-figure shoppers (round white heads, colorful 70s clothes) grab bars wrapped in {GOLD} from an overflowing display rack; a yellow taxi and skyscrapers visible through the big windows.",
  {"stamp": ["1979-YIL", "AMERIKA"]}),
 ("s08", "Ammo Yevropaning ko‘p davlatlarida xuddi shu shokolad... Raider nomi bilan sotilardi!",
  f"A split image: on the left a cheerful American shop selling the bar in {GOLD}; on the right a European shop (old cobblestone street, a church tower) selling the exact same bar in a plain dark red-and-gold wrapper with no writing; a confused stick-figure tourist (round white head, backpack, camera) stands between them, looking from one to the other.",
  {"shake": 8, "flash": True}),
 ("s09", "Bir mahsulot — ikki xil nom. Kompaniya uchun bu katta bosh og‘rig‘i edi.",
  f"{FORREST}, now older with grey hair, sits at a big office desk holding his head, surrounded by two piles of different wrappers (gold ones and dark red ones with no writing), papers flying around him. Comic stressed mood.",
  {}),
 ("s10", "Ming to‘qqiz yuz to‘qson birinchi yili qaror qabul qilinadi: Raider endi Twix bo‘ladi.",
  "A big factory machine: dark red wrappers go in on one side and come out as shiny gold wrappers with no writing on the other side; stick-figure workers in white caps watch and clap. Bright energetic light.",
  {"stamp": ["1991-YIL", "RAIDER ➜ TWIX"], "flash": True}),
 ("s11", "Germaniyada reklama shiori mashhur bo‘lib ketadi: «Raider endi Twix deb ataladi, boshqa hech narsa o‘zgarmaydi».",
  "A 1990s family living room in Germany: a stick-figure family (round white heads) watch a big old box TV showing a stick-figure presenter holding the gold-wrapped bar with a big smile; the family laughs and repeats the slogan. Warm cozy evening light.",
  {"badge": "QIZIQ FAKT"}),
 ("s12", "Ikki ming o‘n ikkinchi yili esa eng aqlli reklama boshlanadi: chap Twix va o‘ng Twix!",
  f"Two identical biscuit bars standing apart like rivals on a stage under two spotlights, the left one lit with blue light and the right one with orange light; a stick-figure crowd below is split into two cheering halves waving blue and orange flags with no writing.",
  {"stamp": ["2012-YIL", "CHAPMI, O‘NGMI?"]}),
 ("s13", "Reklamaga ko‘ra, ularni ikki raqib fabrika ishlab chiqaradi va ular doim bir-biri bilan bahslashadi.",
  "Two identical red-brick candy factories facing each other across a narrow river; on each roof a stick-figure boss (round white heads; one in a blue suit, one in an orange suit) shouts and points angrily at the other. Comic rivalry mood, dramatic sky.",
  {}),
 ("s14", "Xaridorlar ham ikki jamoaga bo‘linadi. Garchi ikkala tayoqcha aynan bir xil bo‘lsa ham!",
  f"Close-up of {BAR} lying side by side on a white plate; a stick-figure scientist (round white head, white lab coat, round glasses) holds a giant magnifying glass over them and shrugs with a funny surprised face, as they are exactly the same.",
  {"punch": True, "shake": 6, "trig": "xil"}),
 ("s15", "Bugun Twix dunyoning ko‘plab mamlakatlarida sotiladi. Va bu shuhrat bitta oddiy g‘oyadan boshlangan: bitta emas... ikkita!",
  f"A giant globe at golden hour surrounded by happy stick-figure people of many countries, each holding one of two biscuit bars from {GOLD}; in the foreground the small 1930s red-brick factory glows warmly. Fireworks in the sky.",
  {"punchline": True, "trig": "ikkita"}),
]
OUTRO_VO = ("Siz qaysi tayoqchani birinchi yeysiz: chapmi yoki o‘ngmi? Izohda yozing! Har kuni yangi brend tarixi "
            "chiqadi, o‘tkazib yubormaslik uchun hoziroq «Kreator Abdulaziz» sahifasiga obuna bo‘ling va bu videoni "
            "do‘stlaringizga yuboring!")

VOICE_SUBS = [("Twix", "Tviks"), ("Raider", "Reyder"), ("«twin»", "«tvin»"), ("«biscuit»", "«biskit»")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

if __name__ == "__main__":
    out = ["TWIX — rasm promptlari (9:16, vertikal)",
           "Har bir promptni generatorga to‘liq qo‘ying. Rasmlarni shu raqamlar bilan nomlab yuboring (01.png, 02.png ...).", ""]
    for i, (k, n, p, fx) in enumerate(SCENES, 1):
        out += [f"===== {i:02d} =====", STYLE + p, ""]
    open("prompts.txt", "w").write("\n".join(out))
    import re
    words = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", n))) for _, n, _, _ in SCENES) + len(OUTRO_VO.split())
    print("scenes", len(SCENES), "words", words)
