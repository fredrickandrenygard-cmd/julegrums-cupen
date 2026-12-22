"""Brettede A5-julekort (A4 liggende, tosidig, vend på kort kant) for Juleslaget 2026."""
import math, random, os
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, 'fonts') + '/'
for n, f in [('PF', 'PlayfairBlack.ttf'), ('PFI', 'PlayfairBlackItalic.ttf'), ('Black', 'ArchivoBlack.ttf'), ('Arch', 'Archivo.ttf'), ('ArchB', 'ArchivoBold.ttf')]:
    pdfmetrics.registerFont(TTFont(n, F + f))

# samme farger som nettsiden: grandmørk grønn, tranebær, krem og gull
RED = (0.639, 0.09, 0.176); DEEP = (0.353, 0.055, 0.098); BLK = (0.059, 0.133, 0.098); PINE = (0.122, 0.29, 0.208)
SNOW = (0.965, 0.933, 0.859); CREAM = SNOW; PIN = (0.765, 0.78, 0.80); GOLD = (0.831, 0.678, 0.31); WHITE = (1, 1, 1)
BASE = 'https://fredrickandrenygard-cmd.github.io/julegrums-cupen/'
PW, PH = landscape(A4); CW = PW / 2; CH = PH        # each panel = A5 portrait

FOLK = [
    dict(slug='natalie', mask=3, name='Natalie', hei='Kjære Natalie,', motif='hat', brev=[
        'Du er 17, kan alt om alt og har sett hver eneste juletradisjon i denne familien minst seksten ganger. I kveld får du noe helt nytt å himle med øynene over.',
        'Konvolutten på mobilen din inneholder tre runder. De blir verre. Mye verre. Du har ett eneste mål: ikke stå igjen til slutt.',
        'Jeg har full tro på deg. Nesten.']),
    dict(slug='jim', mask=1, name='Jim', hei='Kjære Jim,', motif='candle', brev=[
        'Du har overlevd mange juler med oss – pinnekjøtt, svigerfamilie og den årlige diskusjonen om ribbesvor. Du har sittet trygt i sofaen. Det er over nå.',
        'I kveld er det tre runder, og hver av dem er flauere enn den forrige. Vinneren av hver runde slipper unna. Den siste snurrer straffehjulet.',
        'Velkommen til familien. Igjen.']),
    dict(slug='anita', mask=1, name='Anita', hei='Kjære mamma,', motif='glitter', brev=[
        'Du har laget jul for oss i årevis: sju slag, ribbe og gaver pakket klokka to natt til julaften. Takk. Virkelig.',
        'I kveld er det din tur til å lage noe annet: støy. Tre runder, stadig flauere, og ingen får slippe billig unna – heller ikke du.',
        'Du har oppdratt oss til dette. Nå får du se resultatet.']),
]

def col(c, rgb): c.setFillColorRGB(*rgb)
def stroke(c, rgb): c.setStrokeColorRGB(*rgb)

def ransom(c, text, x, y, size):
    pal = [(WHITE, BLK, 'Black', -4), (BLK, SNOW, 'Black', 3), (RED, SNOW, 'PFI', 2), (PINE, SNOW, 'Black', -2), (GOLD, BLK, 'Black', 5)]
    pad = size * .12; ws = []
    for i, ch in enumerate(text):
        if ch == ' ': ws.append(size * .35); continue
        ws.append(pdfmetrics.stringWidth(ch, pal[(i * 3) % 5][2], size) + 2 * pad + size * .04)
    cx = x - sum(ws) / 2; k = 0
    for ch, w in zip(text, ws):
        if ch != ' ':
            bg, fg, f, r = pal[(k * 3) % 5]; k += 1
            c.saveState(); c.translate(cx + w / 2, y + size * .35); c.rotate(r)
            col(c, bg); stroke(c, GOLD); c.setLineWidth(.6); c.rect(-w / 2 + size * .02, -size * .55, w - size * .04, size * 1.12, stroke=1 if bg == WHITE else 0, fill=1)
            col(c, fg); c.setFont(f, size); c.drawCentredString(0, -size * .36, ch); c.restoreState()
        cx += w

