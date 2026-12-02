#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Схематичный план игрового Пекина сверху (шаг 5.32) с отметками готовности.

Это НЕ снимок со спутника и не точная геодезия, а наглядная схема по данным
README.md / PLAN.md: игровая зона 1690 x 1845 м, объекты расставлены по их
реальному взаимному положению. Готовое закрашено зелёным, неготовое — красным.

Запуск:  python3 tools/make_beijing_plan.py [выходной.png]
Нужен Pillow (pip install pillow).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "beijing_plan.png"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1880, 1420
img = Image.new("RGB", (W, H), "#f4f1e8")
d = ImageDraw.Draw(img)

def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)

def text(x, y, s, sz=20, fill="#20242a", bold=False, anchor=None):
    d.text((x, y), s, font=font(sz, bold), fill=fill, anchor=anchor)

def rect(box, fill, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)

def dashed(x0, y0, x1, y1, fill, width=2, dash=10, gap=7):
    import math
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    t = 0
    while t < dist:
        e = min(t + dash, dist)
        d.line([x0 + ux * t, y0 + uy * t, x0 + ux * e, y0 + uy * e], fill=fill, width=width)
        t = e + gap

def hatch(box, color, step=14, width=2):
    """Красная штриховка неготовой зоны."""
    x0, y0, x1, y1 = box
    d.rectangle(box, outline=color, width=3)
    for k in range(int(x0 - (y1 - y0)), int(x1), step):
        xa, ya = max(k, x0), y0
        xb, yb = min(k + (y1 - y0), x1), y1
        if xa < x1 and xb > x0:
            d.line([xa, ya, xb, yb], fill=color, width=width)

def badge(cx, cy, n, ready=True, r=17):
    c = "#1d7a3d" if ready else "#b3261e"
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline="white", width=2)
    text(cx, cy + 1, str(n), 19, "white", True, anchor="mm")

def label(x, y, s, sz=19, color="#20242a", bold=False, anchor=None, bg=None):
    if bg:
        f = font(sz, bold)
        b = d.textbbox((x, y), s, font=f, anchor=anchor)
        d.rectangle([b[0] - 5, b[1] - 3, b[2] + 5, b[3] + 3], fill=bg)
    text(x, y, s, sz, color, bold, anchor)

# ---------- Заголовок ----------
text(60, 34, "ПЕКИН · план игровой зоны сверху", 40, "#171a20", True)
text(62, 90, "ShopSim, шаг 5.32 (версия 0.5.31) · зона 1690 × 1845 м · статус на 11.11.2026", 22, "#4a4f57")
d.line([60, 126, W - 60, 126], fill="#b9b4a6", width=2)

# ---------- Карта: локальные координаты, x — восток, z — юг ----------
X0, Z0 = 70, 160
S = 0.56                       # px на метр
MW, MH = 1690 * S, 1845 * S    # 946 x 1033

def R(x0, z0, x1, z1):
    return [X0 + x0 * S, Z0 + z0 * S, X0 + x1 * S, Z0 + z1 * S]

def P(x, z):
    return X0 + x * S, Z0 + z * S

# фон зоны и сетка
rect([X0 - 12, Z0 - 12, X0 + MW + 12, Z0 + MH + 12], "#e9e5d8", "#8f8a7b", 2)
for x in range(-800, 801, 200):
    px, _ = P(x, 0)
    d.line([px, Z0, px, Z0 + MH], fill="#dfdacb", width=1)
for z in range(-800, 901, 200):
    _, pz = P(0, z)
    d.line([X0, pz, X0 + MW, pz], fill="#dfdacb", width=1)

GREEN, GREEN_D = "#bfe3c6", "#1d7a3d"
RED, RED_D = "#f3b7b0", "#b3261e"
WATER = "#bcd8e8"
ROAD = "#d8d3c6"

# Вода: ров вокруг Запретного города
rect(R(-505, -930, 505, -370), WATER)
# Запретный город: стены готовы, внутренние дворы — нет
rect(R(-480, -915, 480, -390), "#e6cfae", "#8a6d3b", 3)
hatch(R(-440, -875, 440, -500), RED_D, step=22, width=2)
label(*P(0, -690), "ЗАПРЕЩНЫЙ ГОРОД", 24, "#6b5326", True, anchor="mm")
label(*P(0, -650), "стены и южный вход Умэнь — готовы", 18, "#3f5a34", anchor="mm")
label(*P(0, -615), "внутренние дворы за Умэнь — НЕ готовы", 18, RED_D, True, anchor="mm")
badge(*P(0, -540), "9", ready=False, r=20)

