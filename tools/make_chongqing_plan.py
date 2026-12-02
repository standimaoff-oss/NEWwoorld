#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""План Чунцина сверху по настоящему assets/chongqing.txt (шаг 5.86).

Рисует здания (P), стены (L), дороги (R), дорожки (W), квадраты земли (G),
канатную дорогу (K), мосты (VB/BE) и границу PLAY. Зелёное — построено
и доступно, красное — не готово / только вид / следующий шаг.

Запуск:
  python3 tools/make_chongqing_plan.py /путь/к/assets/chongqing.txt chongqing_plan.png
Нужен Pillow.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else "chongqing.txt"
OUT = sys.argv[2] if len(sys.argv) > 2 else "chongqing_plan.png"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

P = {1: []}
G, R, W, T, M, N, VB, BE, K = [], [], [], [], [], [], [], [], []
PLAY = (-2800, -1400, 1750, 1130)
for line in open(SRC, encoding="utf-8"):
    p = line.split()
    if not p or p[0].startswith("#"):
        continue
    t = p[0]
    try:
        if t == "PLAY":
            PLAY = tuple(map(float, p[1:5]))
        elif t == "P":
            n = int(p[1]); vals = list(map(float, p[2:2 + 2 * n]))
            P[1].append(list(zip(vals[0::2], vals[1::2])))
        elif t == "G":
            G.append((p[1], float(p[2]), float(p[3]), float(p[4])))
        elif t == "R":
            vals = list(map(float, p[14:]))
            if len(vals) >= 4:
                R.append((float(p[5]), list(zip(vals[0::2], vals[1::2]))))
        elif t == "W":
            W.append(tuple(map(float, p[1:5])))
        elif t == "T":
            T.append((p[1], float(p[2]), float(p[3])))
        elif t == "M":
            M.append((p[1], float(p[2]), float(p[3])))
        elif t == "N":
            N.append((float(p[1]), float(p[2]), p[3]))
        elif t == "VB":
            VB.append(tuple(map(float, p[1:8])))
        elif t == "BE":
            BE.append(tuple(map(float, p[1:8])))
        elif t == "K":
            K.append(tuple(map(float, p[1:11])))
    except (ValueError, IndexError):
        pass

XMIN, XMAX, ZMIN, ZMAX = -3200, 1900, -1550, 1250
S = 0.34
MX, MZ = 60, 170
MW, MH = (XMAX - XMIN) * S, (ZMAX - ZMIN) * S
PW = 640
W_IMG, H_IMG = int(MX + MW + PW + 50), int(MZ + MH + 110)
img = Image.new("RGB", (W_IMG, H_IMG), "#f4f1e8")
d = ImageDraw.Draw(img)

def F(sz, b=False):
    return ImageFont.truetype(FONTB if b else FONT, sz)

def text(x, y, s, sz=19, fill="#20242a", b=False, a=None):
    d.text((x, y), s, font=F(sz, b), fill=fill, anchor=a)

def xy(x, z):
    return MX + (x - XMIN) * S, MZ + (z - ZMIN) * S

def rect_m(x0, z0, x1, z1, **kw):
    a = xy(x0, z0); b = xy(x1, z1)
    d.rectangle([a[0], a[1], b[0], b[1]], **kw)

def line_m(points, **kw):
    d.line([xy(x, z) for x, z in points], **kw)

def hatch(x0, z0, x1, z1, color="#b3261e", step=26, width=2):
    a = xy(x0, z0); b = xy(x1, z1)
    d.rectangle([a[0], a[1], b[0], b[1]], outline=color, width=3)
    h = b[1] - a[1]
    k = a[0] - h
    while k < b[0]:
        d.line([max(a[0], k), a[1], min(b[0], k + h), b[1]], fill=color, width=width)
        k += step

def badge(x, z, n, ready=True, r=17):
    cx, cy = xy(x, z)
    c = "#1d7a3d" if ready else "#b3261e"
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline="white", width=2)
    text(cx, cy + 1, str(n), int(r * 1.05), "white", True, "mm")

def label(x, z, s, sz=18, color="#20242a", b=False, a="mm", bg="#f4f1e8"):
    cx, cy = xy(x, z)
    f = F(sz, b)
    box = d.textbbox((cx, cy), s, font=f, anchor=a)
    d.rectangle([box[0] - 4, box[1] - 2, box[2] + 4, box[3] + 2], fill=bg)
    d.text((cx, cy), s, font=f, fill=color, anchor=a)

