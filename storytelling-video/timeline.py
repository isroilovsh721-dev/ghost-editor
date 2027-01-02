import os
import os
UP = "/root/.claude/uploads/8de1be70-403c-577a-bf60-48b131d666a8/"
IMGS = [UP + f for f in ["658cfe73-image.jpg", "d8c41f01-image.jpg", "cd0f0dad-image.jpg",
                         "4b0b30db-image.jpg", "4d9fa93c-image.jpg", "4a90c5d8-image.jpg",
                         "c73ce0f2-image.jpg", "0f0bcd1d-image.jpg", "a64b020b-image.jpg"]]
FPS = 30
W, H = 1080, 1920
VO_OFF = 0.35
INTRO = 2.8
OUTRO = 3.6

# (image index, voice duration, [(word, start)], camera start, camera end, extra)
SCENES = [
 (0, 9.68, [("1807-yil.",0.27),("Fransiya",2.93),("imperatori",3.43),("Napoleon",4.05),("Bonapart...",4.54),
            ("navbatdagi",6.06),("noodatiy",6.82),("ovni",7.6),("tashkil",8.04),("qilishga",8.48),("qaror",9.0),("qiladi.",9.28)],
  (0.5,0.5,1.0),(0.5,0.33,1.3), {"stamp":True}),
 (1, 4.48, [("Uning",0),("odamlari",0.4),("yuzlab",0.92),("quyonlarni",1.39),("yig‘ib,",1.98),("ov",2.51),
            ("maydoniga",2.94),("olib",3.56),("kelishadi.",3.82)],
  (0.5,0.62,1.2),(0.5,0.42,1.12), {}),
 (2, 6.16, [("Napoleon",0),("ov",0.64),("boshlanishini",0.84),("kutayotgan",1.56),("edi.",2.12),
            ("Ammo",3.81),("kutilmagan",3.92),("hodisa",4.64),("yuz",5.16),("beradi!",5.34)],
  (0.5,0.55,1.0),(0.5,0.32,1.3), {"punch":3.81}),
 (3, 4.64, [("Quyonlar",0.07),("qochish",0.48),("o‘rniga...",0.92),("to‘g‘ri",1.6),("imperator",2.23),
            ("tomon",2.91),("yugura",3.2),("boshlaydi!",3.56)],
  (0.5,0.42,1.1),(0.5,0.38,1.35), {"shake":14, "flash":True}),
 (4, 6.88, [("Ofitserlar",0.2),("kulishdan",0.78),("o‘zlarini",1.28),("tiya",1.81),("olmaydi.",2.05),
            ("Napoleon",2.94),("esa",3.52),("tobora",3.84),("ko‘payayotgan",4.35),("quyonlar",5.04),
            ("orasida",5.6),("qoladi.",6.12)],
  (0.6,0.6,1.3),(0.27,0.3,1.75), {}),
 (5, 8.24, [("Ma'lum",0.13),("bo‘lishicha,",0.35),("bu",0.91),("quyonlar",1.01),("yovvoyi",1.52),("emas,",2.08),
            ("uy",2.59),("quyonlari",2.85),("edi.",3.44),("Ular",4.2),("odamlardan",4.48),("qo‘rqmas...",5.16),
            ("aksincha,",5.96),("ovqat",6.64),("kutishardi!",7.18)],
  (0.5,0.55,1.0),(0.5,0.3,1.3), {"badge":"QIZIQ FAKT"}),
 (6, 3.36, [("Napoleon",0.46),("vaziyatdan",0.62),("chiqish",1.15),("uchun",1.48),("aravasi",1.76),
            ("tomon",2.29),("shoshiladi!",2.59)],
  (0.35,0.55,1.25),(0.6,0.5,1.15), {"shake":6, "flash":True}),
 (7, 6.48, [("Hatto",0.33),("aravaga",0.48),("chiqib",0.99),("olganda",1.25),("ham...",1.76),("quyonlar",2.45),
            ("uni",2.94),("kuzatib,",3.16),("eshik",3.97),("oldida",4.32),("navbatga",4.78),("turib",5.24),("olishdi!",5.6)],
  (0.5,0.62,1.1),(0.33,0.42,1.45), {}),
 (8, 17.92, [("Ammo",0),("imperator",0.37),("uzoq",0.96),("vaqt",1.33),("hayratda",1.56),("qolmadi.",2.04),
            ("U",2.88),("yana",3.02),("o‘zining",3.32),("odatdagi",3.8),("salobatini",4.46),("tiklab,",5.08),
            ("go‘yo",5.89),("hech",6.29),("narsa",6.6),("bo‘lmagandek",6.93),("turib",7.72),("oldi.",8.0),
            ("Yevropani",9.84),("larzaga",10.54),("solgan",10.96),("imperatorning",11.37),("eng",12.34),
            ("g‘alati",12.86),("raqiblaridan",13.27),("biri",14.0),("esa...",14.38),("oddiy",15.94),
            ("quyonlar",16.82),("edi!",17.46)],
  (0.5,0.36,1.45),(0.5,0.5,1.0), {"punchline":15.94}),
]

