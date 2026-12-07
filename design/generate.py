"""온김에 UX 문서 생성기: User Flow, Information Architecture, 모바일 와이어프레임 9개.

색·문구는 Figma 시안(EBCojEUgxffs00hlC9YRJB, 페이지 'UI 시안') 그대로.
글꼴은 시안과 같은 Noto Sans KR (Windows 기본 설치, Pretendard 대체).
가게 이름은 상인 동의 전이라 가상 점포, 시각·분은 시연 가정(14:00 출발).
실행: python generate.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import math, json

OUT = Path(__file__).resolve().parent
FONT_DIR = Path('C:/Windows/Fonts')
(OUT / 'screens').mkdir(exist_ok=True)
for old in (OUT / 'screens').glob('*.png'): old.unlink()

S = 2  # render scale; every coordinate below is logical px

# Figma 색 토큰 (Color Hunt fff3e7 eecac1 527553 3c4d3e)
DOC = '#F7F3EE'; BG = '#FFF3E7'; CARD = '#FFFCF8'; RAISED = '#F3E8DC'; LINE = '#E9DCCB'; LINE2 = '#D8CAB7'
T1 = '#222B24'; T2 = '#4E5A50'; T3 = '#7D857D'; PH = '#A9AFA6'
BRAND = '#3C4D3E'; BRAND_D = '#2A382C'; BRAND_S = '#DDE7D6'; SUB = '#527553'
ACC = '#EECAC1'; ACC_S = '#F7E2DC'; WARN = '#B2461F'; WARN_S = '#F8DACB'; CAM = '#3A443B'

CMAP = set(TTFont(str(FONT_DIR / 'NotoSansKR-Regular.ttf')).getBestCmap())
_fonts = {}
def font(n, w=400):
    if (n, w) not in _fonts:
        f = ImageFont.truetype(str(FONT_DIR / 'NotoSansKR-VF.ttf'), round(n * S)); f.set_variation_by_axes([w])
        _fonts[(n, w)] = f
    return _fonts[(n, w)]
def width(s, n=15, w=400): return font(n, w).getlength(s) / S
USED = set()


class Canvas:
    def __init__(self, w, h, bg=DOC):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (round(w * S), round(h * S)), bg)
        self.d = ImageDraw.Draw(self.im)
    def text(self, x, y, s, n=15, fill=T1, w=400, anchor='la'):
        USED.update(s); self.d.text((x * S, y * S), s, font=font(n, w), fill=fill, anchor=anchor)
    def rect(self, x0, y0, x1, y1, r=0, fill=None, line=None, lw=1, corners=None):
        box = (x0 * S, y0 * S, x1 * S, y1 * S); lw = round(lw * S) if line else 0
        if r: self.d.rounded_rectangle(box, r * S, fill=fill, outline=line, width=lw, corners=corners)
        else: self.d.rectangle(box, fill=fill, outline=line, width=lw)
    def line(self, pts, fill=T3, lw=1.5):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, round(lw * S)), joint='curve')
    def poly(self, pts, fill):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    def oval(self, x0, y0, x1, y1, fill=None, line=None, lw=1):
        self.d.ellipse((x0 * S, y0 * S, x1 * S, y1 * S), fill=fill, outline=line, width=round(lw * S) if line else 0)
    def paste(self, im, x, y): self.im.paste(im, (round(x * S), round(y * S)))
    def dashed(self, x0, y0, x1, y1, r=12, line=T3, lw=1.5, dash=7, gap=5, fill=None):
        if fill: self.rect(x0, y0, x1, y1, r, fill=fill)
        def run(a, b, fixed, horiz):
            p = a
            while p < b:
                q = min(p + dash, b)
                self.line([(p, fixed), (q, fixed)] if horiz else [(fixed, p), (fixed, q)], line, lw)
                p = q + gap
        run(x0 + r, x1 - r, y0, True); run(x0 + r, x1 - r, y1, True)
        run(y0 + r, y1 - r, x0, False); run(y0 + r, y1 - r, x1, False)
        for cx, cy, a in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
            self.d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a, a + 90, fill=line, width=max(1, round(lw * S)))


def wrap(s, w, n=15, wt=400):
    out = []
    for p in s.split('\n'):
        line = ''
        for word in p.split(' '):
            cand = word if not line else line + ' ' + word
            if width(cand, n, wt) <= w: line = cand; continue
            if line: out.append(line)
            line = word
        out.append(line)
    return out

def para(c, x, y, s, w, n=15, fill=T1, wt=400, lh=None):
    lh = lh or round(n * 1.5)
    for ln in wrap(s, w, n, wt): c.text(x, y, ln, n, fill, wt); y += lh
    return y

def ic_chev(c, x, y, size=8, d='down', col=T3, lw=1.6):
    h = size / 2
    pts = {'down': [(x - h, y - h / 2), (x, y + h / 2), (x + h, y - h / 2)],
           'right': [(x - h / 2, y - h), (x + h / 2, y), (x - h / 2, y + h)]}[d]
    c.line(pts, col, lw)
def ic_close(c, x, y, s=6, col=T2):
    c.line([(x - s, y - s), (x + s, y + s)], col, 1.6); c.line([(x - s, y + s), (x + s, y - s)], col, 1.6)


# ---------- phone plate geometry ----------
PW, PHH = 460, 944
FX0, FY0, FX1, FY1 = 12, 40, 448, 848
X0, X1 = 32, 428
CW = X1 - X0
NAV_Y = 784
TABS = ['시간·취향', '내 코스', '가게 메모']

def btn(c, x0, y, x1, label, style='primary', h=48, n=15):
    fill, line, col = {'primary': (BRAND, None, CARD), 'secondary': (CARD, LINE2, T1), 'onDark': (CARD, None, T1)}[style]
    c.rect(x0, y, x1, y + h, 12, fill=fill, line=line)
    c.text((x0 + x1) / 2, y + h / 2, label, n, col, 500, 'mm')

def tag(c, x, y, t, fill=BRAND_S, col=BRAND, anchor='l'):
    w = width(t, 12, 500) + 16
    if anchor == 'r': x -= w
    c.rect(x, y - 11, x + w, y + 11, 6, fill=fill); c.text(x + w / 2, y, t, 12, col, 500, 'mm'); return w

# Each item draws at y and returns its bottom edge.
def it_header(c, y):
    c.text(X0, y + 14, '온김에', 19, BRAND, 700, 'lm')
    w = width('온양온천역', 13, 500) + 34
    c.rect(X1 - w, y, X1, y + 28, 14, fill=CARD, line=LINE)
    c.oval(X1 - w + 12, y + 11, X1 - w + 18, y + 17, fill=SUB); c.text(X1 - 12, y + 14, '온양온천역', 13, T1, 500, 'rm')
    return y + 40
def it_eyebrow(c, y, t): c.text(X0, y, t, 13, SUB, 500); return y + 18
def it_h1(c, y, t): c.text(X0, y - 4, t, 25, T1, 700); return y + 34
def it_label(c, y, t, right=None):
    c.text(X0, y, t, 14, T2, 500)
    if right: c.text(X1, y, right, 13, T3, 400, 'ra')
    return y + 20
def it_hint(c, y, t): c.text((X0 + X1) / 2, y, t, 13, T3, 400, 'ma'); return y + 18
def it_train(c, y, label, value, left, big):
    c.rect(X0, y, X1, y + 100, 14, fill=CARD, line=LINE)
    c.text(X0 + 16, y + 28, label, 15, T2, 500, 'lm')
    bw = width(value, 20, 700) + 48
    c.rect(X1 - 16 - bw, y + 10, X1 - 16, y + 46, 10, fill=BRAND_S)
    c.text(X1 - 16 - bw + 12, y + 28, value, 20, BRAND_D, 700, 'lm'); ic_chev(c, X1 - 32, y + 29, 9, 'down', BRAND_D, 2)
    c.line([(X0 + 16, y + 56), (X1 - 16, y + 56)], LINE, 1)
    c.text(X0 + 16, y + 78, left, 14, T3, 400, 'lm'); c.text(X1 - 16, y + 78, big, 20, T1, 700, 'rm')
    return y + 100
def it_trainrow(c, y, left, link):
    c.rect(X0, y, X1, y + 48, 12, fill=CARD, line=LINE)
    c.text(X0 + 16, y + 24, left, 15, T1, 500, 'lm'); c.text(X1 - 30, y + 24, link, 14, SUB, 500, 'rm'); ic_chev(c, X1 - 18, y + 24, 9, 'right', SUB)
    return y + 48
def it_pills(c, y, labels, sel):
    n = len(labels); gap = 8; w = (CW - gap * (n - 1)) / n
    for i, lb in enumerate(labels):
        x = X0 + i * (w + gap); on = i == sel
        c.rect(x, y, x + w, y + 48, 12, fill=BRAND if on else CARD, line=None if on else LINE2)
        c.text(x + w / 2, y + 24, lb, 17, CARD if on else T1, 700 if on else 500, 'mm')
    return y + 48
def it_field(c, y, value, ph=False):
    c.rect(X0, y, X1, y + 48, 12, fill=CARD, line=LINE2); c.text(X0 + 16, y + 24, value, 15, PH if ph else T1, 400, 'lm'); return y + 48
def it_area(c, y, ph, count):
    c.rect(X0, y, X1, y + 96, 12, fill=CARD, line=LINE2); c.text(X0 + 16, y + 18, ph, 15, PH, 400)
    c.text(X1 - 14, y + 82, count, 13, T3, 400, 'rm'); return y + 96
def it_chips(c, y, labels):
    x = X0
    for lb in labels:
        on = lb.startswith('*'); lb = lb.lstrip('*'); w = width(lb, 14, 500) + 28
        c.rect(x, y, x + w, y + 34, 17, fill=BRAND_S if on else CARD, line=None if on else LINE2)
        c.text(x + w / 2, y + 17, lb, 14, BRAND_D if on else T2, 500, 'mm'); x += w + 8
    return y + 34
def it_button(c, y, label, style='primary'): btn(c, X0, y, X1, label, style); return y + 48
def it_buttons(c, y, a, b):
    m = X0 + CW * 0.58; btn(c, X0, y, m - 4, a, 'primary'); btn(c, m + 4, y, X1, b, 'secondary'); return y + 48
def it_hero(c, y, lines):
    """dark time card: ('small'|'big'|'judge'|'foot', text...)"""
    h = 24 + sum({'small': 22, 'big': 52, 'judge': 30, 'foot': 22}[k] for k, *_ in lines)
    c.rect(X0, y, X1, y + h, 16, fill=BRAND); yy = y + 18
    for k, *t in lines:
        if k == 'small': c.text(X0 + 18, yy, t[0], 13, BRAND_S, 400); yy += 22
        if k == 'big':
            c.text(X0 + 18, yy - 6, t[0], 40, CARD, 700); c.text(X0 + 26 + width(t[0], 40, 700), yy + 16, t[1], 16, BRAND_S, 500); yy += 52
        if k == 'judge':
            x = X0 + 18
            for part, wt in [(t[0], 400), (t[1], 700), (t[2], 400)]:
                c.text(x, yy, part, 17, CARD if wt == 700 else BRAND_S, wt, 'la'); x += width(part, 17, wt)
            yy += 30
        if k == 'foot': c.text(X0 + 18, yy, t[0], 12, PH, 400); yy += 22
    return y + h
def it_bar(c, y, segs, legend, sub=None):
    total = sum(v for v, _, _ in segs); x = X0
    for v, col, hatched in segs:
        w = CW * v / total
        c.rect(x, y, x + w - 2, y + 12, 6, fill=col)
        if hatched:
            for k in range(int(x) - 12, int(x + w), 7): c.line([(max(k, x), y + 12 - max(0, x - k)), (min(k + 12, x + w - 2), y + max(0, k + 12 - (x + w - 2)))], WARN, 1)
        x += w
    yy = y + 26; x = X0
    for t, col in legend:
        c.rect(x, yy - 5, x + 10, yy + 5, 3, fill=col); c.text(x + 16, yy, t, 13, T2, 400, 'lm'); x += 26 + width(t, 13)
    if sub: c.text(X0, yy + 22, sub, 13, T3, 400, 'lm'); return yy + 32
    return yy + 10
def it_timeline(c, y, stops):
    for i, (t, name, meta, end) in enumerate(stops):
        cy = y + 22
        c.text(X0, cy, t, 14, T1, 700, 'lm')
        if i < len(stops) - 1: c.line([(X0 + 62, cy + 6), (X0 + 62, cy + 40)], LINE2, 1.5)
        if end: c.oval(X0 + 56, cy - 6, X0 + 68, cy + 6, fill=CARD, line=SUB, lw=2)
        else: c.oval(X0 + 56, cy - 6, X0 + 68, cy + 6, fill=SUB)
        c.text(X0 + 82, cy, name, 15, T1, 500, 'lm'); c.text(X1, cy, meta, 13, T3, 400, 'rm')
        y += 44
    return y
def it_note(c, y, title, sub, kind='soft'):
    fill, tc = {'soft': (RAISED, T1), 'warn': (WARN_S, WARN)}[kind]
    c.rect(X0, y, X1, y + 72, 14, fill=fill)
    c.text(X0 + 16, y + 24, title, 16, tc, 700, 'lm'); c.text(X0 + 16, y + 50, sub, 14, T2, 400, 'lm'); return y + 72
def it_short(c, y, have, short, sub):
    c.rect(X0, y, X1, y + 124, 16, fill=WARN_S)
    c.text(X0 + 18, y + 18, have, 15, T2, 500); c.text(X0 + 18, y + 42, short, 30, WARN, 700); c.text(X0 + 18, y + 92, sub, 14, T2, 400)
    return y + 124
def it_store(c, y, name, kind):
    c.rect(X0, y, X1, y + 56, 14, fill=CARD, line=LINE)
    c.text(X0 + 16, y + 28, name, 17, T1, 700, 'lm'); tag(c, X1 - 16, y + 28, kind, anchor='r'); return y + 56
def it_memo(c, y, text, meta, act):
    c.rect(X0, y, X1, y + 64, 14, fill=CARD, line=LINE)
    c.rect(X0, y + 12, X0 + 3, y + 52, 1.5, fill=ACC)
    c.text(X0 + 18, y + 22, text, 15, T1, 400, 'lm'); c.text(X0 + 18, y + 46, meta, 12, T3, 400, 'lm')
    c.text(X1 - 16, y + 46, act, 12, WARN if act == '삭제' else T2, 500, 'rm'); return y + 64
def it_ticket(c, y):
    c.rect(X0, y, X1, y + 196, 16, fill=BRAND)
    c.text(X0 + 18, y + 26, '온김에 코스 카드', 18, CARD, 700, 'lm'); c.text(X1 - 18, y + 26, '온양온천역 출발', 13, BRAND_S, 400, 'rm')
    for k, (n, name) in enumerate([('①', '가상 간식점 A'), ('②', '가상 체험점 B')]):
        cy = y + 66 + k * 34; c.text(X0 + 18, cy, n, 17, ACC, 700, 'lm'); c.text(X0 + 44, cy, name, 16, CARD, 500, 'lm')
    for x in range(X0 + 14, X1 - 14, 10): c.line([(x, y + 128), (x + 5, y + 128)], BRAND_S, 1)
    c.oval(X0 - 10, y + 118, X0 + 10, y + 138, fill=BG); c.oval(X1 - 10, y + 118, X1 + 10, y + 138, fill=BG)
    c.text(X0 + 18, y + 152, '예상', 12, BRAND_S, 400, 'lm'); c.text(X0 + 18, y + 174, '46분', 20, CARD, 700, 'lm')
    c.text(X0 + 150, y + 152, '실측', 12, BRAND_S, 400, 'lm'); c.text(X0 + 150, y + 174, '기록 전', 16, PH, 500, 'lm')
    return y + 196
def it_link(c, y, url, t):
    c.rect(X0, y, X1, y + 48, 12, fill=CARD, line=LINE2); c.text(X0 + 16, y + 24, url, 14, T1, 400, 'lm')
    tag(c, X1 - 12, y + 24, t, anchor='r'); return y + 48
def it_stop(c, y, num, name, meta, label, out=False):
    if out: c.dashed(X0, y, X1, y + 64, 14, PH, 1.5, fill=BG)
    else: c.rect(X0, y, X1, y + 64, 14, fill=CARD, line=LINE)
    if num: c.oval(X0 + 14, y + 18, X0 + 42, y + 46, fill=SUB); c.text(X0 + 28, y + 32, num, 14, CARD, 700, 'mm')
    tx = X0 + (54 if num else 16)
    c.text(tx, y + 22, name, 16, T3 if out else T1, 500, 'lm'); c.text(tx, y + 44, meta, 13, T3, 400, 'lm')
    tag(c, X1 - 14, y + 32, label, *( (RAISED, T3) if out else (BRAND_S, BRAND) ), anchor='r'); return y + 64

ITEM = {k[3:]: v for k, v in globals().items() if k.startswith('it_')}
GAP = {'eyebrow': 4, 'label': 8, 'h1': 10}

def statusbar(c, col=T1):
    c.text(36, 62, '9:41', 13, col, 600, 'lm')
    for i, h in enumerate([4, 6, 8, 10]): c.rect(368 + i * 5, 67 - h, 371 + i * 5, 67, fill=col)
    c.rect(394, 56, 416, 67, 3, line=col, lw=1.2); c.rect(396, 58, 410, 65, 1.5, fill=col); c.rect(417, 59, 419, 64, fill=col)

def run_items(c, y, items):
    for it in items:
        y = ITEM[it[0]](c, y, *it[1:]) + GAP.get(it[0], 12)
    return y - 12

def camera(scr, found):
    scr.rect(FX0, FY0, FX1, FY1, fill=CAM)
    for k in range(6): scr.rect(FX0, 120 + k * 70, FX1, 150 + k * 70, fill='#404B41')  # 시장 골목 셔터 결
    scr.rect(X0, 84, X0 + 64, 116, 16, fill='#2A332B'); scr.text(X0 + 32, 100, '닫기', 13, CARD, 500, 'mm')
    st = '표식 인식됨' if found else '표식을 찾는 중'; w = width(st, 13, 500) + 34
    scr.rect(X1 - w, 84, X1, 116, 16, fill='#2A332B'); scr.oval(X1 - w + 12, 97, X1 - w + 18, 103, fill=BRAND_S if found else ACC)
    scr.text(X1 - 12, 100, st, 13, CARD, 500, 'rm')
    mx, my, m = 230, 380, 48
    if found:
        scr.rect(mx - m, my - m, mx + m, my + m, 6, fill=CARD)
        for i in range(4):
            for j in range(4):
                if (i * 3 + j) % 3: scr.rect(mx - 36 + i * 18, my - 36 + j * 18, mx - 22 + i * 18, my - 22 + j * 18, fill=T1)
        scr.rect(X0 + 10, 196, X1 - 30, 268, 14, fill=CARD)
        scr.poly([(mx - 10, 268), (mx + 10, 268), (mx, 282)], CARD)
        scr.text(X0 + 26, 218, 'TIP · 2일 전', 12, SUB, 500, 'lm'); scr.text(X0 + 26, 246, '포장 가능, 현금 챙기세요', 17, T1, 500, 'lm')
    else:
        scr.dashed(mx - m, my - m, mx + m, my + m, 6, CARD, 1.5)
        scr.rect(X0 + 10, 200, X1 - 10, 268, 14, fill=CARD)
        scr.text(X0 + 26, 222, '표식을 놓쳤어요', 16, T1, 700, 'lm'); scr.text(X0 + 26, 248, '표식을 다시 비추거나 카드로 읽어요', 14, T2, 400, 'lm')
    for cx, cy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:  # 조준 모서리
        x, y = mx + cx * (m + 16), my + cy * (m + 16)
        scr.line([(x, y - cy * 18), (x, y), (x - cx * 18, y)], BRAND_S, 3)
    top = 620
    scr.rect(FX0, top, FX1, FY1 + 40, 22, fill=CARD, corners=(True, True, False, False)); scr.rect(212, top + 10, 248, top + 14, 2, fill=LINE2)
    scr.text(X0, top + 44, '가상 간식점 A', 20, T1, 700, 'lm'); tag(scr, X1, top + 44, '간식 · 메모 2개', anchor='r')
    a, b = ('이 가게에 메모 남기기', '메모 2개 카드로 읽기') if found else ('메모 2개 카드로 읽기', '이 가게에 메모 남기기')
    btn(scr, X0, top + 72, X1, a, 'primary'); btn(scr, X0, top + 128, X1, b, 'secondary')
    return top + 176

def draw_screen(s):
    plate = Canvas(PW, PHH)
    plate.text(14, 10, s['id'], 15, T3, 500); plate.text(20 + width(s['id'], 15, 500), 10, s['title'], 15, T1, 500)
    scr = Canvas(PW, PHH, BG)
    if s['kind'] == 'camera': y = camera(scr, s['found']); limit = FY1 - 20
    else: y = run_items(scr, 84, s['items']); limit = NAV_Y - 12
    statusbar(scr, CARD if s['kind'] == 'camera' else T1)
    assert y <= limit, (s['id'], round(y), limit)
    if s['nav'] is not None:
        scr.rect(FX0, NAV_Y, FX1, FY1, fill=CARD); scr.line([(FX0, NAV_Y), (FX1, NAV_Y)], LINE, 1)
        tw = (FX1 - FX0) / 3
        for i, t in enumerate(TABS):
            on = i == s['nav']; cx = FX0 + tw * i + tw / 2
            if on: scr.rect(cx - 18, NAV_Y + 8, cx + 18, NAV_Y + 11, 1.5, fill=BRAND)
            scr.text(cx, NAV_Y + 28, t, 13, BRAND if on else T3, 700 if on else 400, 'mm')
    scr.rect(180, 834, 280, 838, 2, fill=CARD if s['kind'] == 'camera' else T1)
    mask = Image.new('L', scr.im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((FX0 * S, FY0 * S, FX1 * S, FY1 * S), 36 * S, fill=255)
    plate.im.paste(scr.im, (0, 0), mask)
    plate.rect(FX0, FY0, FX1, FY1, 36, line=T1, lw=2)
    st = s['section']; bw = width(st, 12, 500) + 20
    plate.rect(14, 860, 14 + bw, 884, 6, fill=BRAND_S); plate.text(14 + bw / 2, 872, st, 12, BRAND_D, 500, 'mm')
    assert len(wrap(s['note'], 432, 13)) <= 2, s['id']
    para(plate, 14, 894, s['note'], 432, 13, T2, lh=19)
    return plate.im


# ---------- the 9 screens ----------
SCREENS = []
def screen(id, title, section, note, items=(), kind='page', nav=None, found=None):
    SCREENS.append(dict(id=id, title=title, section=section, note=note, kind=kind, nav=nav, found=found, items=list(items)))

A, B, C = 'A 코스 찾기', 'B 가게 메모', 'C 코스 공유'
screen('A1', '시간·취향 입력', A, '열차 출발 시각 입력이 기본, 남은 분은 빠른 선택 · 하고 싶은 것은 간식·식사·구경 칩 하나로 분류', nav=0, items=[
    ('header',), ('eyebrow', '01 · 출발 전'), ('h1', '시장, 잠깐 다녀올까?'),
    ('train', '내 열차 출발', '15:00', '지금 14:00', '남은 60분'),
    ('label', '남은 시간으로 선택'), ('pills', ['30', '45', '60', '90'], 2),
    ('label', '하고 싶은 것'), ('field', '간식이 먹고 싶어요'), ('chips', ['*간식', '식사', '구경']),
    ('button', '코스 확인'), ('hint', '가상 점포·시각으로 만든 시안이에요')])
screen('A2', '코스 결과', A, '가장 큰 숫자는 복귀 예상 시각, 판단 문장은 준비를 빼고 남는 분 · 막대는 60분 전체', nav=1, items=[
    ('header',), ('eyebrow', '02 · 예상 일정'), ('h1', '시장 두 곳에 들러요'),
    ('hero', [('small', '14:00 출발 가정'), ('big', '14:46', '역 복귀 예상'), ('judge', '탑승 준비를 빼면 ', '4분', ' 남아요'), ('foot', '15:00 열차 · 준비 10분 제외')]),
    ('bar', [(46, SUB, False), (10, ACC, False), (4, BRAND_S, False)], [('외출 46분', SUB), ('준비 10분', ACC), ('여유 4분', BRAND_S)], '도보 20분 · 대기 7분 · 체류 19분'),
    ('timeline', [('14:06', '가상 간식점 A', '대기 4 · 체류 8분', False), ('14:22', '가상 체험점 B', '대기 3 · 체류 11분', False), ('14:46', '역 복귀 예상', '15:00 열차', True)]),
    ('buttons', '첫 가게 메모 보기', '시간 바꾸기')])
screen('A3', '역 대기', A, '남은 시간이 가장 짧은 코스(33분)보다 적을 때 · 모자란 분을 한 줄로, 탑승 보장 아님을 함께', nav=1, items=[
    ('header',), ('eyebrow', '02 · 예상 일정'), ('h1', '역에서 기다려요'),
    ('short', '15분 남았어요', '18분이 모자라요', '한 곳도 최소 33분 걸려요'),
    ('bar', [(15, SUB, False), (18, WARN_S, True)], [('남은 15분', SUB), ('모자란 18분', WARN_S)]),
    ('hint', '지연·혼잡 미반영 · 탑승 보장 아님'), ('button', '시간 다시 입력', 'secondary')])
screen('B1', '표식 인식', B, '메모 말풍선은 표식 옆 · 아래 시트의 버튼 두 개는 B1b와 같은 자리', kind='camera', found=True)
screen('B1b', '표식 놓침', B, '카드로 읽기를 주 버튼으로 올림 · 읽던 사람이 쓰기 화면으로 넘어가지 않게', kind='camera', found=False)
screen('B2', '카드로 읽기', B, '카메라 거절·꺼짐·표식 놓침의 공통 도착지 · 같은 메모를 카드로, 메모마다 신고', nav=2, items=[
    ('header',), ('eyebrow', '03 · 카메라 없이'), ('h1', '카드로 읽어요'),
    ('note', '카메라가 꺼져 있어요', '메모는 카드로 볼 수 있어요'), ('store', '가상 간식점 A', '간식'),
    ('memo', '포장 가능, 현금 챙기세요', '2일 전', '신고'), ('memo', '점심 직전엔 줄이 길어요', '5일 전', '신고'),
    ('hint', '가게가 확인한 정보는 아니에요'), ('buttons', '메모 남기기', '카메라 켜기')])
screen('B3', '메모 남기기', B, '100자 제한 · 남의 메모는 신고, 내 메모는 삭제 · 이름·위치는 저장하지 않음', nav=2, items=[
    ('header',), ('eyebrow', '04 · 다음 사람을 위해'), ('h1', '한 줄 남기기'),
    ('label', '이 가게 메모', '가상 간식점 A'),
    ('memo', '포장 가능, 현금 챙기세요', '2일 전', '신고'), ('memo', '점심 직전엔 줄이 길어요', '내 메모 · 방금', '삭제'),
    ('area', '도움이 된 한 줄', '0/100'), ('hint', '이름·위치는 저장하지 않아요'), ('button', '메모 남기기')])
screen('C1', '코스 카드', C, '승차권 모양 카드 · 링크에는 고른 점포 ID만, 이름·동선 기록 없음', nav=1, items=[
    ('header',), ('eyebrow', '05 · 코스 카드'), ('h1', '친구에게 보낼 카드'),
    ('ticket',), ('link', 'ongime.example/c/A1-B2', '점포 ID만'), ('hint', '링크엔 점포 ID만 담겨요'),
    ('buttons', '링크 복사', '실제 시간 기록')])
screen('C2', '친구 코스 재계산', C, '친구의 열차 시각으로만 다시 계산 · 시간 안에 못 가는 가게는 번호 없이 제외로', nav=1, items=[
    ('header',), ('eyebrow', '06 · 친구가 열었어요'), ('h1', '내 열차에 맞췄어요'),
    ('trainrow', '내 열차 14:50 출발', '시각 바꾸기'),
    ('hero', [('small', '14:00 출발 가정'), ('big', '14:23', '역 복귀 예상'), ('judge', '탑승 준비를 빼면 ', '17분', ' 남아요'), ('foot', '14:50 열차 · 준비 10분 제외')]),
    ('label', '이번 코스는 1곳이에요'),
    ('stop', '1', '가상 간식점 A', '대기 4분 · 체류 8분', '포함'), ('stop', None, '가상 체험점 B', '두 곳엔 56분 필요', '제외', True),
    ('hint', '지연·혼잡 미반영 · 탑승 보장 아님'), ('buttons', '이 코스로 시작', '취향 다시 고르기')])


# ---------- document pages ----------
DATE = '2026.12.08 · Figma 온김에 UIUX 시안'
FOOT = 'Figma 시안 기준 재구성 · 가게 이름은 상인 동의 전이라 가상 점포, 시각·분은 시연 가정(14:00 출발) · 지연·혼잡 미반영, 탑승 보장 아님'
def doc_page(title, sub, w, h):
    c = Canvas(w, h)
    c.oval(80, 50, 90, 60, fill=SUB); c.text(100, 55, '온김에 UX 문서', 16, T2, 500, 'lm')
    c.text(w - 80, 55, DATE, 14, T3, 400, 'rm')
    c.text(80, 84, title, 40, T1, 500); c.text(80, 146, sub, 18, T2)
    c.line([(80, h - 64), (w - 80, h - 64)], LINE2, 1); c.text(80, h - 40, FOOT, 14, T3, 400, 'lm')
    return c

def node(c, x, y, w, h, title, body='', dash=False):
    if dash: c.dashed(x, y, x + w, y + h, 14, T3, 1.5, fill=DOC)
    else: c.rect(x, y, x + w, y + h, 14, fill=CARD, line=LINE2)
    c.text(x + 20, y + 20, title, 20, T1, 500)
    if body: para(c, x + 20, y + 54, body, w - 40, 16, T2, lh=23)

def arrow(c, pts, col=T3, lw=1.5, head=10):
    c.line(pts, col, lw); (x0, y0), (x1, y1) = pts[-2], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
    c.poly([(x1, y1), (x1 - head * math.cos(a - .45), y1 - head * math.sin(a - .45)), (x1 - head * math.cos(a + .45), y1 - head * math.sin(a + .45))], col)

def route(c, pts):  # signature: the main journey drawn as a route with stops, like a rail line
    arrow(c, pts, SUB, 3, 13); c.oval(pts[0][0] - 5, pts[0][1] - 5, pts[0][0] + 5, pts[0][1] + 5, fill=SUB)

def flow():
    c = doc_page('User Flow', '열차 시각 입력 → 코스 → 가게 메모 → 공유가 핵심 흐름 · 카메라가 없어도 같은 메모를 카드로 읽음', 2500, 1820)
    xs = [85, 475, 865, 1255, 1645, 2035]; w = 345; nh = 104
    def lane(y, label): c.text(85, y - 60, label, 22, T1, 600); c.line([(85, y - 22), (2415, y - 22)], LINE2, 1)
    def mainrow(y, vals):
        for i, (t, b) in enumerate(vals): node(c, xs[i], y, w, nh, t, b)
        for i in range(5): route(c, [(xs[i] + w + 6, y + 52), (xs[i + 1] - 6, y + 52)])
    def branch(y, col, span, t, b, dash=False, up=False):
        x = xs[col]; ww = w * span + 45 * (span - 1); node(c, x, y, ww, nh, t, b, dash)
        cx = xs[col] + w / 2
        arrow(c, [(cx, y - 4), (cx, y - 58)] if up else [(cx, y - 60), (cx, y - 6)])
    L1, L2, L3 = 300, 700, 1100
    lane(L1, '01  코스 찾기')
    mainrow(L1, [('앱 열기', '온양온천역 · 지금 시각'), ('A1 시간·취향', '내 열차 출발 · 남은 분 · 하고 싶은 것'),
                 ('필요 시간 계산', '왕복 도보 + 대기 + 체류 + 준비 10분'), ('A2 코스 결과', '56분 이상 두 곳 · 복귀 예상'),
                 ('첫 가게 메모 보기', '가게 메모 탭으로'), ('가게 도착', '표식(QR) 비추기')])
    y2 = L1 + 170
    branch(y2, 1, 1, '시간 바꾸기', 'A2·A3에서 다시 입력', up=True)
    branch(y2, 2, 1, '영업·휴게 밖 가게', '후보에서 빠짐 · 마감 경계 포함', dash=True)
    branch(y2, 3, 1, '한 곳 코스', '33~56분이면 한 곳만')
    node(c, xs[4], y2, w, nh, 'A3 역 대기', '33분 미만 · 모자란 분 표시', dash=True)
    arrow(c, [(xs[3] + w - 40, L1 + nh + 4), (xs[4] + 40, y2 - 6)])  # A2 자리의 시간 부족 상태
    route(c, [(xs[5] + w / 2, L1 + nh + 6), (xs[5] + w / 2, 612), (xs[0] + w / 2, 612), (xs[0] + w / 2, L2 - 6)])
    c.text(xs[5] + w / 2 - 16, 594, '카메라로 가게 메모 열기', 15, T2, 400, 'rm')
    lane(L2, '02  가게 메모')
    mainrow(L2, [('카메라 권한', '허용하면 표식 인식'), ('B1 표식 인식', '표식 옆 메모 말풍선'),
                 ('메모 읽기', '앞사람의 한 줄 팁'), ('B3 메모 남기기', '100자 이하 · 이름·위치 없음'),
                 ('저장', '이 가게 메모 목록에 추가'), ('다음 가게 · 역 복귀', '코스 순서대로')])
    y2 = L2 + 170
    branch(y2, 0, 1, '권한 거절', '바로 B2 카드로 읽기', dash=True)
    branch(y2, 1, 1, 'B1b 표식 놓침', '다시 비추기 · 카드로 읽기', dash=True)
    branch(y2, 2, 1, 'B2 카드로 읽기', '같은 메모 · 카메라 켜기')
    branch(y2, 4, 1, '신고 · 삭제', '남의 메모 신고 · 내 메모 삭제')
    lane(L3, '03  코스 공유')
    mainrow(L3, [('코스 마침', '역 복귀'), ('C1 코스 카드', '점포 순서 · 예상 46분'),
                 ('링크 복사', '고른 점포 ID만 담김'), ('친구가 링크 열기', '이름·동선 기록 없음'),
                 ('내 열차 확인', '친구 기기의 출발 시각'), ('C2 다시 계산', '포함 A · 제외 B')])
    y2 = L3 + 170
    branch(y2, 1, 1, '실제 시간 기록', '선택 · 카드에 실측 추가')
    branch(y2, 4, 1, '시각 바꾸기', 'C2에서 다시 입력', up=True)
    branch(y2, 5, 1, '이 코스로 시작', 'A2로 · 취향 다시 고르기는 A1로')
    c.rect(85, 1460, 2415, 1660, 16, fill=CARD, line=LINE2); c.text(117, 1488, '읽는 법', 20, T1, 500)
    route(c, [(117, 1552), (197, 1552)]); c.text(217, 1552, '핵심 흐름 (시간 → 코스 → 메모 → 공유)', 17, T1, 400, 'lm')
    arrow(c, [(797, 1552), (877, 1552)]); c.text(897, 1552, '갈림길 · 보조 경로', 17, T1, 400, 'lm')
    c.dashed(1257, 1534, 1337, 1570, 8, T3, 1.5); c.text(1357, 1552, '예외 · 시간 부족', 17, T1, 400, 'lm')
    para(c, 117, 1600, '필요 시간 = 왕복 도보 + 점포별 예상 대기 + 체류 + 탑승 준비 10분. 두 곳 56분, 한 곳 33분은 시연 데이터 기준이며 열차 탑승을 보장하지 않습니다. 공유 링크에는 고른 점포 ID만 담고 이름·위치·이동 기록은 넣지 않습니다.', 2260, 17, T2, lh=26)
    return c

def ia():
    c = doc_page('Information Architecture', '하단 탭 3개와 공유 링크 진입 1개 · 화면 ID는 Figma 시안과 같음', 2500, 1820)
    c.rect(880, 236, 1620, 330, 16, fill=CARD, line=LINE2)
    c.oval(906, 266, 918, 278, fill=SUB); c.text(930, 272, '온김에', 22, T1, 600, 'lm')
    c.text(906, 300, '상단: 로고 · 역 표시 온양온천역', 16, T2, 400, 'lm')
    gw, gx = 545, [85, 680, 1275, 1870]
    c.line([(1250, 330), (1250, 370)], T3, 1.5); c.line([(gx[0] + gw / 2, 370), (gx[3] + gw / 2, 370)], T3, 1.5)
    groups = [('시간·취향', '하단 탭', ['A1 시간·취향 입력', '내 열차 출발 시각 (기본 입력)', '남은 시간 30 · 45 · 60 · 90분', '하고 싶은 것 → 간식 · 식사 · 구경', '코스 확인 → A2 또는 A3']),
              ('내 코스', '하단 탭', ['A2 코스 결과 · 복귀 예상 · 남는 분', '시간 막대 · 가게별 타임라인', 'A3 역 대기 (시간 부족)', 'C1 코스 카드 · 링크 복사', '실제 시간 기록 (선택)']),
              ('가게 메모', '하단 탭', ['B1 표식 인식 · 메모 말풍선', 'B1b 표식 놓침', 'B2 카드로 읽기 (카메라 없이)', 'B3 메모 남기기 · 100자', '남의 메모 신고 · 내 메모 삭제']),
              ('공유 링크', '탭 아님 · 링크로 진입', ['C2 친구 코스 재계산', '친구의 열차 시각 확인 · 입력', '포함 가게 · 제외 가게', '이 코스로 시작 → A2', '취향 다시 고르기 → A1'])]
    for i, (title, kind, rows) in enumerate(groups):
        x = gx[i]; cx = x + gw / 2; link = i == 3
        arrow(c, [(cx, 370), (cx, 404)])
        if link: c.dashed(x, 410, x + gw, 506, 14, T3, 1.5, fill=DOC)
        else: c.rect(x, 410, x + gw, 506, 14, fill=CARD, line=LINE2)
        c.text(x + 22, 438, title, 22, T1, 600, 'lm'); c.text(x + 22, 476, kind, 15, T3, 400, 'lm')
        c.rect(x, 530, x + gw, 840, 14, fill=CARD, line=LINE)
        for j, r in enumerate(rows):
            c.oval(x + 24, 566 + j * 54, x + 30, 572 + j * 54, fill=T3); c.text(x + 42, 569 + j * 54, r, 18, T1, 400, 'lm')
    sections = [('데이터와 저장 위치', '점포: 동의한 가게만 · 서버\n메모: 점포 ID · 본문 100자 · 시각 · 신고 수\n코스: 점포 ID 목록 · 공유 링크\n열차 시각: 이 기기에만'),
                ('시간 계산', '왕복 도보 + 대기 + 체류 + 준비 10분\n영업·휴게·마감 시간 밖 가게는 제외\n두 곳 56분 · 한 곳 33분 (시연 데이터)\n지연·혼잡 미반영 · 탑승 보장 아님'),
                ('카메라 없이도', '권한 거절 → B2 카드로 읽기\n표식 놓침 → B1b → B2\nAR과 카드에 같은 메모\n메모마다 신고 · 내 메모는 삭제')]
    for i, (title, body) in enumerate(sections):
        x = 85 + i * 785; c.rect(x, 900, x + 740, 1220, 16, fill=CARD, line=LINE2)
        c.text(x + 28, 928, title, 22, T1, 500); yy = 986
        for ln in body.split('\n'): c.text(x + 28, yy, ln, 18, T1); yy += 40
    c.rect(85, 1280, 2415, 1460, 16, fill=RAISED); c.text(117, 1312, '구조에서 따로 표시한 것', 20, T1, 500)
    para(c, 117, 1358, 'C2는 탭이 아니라 공유 링크로 들어오는 화면이라 하단 탭은 내 코스로 표시합니다. 코스 결과(A2)와 역 대기(A3)는 같은 자리의 두 상태입니다. 가게 이름은 상인 동의 전이라 가상 점포로 쓰고, 영수증·이름·상세 동선·실시간 위치는 모으지 않습니다.', 2250, 18, T2, lh=30)
    return c

def save(img, name, preview=True):
    img.save(OUT / f'{name}.png', optimize=True)
    if preview: p = img.copy(); p.thumbnail((1600, 1600), Image.LANCZOS); p.save(OUT / f'{name}_미리보기.png')

plates = []
for s in SCREENS:
    im = draw_screen(s); plates.append(im)
    im.save(OUT / 'screens' / f"{s['id']}_{s['title'].replace('·', '_')}.png")

boards = []
for j in range(0, len(SCREENS), 6):
    rows_n = (min(6, len(SCREENS) - j) + 2) // 3  # 마지막 장은 화면 수만큼만
    c = doc_page(f'와이어프레임 {j // 6 + 1:02}', '모바일 화면과 상태 · 가상 점포, 시각은 시연 가정', 1640, 300 + rows_n * 980)
    for k, si in enumerate(range(j, min(j + 6, len(SCREENS)))):
        c.paste(plates[si], 80 + (k % 3) * 510, 236 + (k // 3) * 980)
    boards.append(c.im); save(c.im, f'03_와이어프레임_{j // 6 + 1:02}', False)

# 전체: 섹션별 한 줄씩
rows = [[p for p, s in zip(plates, SCREENS) if s['section'] == sec] for sec in (A, B, C)]
sw, sh = PW * S // 2, PHH * S // 2
sheet = Canvas((4 * (sw + 20) + 60) / S, (3 * (sh + 80) + 160) / S)
sheet.text(40, 30, '온김에 와이어프레임 전체', 30, T1, 500); sheet.text(420, 48, f'{len(SCREENS)}개 화면 · 코스 찾기 3 · 가게 메모 4 · 코스 공유 2', 18, T2, 400, 'lm')
for r, (sec, row) in enumerate(zip((A, B, C), rows)):
    y = 110 + r * (sh + 80) / S; sheet.text(40, y, sec, 18, SUB, 600)
    for i, im in enumerate(row): sheet.im.paste(im.resize((sw, sh), Image.LANCZOS), (80 + i * (sw + 20), round((y + 34) * S)))
save(sheet.im, '03_와이어프레임_전체')

flow_im = flow().im; save(flow_im, '01_User_Flow')
ia_im = ia().im; save(ia_im, '02_Information_Architecture')

pages = [flow_im, ia_im, *boards]
pages[0].save(OUT / '온김에_UX_2026-12-08.pdf', save_all=True, append_images=pages[1:], resolution=200.0)
(OUT / 'screen_inventory.json').write_text(json.dumps(
    [{k: v for k, v in s.items() if k != 'items'} | {'items': [list(map(str, it)) for it in s['items']]} for s in SCREENS],
    ensure_ascii=False, indent=2), encoding='utf-8')

missing = {ch for ch in USED if ord(ch) not in CMAP and not ch.isspace()}
assert not missing, f'Noto Sans KR에 없는 글자: {missing}'
print('Generated', len(SCREENS), 'screen plates;', len(pages), 'PDF pages')