# Умэнь, Дуаньмэнь, Тяньаньмэнь
for z0, z1, name, num in [(-420, -385, "Умэнь", 3), (-375, -345, "Дуаньмэнь", 3), (-340, -300, "Тяньаньмэнь", 3)]:
    rect(R(-95, z0, 95, z1), GREEN, GREEN_D, 2)
    label(*P(0, (z0 + z1) / 2), name, 17, GREEN_D, True, anchor="mm")

# Чанъаньцзе
rect(R(-845, -295, 845, -235), ROAD, "#a8a294", 2)
label(*P(-820, -265), "проспект Чанъаньцзе", 18, "#5a564c", anchor="lm")
badge(*P(650, -265), "12", ready=False)

# Парки по сторонам
rect(R(-470, -225, -270, -35), GREEN, GREEN_D, 2)
label(*P(-370, -130), "Парк", 17, GREEN_D, True, anchor="mm")
label(*P(-370, -105), "Чжуншань", 17, GREEN_D, anchor="mm")
rect(R(270, -225, 470, -35), GREEN, GREEN_D, 2)
label(*P(370, -130), "Храм", 17, GREEN_D, True, anchor="mm")
label(*P(370, -105), "предков", 17, GREEN_D, anchor="mm")

# Площадь
rect(R(-250, -235, 250, 560), GREEN, GREEN_D, 3)
label(*P(0, -160), "ПЛОЩАДЬ ТЯНЬАНЬМЭНЬ", 25, GREEN_D, True, anchor="mm")
label(*P(0, -125), "готова: плитка, флагшток, хуабяо, проходы", 17, "#3f5a34", anchor="mm")
# флагшток
fx, fz = P(0, -70)
d.ellipse([fx - 7, fz - 7, fx + 7, fz + 7], fill="#c89b3c", outline="#7a5f1d", width=2)
badge(fx + 45, fz, "14", ready=False, r=15)
# памятник
rect(R(-30, 55, 30, 115), "#9cc7a5", GREEN_D, 2)
label(*P(0, 85), "Обелиск", 16, GREEN_D, True, anchor="mm")
badge(*P(70, 40), "4", ready=True, r=15)
# мавзолей
rect(R(-85, 265, 85, 365), GREEN, GREEN_D, 2)
label(*P(0, 315), "Мавзолей", 17, GREEN_D, True, anchor="mm")
badge(*P(110, 255), "13", ready=False, r=15)

# Великий зал и Национальный музей
rect(R(-620, -150, -270, 260), GREEN, GREEN_D, 2)
label(*P(-445, 40), "Дом народных", 19, GREEN_D, True, anchor="mm")
label(*P(-445, 70), "собраний", 19, GREEN_D, True, anchor="mm")
rect(R(270, -150, 620, 260), GREEN, GREEN_D, 2)
label(*P(445, 40), "Национальный", 19, GREEN_D, True, anchor="mm")
label(*P(445, 70), "музей", 19, GREEN_D, True, anchor="mm")
badge(*P(445, -100), "5", ready=True, r=15)

# Чжэнъянмэнь и Цяньмэнь
rect(R(-110, 600, 110, 655), GREEN, GREEN_D, 2)
label(*P(0, 627), "Чжэнъянмэнь", 17, GREEN_D, True, anchor="mm")
rect(R(-70, 700, 70, 760), GREEN, GREEN_D, 2)
label(*P(0, 730), "башня Цяньмэнь", 17, GREEN_D, True, anchor="mm")
badge(*P(120, 680), "6", ready=True, r=15)

# Улица Цяньмэнь и магазины (не готовы)
rect(R(-45, 760, 45, 922), ROAD, "#a8a294", 2)
label(*P(55, 800), "ул. Цяньмэнь", 17, "#5a564c", anchor="lm")
hatch(R(-150, 790, 150, 905), RED_D, step=18, width=2)
label(*P(0, 850), "помещения под магазины", 17, RED_D, True, anchor="mm")
label(*P(0, 875), "не расставлены", 16, RED_D, anchor="mm")
badge(*P(170, 815), "10", ready=False)

# Хутуны на востоке
rect(R(280, 560, 810, 905), GREEN, GREEN_D, 2)
label(*P(545, 610), "ХУТУНЫ", 22, GREEN_D, True, anchor="mm")
label(*P(545, 640), "серые кирпичные дома, черепица,", 16, "#3f5a34", anchor="mm")
label(*P(545, 662), "вывески иероглифами — готовы", 16, "#3f5a34", anchor="mm")
hatch(R(330, 715, 760, 865), RED_D, step=18, width=2)
label(*P(545, 770), "магазины и внутренние дворы", 17, RED_D, True, anchor="mm")
label(*P(545, 795), "не готовы", 17, RED_D, True, anchor="mm")
badge(*P(770, 700), "11", ready=False)