def scene_dur(i):
    v = SCENES[i][1]
    return VO_OFF + v + (2.2 if i == len(SCENES) - 1 else 1.1)

STARTS = []
_t = INTRO
for _i in range(len(SCENES)):
    STARTS.append(_t)
    _t += scene_dur(_i)
OUTRO_START = _t
TOTAL = _t + OUTRO

# ===== real voiceover (user-generated ElevenLabs clips) =====
VO_FILES = [D_ + f"audio/v{i}.mp3" for i in range(11)] if (D_ := os.path.dirname(os.path.abspath(__file__)) + "/") else None
INTRO_VO = 4.05
OUTRO_VO = 5.25
NEW_DUR = [9.09, 4.36, 5.80, 4.44, 7.08, 8.28, 3.40, 6.92, 17.0]
# (first word index, speech start, speech end) per segment, from silence detection
SEGS = [
 [(0, 0.05, 2.24), (1, 2.71, 5.04), (5, 5.42, 8.86)],
 [(0, 0.0, 4.18)],
 [(0, 0.0, 2.43), (5, 3.43, 5.60)],
 [(0, 0.0, 1.49), (3, 1.64, 4.28)],
 [(0, 0.35, 3.21), (5, 3.41, 6.95)],
 [(0, 0.1, 4.06), (9, 4.57, 8.08)],
 [(0, 0.15, 3.24)],
 [(0, 0.57, 6.57)],
 [(0, 0.0, 8.31), (18, 9.71, 14.22), (27, 15.4, 16.84)],
]
def _spread(words, segs):
    out = []
    for k, (i0, a, b) in enumerate(segs):
        i1 = segs[k+1][0] if k+1 < len(segs) else len(words)
        ws = [w for w, _ in words[i0:i1]]
        wt = [len(w) + 3 for w in ws]; tot = sum(wt); acc = 0
        for w, x in zip(ws, wt):
            out.append((w, a + (b - a) * acc / tot)); acc += x
    return out
_new = []
for _k, sc in enumerate(SCENES):
    ex = dict(sc[5])
    if "punch" in ex: ex["punch"] = 3.43
    if "punchline" in ex: ex["punchline"] = 15.4
    _new.append((sc[0], NEW_DUR[_k], _spread(sc[2], SEGS[_k]), sc[3], sc[4], ex))
SCENES = _new
INTRO = 0.3 + INTRO_VO + 0.5
OUTRO = 0.3 + OUTRO_VO + 1.0
HOOK2 = 0.3 + 2.39   # "quyonlardan" spoken
OUT_T = [0.3, 0.3 + 1.35, 0.3 + 2.28]
ROLL_AT = 9.71
STARTS = []
_t = INTRO
for _i in range(len(SCENES)):
    STARTS.append(_t)
    _t += scene_dur(_i)
OUTRO_START = _t
TOTAL = _t + OUTRO
