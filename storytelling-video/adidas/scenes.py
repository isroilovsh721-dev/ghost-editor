# Adidas va Puma — 9:16 storytelling (ssenariy + rasm promptlari)
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no watermark.\n\nScene: ")
ADI = ("Adi (a quiet stick-figure craftsman: round white head, neat short dark hair, small round glasses, "
       "blue work apron over a white shirt)")
RUDI = ("Rudi (a confident stick-figure salesman: round white head, slicked-back black hair, thin black mustache, "
        "brown three-piece suit with a tie)")

# (key, narration (uz, ovoz uchun), image prompt, effects)
SCENES = [
 ("s00", "[dramatically] Bitta kichik shaharchada ikki raqib gigant tug‘ilgan. Ularni esa... ikki tug‘ishgan aka-uka yaratgan.",
  f"Split composition down the middle. Left half: {ADI} holding up a sports shoe with three diagonal stripes, glaring to the right. Right half: {RUDI} holding up a sports shoe with one curved stripe, glaring to the left. A jagged lightning-bolt crack divides them, small old Bavarian town rooftops behind each of them, dramatic warm light.",
  {"hook": True, "trig": "aka-uka"}),
 ("s01", "Yigirmanchi yillar. Aka-uka Adolf va Rudolf Dassler onasining kir yuvish xonasida poyabzal tikishni boshlashadi.",
  f"A small cramped 1920s German laundry room turned into a workshop: washing tubs, laundry hanging on a line, a wooden workbench with leather pieces, nails and a cobbler's last. {ADI} stitches a leather shoe, {RUDI} stands beside him counting a few coins. Warm window light.",
  {"stamp": ["1924-YIL", "GERMANIYA"]}),
 ("s02", "Adi — jimgina usta. Rudi esa — gapga chechan sotuvchi.",
  f"Two-panel style single image: on the left {ADI} bent over a workbench with a magnifying lamp, carefully hammering spikes into a running shoe; on the right {RUDI} cheerfully talking to a customer at a shop counter, holding a shoe box, speech gesture with open hand. Cozy 1920s shop interior.",
  {}),
 ("s03", "Ming to‘qqiz yuz o‘ttiz oltinchi yil. Adi Olimpiadada Jessi Ouensni o‘z poyabzalini kiyishga ko‘ndiradi.",
  f"1936 Olympic village with flags and a huge stone stadium in the background. {ADI} holds out a pair of leather running spikes to a tall athletic stick-figure runner (round white head, short black hair, USA white running vest with a red-white-blue stripe). The runner looks at the shoes with interest.",
  {"stamp": ["1936-YIL", "BERLIN OLIMPIADASI"]}),
 ("s04", "[excited] Ouens to‘rtta oltin medal oladi! Dassler poyabzali dunyoga mashhur bo‘ladi.",
  "The tall athletic stick-figure runner (round white head, short black hair, USA white running vest) bursts through the finish line tape in a packed stadium, four shiny gold medals around his neck, camera flashes popping everywhere, crowd cheering, confetti.",
  {"flash": True}),
 ("s05", "Ammo uyda janjal boshlanadi. Hatto kelinlar ham kelisha olmaydi.",
  f"A tense family dinner at a long wooden table in a 1930s German house. {ADI} and his wife (stick figure, dark hair bun, green dress) on one side, {RUDI} and his wife (stick figure, curly blond hair, red dress) on the other side, everyone glaring at each other, an angry scribble cloud above the table.",
  {}),
 ("s06", "Urush paytida Adi bunkerga kirib: «Iflos yaramaslar yana kelishdi!» — deydi.",
  f"Inside a dim underground air-raid shelter with concrete walls and a single hanging lamp, dust falling from the ceiling. {ADI} rushes in through a heavy metal door, pointing up angrily. {RUDI} and his family sit on a bench in the corner. Silhouettes of bomber planes visible through the doorway in a red night sky.",
  {"shake": 8}),
 ("s07", "U samolyotlarni nazarda tutgan edi. Ammo Rudi buni o‘zi haqida, deb o‘ylaydi.",
  f"Close-up of {RUDI} in the dim shelter, eyes narrowed, deeply offended, an angry red vein mark on his head; behind him a thought bubble showing {ADI} pointing directly at Rudi.",
  {"badge": "QIZIQ FAKT"}),
 ("s08", "Urushdan keyin Rudi asirga tushadi va buning uchun akasini ayblaydi.",
  f"{RUDI} sits alone behind bars in a bleak post-war detention camp, barbed wire, grey sky, gripping the bars, angrily staring at a small old photograph of {ADI}.",
  {}),
 ("s09", "Ming to‘qqiz yuz qirq sakkizinchi yil. Aka-uka ajralishadi. Zavod ham, ishchilar ham ikkiga bo‘linadi.",
  f"A shoe factory floor split in half by a thick painted line on the floor. {ADI} on one side and {RUDI} on the other, each pulling the opposite end of a single big sewing machine, workers scattered and choosing sides, papers flying.",
  {"stamp": ["1948-YIL", "AJRALISH"], "shake": 10, "flash": True}),
 ("s10", "Adi kompaniyasiga ismidan nom beradi: Adi Dassler — «Adidas».",
  f"{ADI} proudly unveils a new factory sign covered by a cloth (the sign itself is blank), holding a sports shoe with three diagonal stripes, workers clapping, bright morning light, small Bavarian factory.",
  {}),
 ("s11", "Rudi esa o‘z kompaniyasini «Puma» deb ataydi.",
  f"{RUDI} stands in front of his own small factory across a river, holding a sports shoe with one curved side stripe; a sleek leaping puma cat silhouette painted big on the factory wall behind him. Sunset light.",
  {}),
 ("s12", "Shaharcha daryo bo‘ylab ikkiga bo‘linadi: bir tomonda Adidas, bir tomonda Puma.",
  "Aerial view of a small old Bavarian town with red tiled roofs, cut in two by a narrow river with a stone bridge. On one bank a factory with blue banners, on the other bank a factory with red banners, tiny stick-figure townspeople on both sides looking suspiciously across the river.",
  {}),
 ("s13", "Odamlar gaplashishdan oldin bir-birining oyog‘iga qarashardi. Shaharchani «egilgan bo‘yinlar shahri» deb atashgan.",
  "A cobblestone street of the old Bavarian town: several stick-figure townspeople with their heads bent sharply down, suspiciously staring at each other's shoes before shaking hands; one man wears shoes with stripes, another with a curved stripe. Humorous mood.",
  {"badge": "QIZIQ FAKT"}),
 ("s14", "[excited] Ming to‘qqiz yuz ellik to‘rtinchi yil! Germaniya Adi tikkan butsalarda jahon chempioni bo‘ladi!",
  f"A rain-soaked football stadium in 1954. Stick-figure footballers in white shirts and black shorts lift a golden trophy in the mud and rain, cheering. In the front corner {ADI} in his glasses smiles proudly, holding a muddy football boot with screw-in studs.",
  {"stamp": ["1954-YIL", "JAHON CHEMPIONATI"], "flash": True}),
 ("s15", "Keyin ikki brend kelishadi: hech kim Pele bilan shartnoma tuzmaydi.",
  "Two businessmen stick figures in suits, one wearing a blue tie, one wearing a red tie, shaking hands across a desk with a signed paper, in front of a poster of a stick-figure football star (round white head, short black curly hair, yellow shirt with green collar, number 10).",
  {}),
 ("s16", "Ammo Puma kelishuvni buzadi! Pele o‘yin oldidan hakamni to‘xtatib... kameralar oldida poyabzal bog‘ichini bog‘laydi.",
  "World Cup stadium, 1970. The stick-figure football star (round white head, short black curly hair, yellow shirt with green collar, number 10) kneels in the centre circle tying the laces of his shoe, which has one curved side stripe. A referee waits with a whistle, and huge TV cameras zoom in on the shoe. Crowd in the stands.",
  {"badge": "QIZIQ FAKT", "punch": True, "trig": "bog‘laydi"}),
 ("s17", "Aka-uka hech qachon yarashmaydi. Hatto bitta qabristonning ikki chekkasida dafn etilgan.",
  "A quiet old Bavarian cemetery at dusk: two simple gravestones at the far opposite ends of the cemetery, far apart, one with a small bouquet of blue flowers, the other with red flowers, a long empty path between them, autumn leaves falling. Melancholic, no text on the stones.",
  {}),
 ("s18", "Bugun Adidas va Puma — milliardlik gigantlar. Hammasi esa... bitta oilaviy janjaldan boshlangan.",
  f"Two giant glass corporate towers side by side in a modern city, one lit in blue, one lit in red, crowds of stick figures wearing sneakers walking below. In the foreground, small {ADI} and {RUDI} stand back to back with arms crossed, sulking.",
  {"punchline": True, "trig": "janjaldan"}),
]
OUTRO_VO = ("Sizga yoqdimi? Bunday qiziqarli tarixlarni o‘tkazib yubormaslik uchun «Kreator Abdulaziz» "
            "sahifamizga obuna bo‘ling, layk bosing va do‘stlaringizga ulashing!")

VOICE_SUBS = [("Adidas", "Adidas"), ("Jessi Ouens", "Jessi Ouens")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

SUNO = ("Style: cinematic documentary underscore, soft strings, cello, light piano, subtle timpani, "
        "tense rivalry build-up, warm and inspiring ending, no vocals\n"
        "Instrumental: ON\nLength: ~2 minutes (shorter is fine, I will loop/trim)")