GREEN, GD = "#a8d3b2", "#1d7a3d"
RED = "#b3261e"

# Заголовок
text(60, 30, "ЧУНЦИН · план игровой зоны сверху", 42, "#171a20", True)
text(62, 90, "ShopSim, шаг 5.86 (версия 0.5.86) · по данным assets/chongqing.txt · площадка 4 550 × 2 530 м", 22, "#4a4f57")
d.line([60, 130, W_IMG - 50, 130], fill="#b9b4a6", width=2)

# Вода, суша (квадраты G), неготовый запад
rect_m(XMIN, ZMIN, XMAX, ZMAX, fill="#c9dfe9")
for name, x, z, size in G:
    rect_m(x - size / 2, z - size / 2, x + size / 2, z + size / 2, fill="#e7e0c9")
hatch(-3200, -1400, -3000, 1130)
label(-3100, -1250, "НЕ ПОСТРОЕНО", 20, RED, True)
label(-3100, -1195, "западнее рамки карты", 16, RED)

# Граница PLAY
x0, z0 = xy(PLAY[0], PLAY[1]); x1, z1 = xy(PLAY[2], PLAY[3])
d.rectangle([x0, z0, x1, z1], outline="#5a564c", width=3)
label(PLAY[0] + 30, PLAY[1] + 40, "граница игровой зоны PLAY", 16, "#5a564c", a="lm", bg="#e7e0c9")

# Дороги и дорожки
for width, pts in R:
    line_m(pts, fill="#8f8a80", width=max(1, int(width * S)))
for a, b, c, e, *_ in W:
    line_m([(a, b), (c, e)], fill="#b6b1a4", width=1)

# Здания и стены
for poly in P[1]:
    if len(poly) >= 3:
        q = [xy(x, z) for x, z in poly]
        d.polygon(q, fill=GREEN, outline=GD)
for line in open(SRC, encoding="utf-8"):
    p = line.split()
    if p and p[0] == "L":
        try:
            v = list(map(float, p[1:5]))
            line_m([(v[0], v[1]), (v[2], v[3])], fill="#5f7d66", width=2)
        except ValueError:
            pass

# Деревья/кусты
for kind, x, z in T:
    if kind in ("tree", "bush"):
        cx, cy = xy(x, z)
        d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill="#5c9468")

# Канатная дорога
for k in K:
    line_m([(k[0], k[1]), (k[3], k[4])], fill="#1d7a3d", width=4)
    badge(k[0], k[1], "8", True, 15)
    badge(k[3], k[4], "8", True, 15)

# Мосты: BE — проход/вид, VB — только вид
for b in BE:
    badge(b[0], b[1], "2", True, 15)
for v in VB:
    badge(v[0], v[1], "10", False, 17)

# Основные объекты по именам моделей
landmarks = {
    "cq_monument": ("Цзефанбэй", 1),
    "cq_h_hongya": ("Хунъядун", 1),
    "cq_h_raffles": ("Лайфуши / 朝天门", 2),
    "cq_luohan": ("Лоханьсы", 1),
    "cq_h_wfc": ("WFC", 1),
    "cq_h_guotaiart": ("国泰艺术中心", 1),
    "cq_h_theatre": ("Большой театр", 1),
    "cq_h_suodao": ("长江索道", 8),
}
for name, x, z in M:
    if name in landmarks:
        s, n = landmarks[name]
        label(x, z, s, 17, GD, True)
        badge(x + 45 / S * 0 + 0, z - 70, n, True, 13)

# Разделители этапов расширения на запад
for x, lab in [(-560, "5.83"), (-1500, "5.84"), (-2450, "5.85")]:
    a = xy(x, PLAY[1]); b = xy(x, PLAY[3])
    d.line([a[0], a[1], b[0], b[1]], fill="#7b6a4f", width=2)
    text(a[0] + 6, a[1] + 10, lab, 16, "#7b6a4f", True)

# Неготовые зоны/объекты
badge(-3150, 300, "9", False, 20)
badge(-1500, 900, "11", False, 18)     # тоннели/trunk/развязки
badge(50, 80, "12", False, 18)          # магазины
badge(290, 33, "13", False, 18)         # отель в небоскрёбе (Westin)
badge(1550, 700, "14", False, 18)       # южный берег / 上新街
badge(-400, -1200, "15", False, 18)     # рельеф/метро/автобусы