# Западная жилая застройка
rect(R(-800, 400, -300, 890), "#d9e6d4", GREEN_D, 2)
label(*P(-550, 520), "кварталы к западу", 19, GREEN_D, True, anchor="mm")
label(*P(-550, 550), "здания с OSM, крыши,", 16, "#3f5a34", anchor="mm")
label(*P(-550, 572), "улицы, деревья — готово", 16, "#3f5a34", anchor="mm")
badge(*P(-740, 450), "7", ready=True, r=16)

# Метки неготовых деталей крыш
badge(*P(-480, -870), "15", ready=False)
# Северная стрелка
nx, ny = X0 + MW - 45, Z0 + 45
d.polygon([(nx, ny - 38), (nx - 15, ny + 22), (nx, ny + 12), (nx + 15, ny + 22)], fill="#333a44")
text(nx, ny + 34, "N", 20, "#333a44", True, anchor="mm")

# Масштаб
sx0, sy0 = X0, Z0 + MH + 34
rect([sx0, sy0, sx0 + 200 * S, sy0 + 10], "#333a44")
text(sx0, sy0 + 22, "0", 15, "#333a44")
text(sx0 + 200 * S, sy0 + 22, "200 м", 15, "#333a44", anchor="ra")

# ---------- Правая панель: легенда ----------
PX = 1100
d.line([PX - 30, 150, PX - 30, H - 60], fill="#b9b4a6", width=2)
text(PX, 160, "Условные знаки", 27, "#171a20", True)
rect([PX, 205, PX + 44, 237], GREEN, GREEN_D, 2)
text(PX + 58, 207, "готово в игре (шаг 5.32)", 20, "#20242a")
rect([PX, 247, PX + 44, 279], "#f3b7b0", RED_D, 2)
text(PX + 58, 249, "не готово / следующий шаг", 20, "#20242a")

text(PX, 312, "Готово", 25, GREEN_D, True)
ready_items = [
    ("1", "Площадь, флагшток, колонны хуабяо"),
    ("2", "Ворота Тяньаньмэнь: 5 проездов,"),
    ("", "  портрет, лозунги, фонари; Дуаньмэнь"),
    ("3", "Умэнь, ров, стены и угловые башни"),
    ("4", "Обелиск, мавзолей, Дом собраний,"),
    ("", "  Национальный музей"),
    ("5", "Парк Чжуншань, Храм предков"),
    ("6", "Чжэнъянмэнь и башня Цяньмэнь"),
    ("7", "2138 зданий, 2343 отрезка улиц,"),
    ("", "  388 площадок, 1331 дерево"),
    ("8", "Хутуны снаружи, иероглифы на вывесках"),
    ("9", "Прохожие, туристы, машины, автобус,"),
    ("", "  фургоны с едой; рейс из Самары"),
]
y = 350
for n, s in ready_items:
    if n:
        badge(PX + 13, y + 11, n, ready=True, r=13)
        text(PX + 38, y, s, 18, "#263028")
    else:
        text(PX + 38, y, s, 18, "#263028")
    y += 27

y += 12
text(PX, y, "Не готово (PLAN § 2а4)", 25, RED_D, True)
y += 40
not_items = [
    ("10", "Помещения под магазины: Цяньмэнь,"),
    ("", "   хутуны"),
    ("11", "Внутренние дворы хутунов / кварталов"),
    ("12", "Велосипеды и электроскутеры"),
    ("13", "Очередь к мавзолею"),
    ("14", "Подъём флага на рассвете"),
    ("15", "Загнутые углы крыш, роспись балок"),
    ("16", "Внутренние дворы Запретного города"),
    ("17", "Подписи улиц на карте по-китайски"),
]
for n, s in not_items:
    badge(PX + 13, y + 11, n, ready=False, r=13)
    text(PX + 38, y, s, 18, "#3a2624")
    y += 29

y += 14
d.line([PX, y, W - 60, y], fill="#b9b4a6", width=2)
y += 16
text(PX, y, "Схема, не геодезия", 19, "#6b6f76", True)
y += 28
for s in [
    "Объекты стоят по реальному взаимному положению,",
    "размеры и форма упрощены. Источник: README.md",
    "(шаг 5.32) и PLAN.md (§ 2а4). Точные координаты —",
    "в assets/beijing.txt, которого в этом репозитории нет.",
]:
    text(PX, y, s, 16, "#6b6f76")
    y += 23

# Нижняя строка
text(60, H - 48, "Зелёным отмечено то, что уже описано как сделанное; красным — перечень «Дальше» из плана.", 18, "#4a4f57")

img.save(OUT)
print("saved", OUT, img.size)