def pin(c, x, y, s=1, rot=-28):
    c.saveState(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.setLineCap(1)
    stroke(c, (.55, .57, .6)); c.setLineWidth(1.6)
    p = c.beginPath(); p.moveTo(0, 0); p.lineTo(34, 0); p.arcTo(30, -7, 38, 0, 90, 180); p.lineTo(4, -7); c.drawPath(p, stroke=1, fill=0)
    stroke(c, PIN); c.setLineWidth(1.3); c.circle(1, -3.5, 3.5, stroke=1, fill=0)
    col(c, (.6, .63, .66)); stroke(c, (.43, .45, .48)); c.setLineWidth(.6); c.roundRect(30, -9.5, 8, 11, 2, stroke=1, fill=1)
    c.restoreState()

def star(c, x, y, r, rgb, rot=0):
    p = c.beginPath()
    for i in range(10):
        a = math.radians(rot + i * 36); rr = r if i % 2 == 0 else r * .42
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.sin(a), y + rr * math.cos(a))
    p.close(); col(c, rgb); c.drawPath(p, stroke=0, fill=1)

def floor_shadow(c, w):
    col(c, (.87, .82, .71)); c.ellipse(-w, -9, w, 9, stroke=0, fill=1)

# ---------- motifs (drawn around origin, ~150pt tall, light from upper left) ----------
def m_hat(c):
    floor_shadow(c, 82)
    p = c.beginPath(); p.moveTo(-62, 14); p.curveTo(-58, 80, -30, 128, 18, 138); p.curveTo(52, 144, 82, 118, 92, 72)
    p.curveTo(80, 92, 62, 104, 46, 100); p.curveTo(56, 70, 60, 40, 62, 14); p.close(); col(c, RED); c.drawPath(p, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(24, 14); p.curveTo(30, 60, 32, 92, 46, 100); p.curveTo(62, 104, 80, 92, 92, 72); p.curveTo(84, 96, 66, 112, 40, 112)
    p.curveTo(44, 80, 50, 40, 62, 14); p.close(); col(c, DEEP); c.drawPath(p, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(-52, 30); p.curveTo(-46, 80, -22, 120, 16, 130); c.setLineWidth(2.5); stroke(c, (.92, .4, .46)); c.setLineCap(1); c.drawPath(p, stroke=0 if False else 1, fill=0)
    col(c, (.86, .84, .8)); c.roundRect(-72, -6, 144, 32, 16, stroke=0, fill=1)
    col(c, WHITE); c.roundRect(-72, 0, 144, 28, 14, stroke=0, fill=1)
    col(c, (.86, .84, .8)); c.circle(94, 66, 16, stroke=0, fill=1); col(c, WHITE); c.circle(91, 69, 14, stroke=0, fill=1)
    col(c, BLK); c.circle(-6, 72, 25, stroke=0, fill=1); col(c, (.35, .33, .34)); c.circle(-6, 72, 16, stroke=0, fill=1)
    col(c, BLK); c.circle(-6, 72, 6.5, stroke=0, fill=1); col(c, (.62, .62, .64)); c.circle(-8.5, 74.5, 2.2, stroke=0, fill=1)
    stroke(c, BLK); c.setLineWidth(3.2); c.setLineCap(1)
    for r in (36, 48): c.arc(-6 - r, 72 - r, -6 + r, 72 + r, 150, 60)
    for (x, y, s_) in [(-96, 112, 1.1), (-74, 146, .85), (-118, 76, .8)]:
        col(c, BLK); c.saveState(); c.translate(x, y); c.scale(s_, s_); c.rotate(-20); c.ellipse(-7, -5, 7, 5, stroke=0, fill=1); c.restoreState()
        c.setLineWidth(2.4 * s_); c.line(x + 6 * s_, y, x + 6 * s_, y + 26 * s_); c.line(x + 6 * s_, y + 26 * s_, x + 16 * s_, y + 20 * s_)

def m_candle(c):
    floor_shadow(c, 70)
    col(c, BLK); c.ellipse(-62, -6, 62, 14, stroke=0, fill=1)
    col(c, (.25, .22, .23)); c.ellipse(-62, -2, 62, 18, stroke=0, fill=1)
    col(c, (.95, .9, .78)); c.rect(-34, 8, 68, 102, stroke=0, fill=1)
    col(c, (.86, .79, .64)); c.rect(10, 8, 24, 102, stroke=0, fill=1)
    col(c, (.99, .96, .88)); c.ellipse(-34, 102, 34, 118, stroke=0, fill=1)
    col(c, (.9, .84, .7)); c.ellipse(-26, 106, 26, 114, stroke=0, fill=1)
    # drip
    p = c.beginPath(); p.moveTo(-20, 108); p.curveTo(-20, 92, -12, 92, -12, 108); p.close(); col(c, (.99, .96, .88)); c.drawPath(p, stroke=0, fill=1)
    # label
    col(c, RED); c.rect(-34, 40, 68, 34, stroke=0, fill=1); col(c, DEEP); c.rect(10, 40, 24, 34, stroke=0, fill=1)
    col(c, WHITE); c.setFont('Black', 8.5); c.drawCentredString(0, 61, 'PINNEKJØTT'); c.setFont('ArchB', 7.5); c.drawCentredString(0, 48, 'brenner i 400 t')
    # wick + flame
    stroke(c, BLK); c.setLineWidth(2); c.line(0, 110, 0, 120)
    p = c.beginPath(); p.moveTo(0, 118); p.curveTo(-16, 132, -6, 152, 2, 166); p.curveTo(12, 148, 16, 132, 0, 118); p.close(); col(c, (.98, .62, .1)); c.drawPath(p, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(0, 121); p.curveTo(-8, 130, -3, 142, 1, 150); p.curveTo(7, 140, 8, 130, 0, 121); p.close(); col(c, (1, .9, .35)); c.drawPath(p, stroke=0, fill=1)
    # stink lines
    stroke(c, (.35, .55, .3)); c.setLineWidth(2.6); c.setLineCap(1)
    for x0 in (-52, 44, 64):
        p = c.beginPath(); p.moveTo(x0, 96)
        for k in range(4): p.curveTo(x0 - 8, 104 + k * 16, x0 + 8, 108 + k * 16, x0, 112 + k * 16)
        c.drawPath(p, stroke=1, fill=0)

def m_glitter(c):
    floor_shadow(c, 80)
    rnd = random.Random(7)
    for k in range(70):
        a = math.radians(rnd.uniform(-60, 60)); d = rnd.uniform(30, 125)
        x = d * math.sin(a); y = 70 + d * math.cos(a) * .95
        rgb = rnd.choice([RED, GOLD, GOLD, (.7, .72, .75), DEEP])
        if k % 3 == 0: star(c, x, y, rnd.uniform(3, 7), rgb, rnd.uniform(0, 36))
        else: col(c, rgb); c.circle(x, y, rnd.uniform(1, 2.6), stroke=0, fill=1)
    # envelope back + open flap
    col(c, (.9, .88, .84)); c.rect(-62, 0, 124, 76, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(-62, 76); p.lineTo(0, 132); p.lineTo(62, 76); p.close(); col(c, (.95, .93, .89)); c.drawPath(p, stroke=0, fill=1)
    col(c, BLK); c.rect(-58, 46, 116, 28, stroke=0, fill=1)
    for k in range(14):
        star(c, rnd.uniform(-50, 50), rnd.uniform(52, 70), rnd.uniform(2, 4), rnd.choice([GOLD, RED, PIN]), rnd.uniform(0, 36))
    p = c.beginPath(); p.moveTo(-62, 0); p.lineTo(0, 44); p.lineTo(62, 0); p.close(); col(c, (.93, .91, .87)); c.drawPath(p, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(-62, 0); p.lineTo(-8, 40); p.lineTo(-62, 76); p.close(); col(c, WHITE); c.drawPath(p, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(62, 0); p.lineTo(8, 40); p.lineTo(62, 76); p.close(); col(c, (.88, .86, .82)); c.drawPath(p, stroke=0, fill=1)
    stroke(c, BLK); c.setLineWidth(1.4); c.rect(-62, 0, 124, 76, stroke=1, fill=0)
    col(c, RED); c.circle(0, 34, 11, stroke=0, fill=1); col(c, DEEP); c.circle(0, 34, 7, stroke=0, fill=1)

MOTIF = dict(hat=m_hat, candle=m_candle, glitter=m_glitter)

def flau(c, x, y, n, label):
    c.setFont('ArchB', 13); col(c, BLK); c.drawString(x, y, label)
    for k in range(5):
        c.saveState(); c.translate(x + 120 + k * 22, y - 1); c.skew(-18, 0)
        if k < n: col(c, RED); c.rect(0, 0, 16, 12, stroke=0, fill=1)
        else: stroke(c, BLK); c.setLineWidth(1.4); c.rect(0, 0, 16, 12, stroke=1, fill=0)
        c.restoreState()
    c.setFont('Black', 13); col(c, BLK); c.drawString(x + 120 + 5 * 22 + 8, y, f'{n}/5')

def tape(c, cx, cy, w, text, rot):
    c.saveState(); c.translate(cx, cy); c.rotate(rot)
    col(c, (.75, .73, .7)); c.rect(-w / 2 + 3, -15 - 3, w, 30, stroke=0, fill=1)
    col(c, BLK); c.rect(-w / 2, -15, w, 30, stroke=0, fill=1)
    stroke(c, GOLD); c.setLineWidth(1); c.line(-w / 2, 11, w / 2, 11); c.line(-w / 2, -11, w / 2, -11)
    col(c, GOLD); c.setFont('Black', 11); c.drawCentredString(0, -4, text); c.restoreState()

def frame(c, fill=True):
    m = 7 * mm
    if fill: col(c, CREAM); c.roundRect(m, m, CW - 2 * m, CH - 2 * m, 4 * mm, stroke=0, fill=1)
    stroke(c, GOLD); c.setLineWidth(2); c.roundRect(m + 2.5 * mm, m + 2.5 * mm, CW - 2 * m - 5 * mm, CH - 2 * m - 5 * mm, 3 * mm, stroke=1, fill=0)
    c.setLineWidth(.6); c.roundRect(m + 4 * mm, m + 4 * mm, CW - 2 * m - 8 * mm, CH - 2 * m - 8 * mm, 2 * mm, stroke=1, fill=0)
    for x, y in ((m + 4 * mm, m + 4 * mm), (CW - m - 4 * mm, m + 4 * mm), (m + 4 * mm, CH - m - 4 * mm), (CW - m - 4 * mm, CH - m - 4 * mm)):
        col(c, CREAM if fill else WHITE); c.circle(x, y, 2.6 * mm, stroke=0, fill=1); star(c, x, y, 2.4 * mm, RED if fill else GOLD)

def divider(c, x, y, rgb=GOLD, w=22 * mm):
    stroke(c, rgb); c.setLineWidth(1.2); c.line(x - w, y, x - 4 * mm, y); c.line(x + 4 * mm, y, x + w, y); star(c, x, y, 2.2 * mm, rgb)

# ---------- panels ----------
def front(c, ox, f):
    c.saveState(); c.translate(ox, 0); frame(c)
    ransom(c, 'GOD JUL', CW / 2, CH - 32 * mm, 28)
    col(c, BLK); c.setFont('PFI', 50); c.drawCentredString(CW / 2, CH - 56 * mm, f['name'])
    divider(c, CW / 2, CH - 63 * mm)
    c.saveState(); c.translate(CW / 2, 58 * mm); c.scale(1.32, 1.32); MOTIF[f['motif']](c); c.restoreState()
    tape(c, CW / 2, 35 * mm, CW - 24 * mm, 'IKKE ÅPNE FØR DOMMEREN SIER FRA', -4)
    pin(c, 26 * mm, 37 * mm, 1.3, -30)
    col(c, RED); c.setFont('Black', 9); c.drawCentredString(CW / 2, 19 * mm, 'JULESLAGET 2026')
    c.restoreState()

def back(c, ox):
    c.saveState(); c.translate(ox, 0); frame(c)
    ransom(c, 'JULESLAGET', CW / 2, CH / 2 + 30 * mm, 20); ransom(c, '2026', CW / 2, CH / 2 + 15 * mm, 20)
    divider(c, CW / 2, CH / 2 + 6 * mm)
    col(c, BLK); c.setFont('Black', 14); c.drawCentredString(CW / 2, CH / 2 - 2 * mm, '3 deltakere · 3 runder · 1 taper')
    c.setFont('Arch', 12)
    for k, t in enumerate(['Inneholder: julegrums, punk og spor av verdighet.', 'Ingen angrerett. Ingen klagerett.', 'Dommerens ord er lov.']):
        c.drawCentredString(CW / 2, CH / 2 - 13 * mm - k * 17, t)
    rnd = random.Random(3); x = CW / 2 - 30 * mm; y = 30 * mm
    while x < CW / 2 + 30 * mm:
        w = rnd.choice([.6, 1, 1.6, 2.4]); col(c, BLK); c.rect(x, y, w, 14 * mm, stroke=0, fill=1); x += w + rnd.choice([.8, 1.2, 2])
    c.setFont('ArchB', 8); c.drawCentredString(CW / 2, y - 5 * mm, 'Pris: 1 stk verdighet')
    c.restoreState()

def inside_left(c, ox, f):
    c.saveState(); c.translate(ox, 0); frame(c, fill=False); L = 18 * mm; R = CW - 18 * mm; y = CH - 29 * mm
    col(c, RED); c.setFont('PFI', 28); c.drawString(L, y, f['hei']); y -= 13 * mm
    col(c, BLK)
    for para in f['brev']:
        for line in simpleSplit(para, 'Arch', 13, R - L): c.setFont('Arch', 13); c.drawString(L, y, line); y -= 18
        y -= 10
    col(c, BLK); c.setFont('PFI', 22); c.drawString(L, y - 6, '– Dommeren'); y -= 15 * mm
    # rules box
    bh = 44 * mm; col(c, GOLD); c.roundRect(L + 2.5 * mm, y - bh - 2.5 * mm, R - L, bh, 2.5 * mm, stroke=0, fill=1)
    col(c, BLK); c.roundRect(L, y - bh, R - L, bh, 2.5 * mm, stroke=0, fill=1)
    col(c, GOLD); c.setFont('PFI', 16); c.drawString(L + 6 * mm, y - 11 * mm, 'Slik virker det')
    col(c, WHITE); c.setFont('Arch', 12)
    yy = y - 20 * mm
    for t in ['Alle tre tar reklamen. Vinneren er trygg.', 'De to andre møtes i punk-duellen.', 'Taperen snurrer straffehjulet.', 'Dommeren styrer alt fra sin telefon.']:
        star(c, L + 7.5 * mm, yy + 3.5, 2.6, GOLD); col(c, WHITE); c.drawString(L + 11 * mm, yy, t); yy -= 16
    stroke(c, GOLD); c.setLineWidth(.8); c.setDash(3, 3); c.line(L, 35 * mm, R, 35 * mm); c.setDash()
    col(c, RED); c.setFont('PFI', 12); c.drawString(L, 28 * mm, 'P.S.')
    col(c, BLK); c.setFont('Arch', 11); yy = 28 * mm
    for line in simpleSplit('Leser du dette før dommeren har sagt fra? Nissen har notert det. Det kan bli trukket fra i poeng.', 'Arch', 11, R - L - 10 * mm):
        c.drawString(L + 10 * mm, yy, line); yy -= 14
    c.restoreState()

def inside_right(c, ox, f):
    c.saveState(); c.translate(ox, 0); frame(c, fill=False)
    col(c, BLK); c.setFont('PF', 24); c.drawCentredString(CW / 2, CH - 27 * mm, 'Skann når dommeren')
    col(c, RED); c.setFont('PFI', 24); c.drawCentredString(CW / 2, CH - 37 * mm, 'sier fra')
    s = 58 * mm; M = 10 * mm; qx = (CW - s) / 2; qy = CH - 44 * mm - M - s + 3 * mm
    col(c, GOLD); c.roundRect(qx - M + 3 * mm, qy - M - 3 * mm, s + 2 * M, s + 2 * M, 2.5 * mm, stroke=0, fill=1)
    col(c, WHITE); stroke(c, BLK); c.setLineWidth(2.5); c.roundRect(qx - M, qy - M, s + 2 * M, s + 2 * M, 2.5 * mm, stroke=1, fill=1)
    # mask chosen per person: the automatic choice for Jim (mask 2) scanned poorly in tests
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0, mask_pattern=f['mask']); q.add_data(BASE + '#' + f['slug']); q.make(fit=True)
    m = q.get_matrix(); n = len(m); u = s / n; col(c, BLK)
    for r, row in enumerate(m):
        for k, v in enumerate(row):
            if v: c.rect(qx + k * u, qy + s - (r + 1) * u, u + .05, u + .05, stroke=0, fill=1)
    pin(c, qx + s + 2 * mm, qy + s + M + 4 * mm, 1.2, -18)
    y = qy - M - 18 * mm; x = CW / 2 - 50 * mm
    col(c, BLK); c.setFont('Black', 11); c.drawString(x, y + 8 * mm, 'FLAUHETSNIVÅ')
    for i, (lab, n) in enumerate([('Reklamen', 3), ('Punk-duellen', 4), ('Straffehjulet', 5)]): flau(c, x, y - i * 9 * mm, n, lab)
    col(c, BLK); c.setFont('ArchB', 12); c.drawCentredString(CW / 2, 24 * mm, 'Ta med mobilen. Skru på lyden.')
    c.setFont('Arch', 12); c.drawCentredString(CW / 2, 18.5 * mm, 'Det er ingen vei tilbake.')
    c.restoreState()

def fold_ticks(c):
    stroke(c, (.7, .7, .7)); c.setLineWidth(.5); c.setDash(2, 2)
    c.line(CW, PH - 6 * mm, CW, PH - 1 * mm); c.line(CW, 1 * mm, CW, 6 * mm); c.setDash()

out = os.path.join(HERE, 'brettekort-A4-tosidig.pdf')
c = canvas.Canvas(out, pagesize=(PW, PH)); c.setTitle('Juleslaget 2026 – brettede julekort')
for f in FOLK:
    back(c, 0); front(c, CW, f); fold_ticks(c); c.showPage()      # outside
    inside_left(c, 0, f); inside_right(c, CW, f); c.showPage()     # inside
c.save(); print(out)