# Север и масштаб
nx, ny = xy(1750, -1350)
d.polygon([(nx, ny - 36), (nx - 14, ny + 22), (nx, ny + 12), (nx + 14, ny + 22)], fill="#333a44")
text(nx, ny + 36, "N", 20, "#333a44", True, "mm")
sx0, sy0 = xy(-3200, 1200)
d.rectangle([sx0, sy0, sx0 + 500 * S, sy0 + 9], fill="#333a44")
text(sx0, sy0 + 20, "0", 15, "#333a44")
text(sx0 + 500 * S, sy0 + 20, "500 м", 15, "#333a44", a="ra")

# Легенда
LX = MX + MW + 40
d.line([LX - 20, 160, LX - 20, H_IMG - 60], fill="#b9b4a6", width=2)
text(LX, 165, "Условные знаки", 28, "#171a20", True)
d.rectangle([LX, 210, LX + 44, 242], fill=GREEN, outline=GD, width=2)
text(LX + 58, 212, "построено и доступно", 20)
d.rectangle([LX, 252, LX + 44, 284], fill="#f3b7b0", outline=RED, width=2)
text(LX + 58, 254, "не готово / только вид", 20)

text(LX, 320, "Готово (шаги 5.67–5.86)", 25, GD, True)
ready = [
    ("1", "Цзефанбэй, улицы 1–5, 44 здания-"),
    ("", "  модели, монастырь Лоханьсы"),
    ("2", "Хунъядун, Лайфуши, мыс 朝天门,"),
    ("", "  набережные, мосты 千厮门 / 东水门"),
    ("3", "Юг полуострова до Янцзы"),
    ("4", "Запад до x = −1 500 м"),
    ("5", "Запад до x = −2 450 м"),
    ("6", "Запад до x = −2 800 м: дороги,"),
    ("", "  тротуары, ступени; зданий там нет"),
    ("7", "Машины, светофоры, 727 переходов,"),
    ("", "  прохожие, стоянки, 8 682 предмета"),
    ("8", "Канатная дорога 长江索道"),
]
y = 360
for n, s in ready:
    if n:
        badge(-3100, 0, n, True, 1) if False else None
        cx, cy = LX + 13, y + 11
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=GD, outline="white", width=2)
        text(cx, cy + 1, n, 16, "white", True, "mm")
    text(LX + 38, y, s, 18, "#263028")
    y += 28

y += 10
text(LX, y, "Не готово / ограничения", 25, RED, True)
y += 40
notready = [
    ("9", "Западнее x = −3 000 м и далее"),
    ("", "  к 鹅岭: не построено"),
    ("10", "Мосты 黄花园 и 长江: только вид,"),
    ("", "  без машин и пешеходов"),
    ("11", "Тоннели, trunk, развязки: второго"),
    ("", "  уровня нет, часть улиц — тупики"),
    ("12", "Помещения под магазины в Чунцине"),
    ("13", "Отель в небоскрёбе и ИИ людей"),
    ("", "  (заказ шага 5.76)"),
    ("14", "Южный берег и станция 上新街"),
    ("15", "Рельеф, метро, автобусы, звук"),
    ("16", "APK в поставке 5.86 отсутствовал"),
]
for n, s in notready:
    cx, cy = LX + 13, y + 11
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED, outline="white", width=2)
    text(cx, cy + 1, n, 16, "white", True, "mm")
    text(LX + 38, y, s, 18, "#3a2624")
    y += 29

y += 10
d.line([LX, y, W_IMG - 45, y], fill="#b9b4a6", width=2)
y += 16
for s in [
    "Геометрия — из chongqing.txt, но подписи и",
    "штриховка схематичны. За рамкой PLAY — вода,",
    "силуэты и дальние берега; ходить там нельзя.",
    "Чунцин в APK 5.71+ не клали; эта сборка — отдельно.",
]:
    text(LX, y, s, 16, "#6b6f76")
    y += 23

text(60, H_IMG - 48, "Зелёным — готовые районы; красным — то, что в README/PLAN/QA_REPORT 5.86 честно числится неготовым.", 18, "#4a4f57")
img.save(OUT)
print("saved", OUT, img.size, "P", len(P[1]), "R", len(R), "W", len(W), "G", len(G))