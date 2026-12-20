"""Edición dinámica OODA — reel «test del habla» (parte 1 + parte 2)."""
import json, math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/594132419426/scratchpad"
W, H, FPS = 1080, 1920, 30
PREVIEW = "--preview" in sys.argv

# ---------- marca ----------
PLUM1, PLUM2 = (106, 42, 104), (62, 22, 64)
ROSE, ROSE2 = (194, 128, 111), (176, 111, 102)
DARK = (42, 18, 64)
WHITE = (255, 255, 255)
CREAM = (253, 246, 242)
GREEN, AMBER, CORAL = (92, 170, 120), (226, 172, 72), (214, 100, 110)

def F(name, size, var=None):
    f = ImageFont.truetype(f"{S}/fonts/{name}", size)
    if var is not None:
        f.set_variation_by_axes([var])
    return f
POP_XB = lambda s: F("Poppins-ExtraBold.ttf", s)
POP_SB = lambda s: F("Poppins-SemiBold.ttf", s)
POP_MD = lambda s: F("Poppins-Medium.ttf", s)
CINZEL = lambda s: F("Cinzel%5Bwght%5D.ttf", s, 700)
CORM_I = lambda s: F("CormorantGaramond-Italic%5Bwght%5D.ttf", s, 700)

# ---------- utilidades de dibujo ----------
def grad_box(w, h, r, c1=PLUM1, c2=PLUM2, border=None):
    g = np.zeros((h, w, 4), np.uint8)
    t = np.linspace(0, 1, h)[:, None]
    for i in range(3):
        g[..., i] = (c1[i] * (1 - t) + c2[i] * t).astype(np.uint8)
    g[..., 3] = 255
    im = Image.fromarray(g, "RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    im.putalpha(m)
    if border:
        ImageDraw.Draw(im).rounded_rectangle([1, 1, w - 2, h - 2], r, outline=border, width=4)
    return im

def shadowed(im, blur=18, off=8, alpha=110):
    pad = blur * 2
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh.paste((20, 5, 25, 255), (pad, pad + off), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out

def tw(font, s):
    b = font.getbbox(s)
    return b[2] - b[0]

def text_c(d, cx, y, s, font, fill, **kw):
    d.text((cx - tw(font, s) / 2 - font.getbbox(s)[0], y), s, font=font, fill=fill, **kw)

def check_icon(size, col=ROSE, fg=WHITE):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size * 4
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=fg, width=int(s * .1), joint="curve")
    return im.resize((size, size), Image.LANCZOS)

def no_icon(size, col=ROSE):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); s = size * 4; w = int(s * .1)
    d.ellipse([w // 2, w // 2, s - w // 2, s - w // 2], outline=col, width=w)
    d.line([(s * .22, s * .22), (s * .78, s * .78)], fill=col, width=w)
    return im.resize((size, size), Image.LANCZOS)

def heart(size, col=ROSE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    pts = []
    for k in range(200):
        a = 2 * math.pi * k / 200
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((s / 2 + x * s / 36, s / 2 - y * s / 36 - s * .03))
    ImageDraw.Draw(im).polygon(pts, fill=col)
    return im.resize((size, size), Image.LANCZOS)

def bookmark(size, col=WHITE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(s*.22, s*.08), (s*.78, s*.08), (s*.78, s*.92), (s*.5, s*.7), (s*.22, s*.92)], fill=col)
    return im.resize((size, size), Image.LANCZOS)

def share_icon(size, col=WHITE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(s*.08, s*.45), (s*.92, s*.1), (s*.62, s*.92), (s*.48, s*.56)], fill=col)
    ImageDraw.Draw(im).line([(s*.48, s*.56), (s*.92, s*.1)], fill=(0, 0, 0, 0), width=int(s*.05))
    return im.resize((size, size), Image.LANCZOS)

# ---------- piezas gráficas ----------
def pill(s, font, bg=PLUM1, fg=WHITE, icon=None, padx=34, h=None, border=None, bg2=None):
    th = font.getbbox("Ág")[3]
    h = h or th + 34
    iw = (icon.width + 16) if icon else 0
    w = int(tw(font, s) + padx * 2 + iw)
    im = grad_box(w, h, h // 2, bg, bg2 or bg, border)
    d = ImageDraw.Draw(im)
    x = padx
    if icon:
        im.alpha_composite(icon, (x, (h - icon.height) // 2)); x += iw
    d.text((x - font.getbbox(s)[0], (h - th) / 2 - 2), s, font=font, fill=fg)
    return im

def hook_card():
    top = pill("EL TEST DEL HABLA", CINZEL(40), ROSE, WHITE, padx=36)
    f = CORM_I(84)
    l1, l2 = "¿Tu ejercicio cuida", "tu corazón?"
    w = max(tw(f, l1), tw(f, l2)) + 110
    box = grad_box(w, 230, 40, border=ROSE)
    d = ImageDraw.Draw(box)
    text_c(d, w / 2, 18, l1, f, WHITE)
    text_c(d, w / 2, 112, l2, f, (240, 200, 188))
    out = Image.new("RGBA", (max(w, top.width), box.height + top.height - 30), (0, 0, 0, 0))
    out.alpha_composite(box, ((out.width - w) // 2, top.height - 30))
    out.alpha_composite(top, ((out.width - top.width) // 2, 0))
    return shadowed(out)

def stamp_card():
    f1, f2 = CINZEL(66), POP_SB(38)
    w = 760
    box = grad_box(w, 200, 34, border=ROSE)
    d = ImageDraw.Draw(box)
    text_c(d, w / 2, 26, "TEST DEL HABLA", f1, WHITE)
    d.line([(w * .3, 118), (w * .7, 118)], fill=ROSE, width=3)
    text_c(d, w / 2, 132, "Solo necesitas tu voz", f2, (240, 200, 188))
    return shadowed(box)

def bubble_card():
    f = POP_XB(52)
    s = "Di una frase completa"
    w, h = tw(f, s) + 100, 130
    im = Image.new("RGBA", (w, h + 40), (0, 0, 0, 0))
    im.alpha_composite(grad_box(w, h, 50, CREAM, CREAM, border=ROSE), (0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(w * .2, h - 4), (w * .2 + 50, h - 4), (w * .2 - 10, h + 38)], fill=CREAM)
    d.line([(w * .2 + 50, h - 2), (w * .2 - 10, h + 38), (w * .2, h - 2)], fill=ROSE, width=4)
    text_c(d, w / 2, 26, s, f, PLUM2)
    return shadowed(im)

SEM_ROWS = [
    (GREEN, "Hablas, pero no cantas", "¡Vas perfecto!"),
    (AMBER, "Cantas sin esfuerzo", "Sube un poquito el ritmo"),
    (CORAL, "No terminas la frase", "Baja la velocidad"),
]
def sem_header():
    return shadowed(pill("TU SEMÁFORO AL CAMINAR", CINZEL(36), ROSE, WHITE, padx=40))

def sem_row(i, checked, glow=0.0):
    col, a, b = SEM_ROWS[i]
    w, h = 900, 124
    bg = grad_box(w, h, 30, PLUM1, PLUM2, border=(ROSE if not glow else (240, 200, 188)))
    d = ImageDraw.Draw(bg)
    d.ellipse([28, h / 2 - 26, 80, h / 2 + 26], fill=col)
    d.ellipse([40, h / 2 - 18, 54, h / 2 - 4], fill=(255, 255, 255, 120))
    if checked:
        d.text((104, 14), a, font=POP_SB(38), fill=(235, 220, 235))
        d.text((104, 60), b, font=POP_XB(44), fill=(240, 190, 170))
        bg.alpha_composite(check_icon(70, ROSE), (w - 96, (h - 70) // 2))
    else:
        d.text((104, (h - 56) / 2), a, font=POP_SB(46), fill=WHITE)
    im = shadowed(bg, blur=12, off=6)
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle([20, 20, im.width - 20, im.height - 20], 40, outline=(255, 210, 190, int(200 * glow)), width=10)
        g = g.filter(ImageFilter.GaussianBlur(10))
        g.alpha_composite(im); im = g
    return im

def calma_card():
    f = CORM_I(150)
    s = "calma"
    w = tw(f, s) + 160
    im = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((40, -10), s, font=f, fill=WHITE, stroke_width=4, stroke_fill=PLUM2)
    im.alpha_composite(heart(90), (w - 110, 40))
    return shadowed(im, blur=14, off=4, alpha=160)

def alert_header():
    return shadowed(pill("Detente si sientes:", POP_XB(50), PLUM1, WHITE, padx=44, bg2=PLUM2, border=ROSE))

def chip(s):
    return shadowed(pill(s, POP_SB(44), CREAM, PLUM2, icon=heart(40, CORAL), padx=34, border=ROSE), blur=10, off=5)

def action_bar():
    return shadowed(pill("Busca atención médica", POP_XB(52), ROSE, WHITE, icon=check_icon(52, WHITE, ROSE), padx=40))

def good_header():
    return shadowed(pill("Lo bueno del test", CINZEL(42), ROSE, WHITE, padx=40))

def tick_chip(s):
    return shadowed(pill(s, POP_XB(48), PLUM1, WHITE, icon=check_icon(50, ROSE), padx=34, bg2=PLUM2, border=ROSE), blur=10, off=5)

def cta(s1, s2, icon):
    w, h = 900, 190
    box = grad_box(w, h, 36, PLUM1, PLUM2, border=ROSE)
    d = ImageDraw.Draw(box)
    c = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(c).ellipse([0, 0, 119, 119], fill=ROSE)
    c.alpha_composite(icon, (30, 30))
    box.alpha_composite(c, (40, 35))
    d.text((190, 32), s1, font=POP_XB(52), fill=WHITE)
    d.text((190, 104), s2, font=POP_MD(38), fill=(240, 200, 188))
    return shadowed(box)

def end_card():
    w, h = 940, 560
    box = grad_box(w, h, 46, PLUM1, PLUM2, border=ROSE)
    d = ImageDraw.Draw(box)
    box.alpha_composite(heart(110), (w // 2 - 55, 34))
    text_c(d, w / 2, 150, "Camina con calma", CORM_I(104), WHITE)
    text_c(d, w / 2, 270, "Sin miedo y con ciencia", CORM_I(58), (240, 200, 188))
    d.line([(w * .25, 362), (w * .75, 362)], fill=ROSE, width=3)
    text_c(d, w / 2, 386, "DRA. JAHZEEL VALERO", CINZEL(46), WHITE)
    text_c(d, w / 2, 448, "C A R D I O L O G Í A", CINZEL(30), ROSE)
    return shadowed(box)

# ---------- línea de tiempo ----------
A_END = 30.70
def B(t):  # tiempo del clip 2 -> tiempo global (se recortó 8.78–9.04)
    return A_END + t if t < 8.78 else A_END + 8.78 + (t - 9.04)
END = 49.30
FREEZE = END - 1.5

els = []  # (img, cx, cy, t_in, t_out, kind)
def add(img, cx, cy, t0, t1, kind="pop"):
    els.append((img, cx, cy, t0, t1, kind))

# Parte 1
add(hook_card(), 540, 330, 0.05, 3.0)
p1 = pill("Sin aparatos", POP_XB(50), CREAM, PLUM2, icon=no_icon(48, CORAL), border=ROSE)
p2 = pill("Sin reloj", POP_XB(50), CREAM, PLUM2, icon=no_icon(48, CORAL), border=ROSE)
add(shadowed(p1), 540 - p2.width // 2 - 20, 300, 4.85, 6.3)
add(shadowed(p2), 540 + p1.width // 2 + 20, 300, 5.80, 6.3)
add(stamp_card(), 540, 310, 6.34, 10.5)
add(bubble_card(), 540, 300, 10.6, 12.55)
add(sem_header(), 540, 175, 12.6, 29.2)
ROW_Y = [300, 432, 564]
ROW_T = [(12.68, 15.14), (19.14, 21.48), (24.08, 26.88)]
sem_imgs = {(i, c, g): sem_row(i, c, g) for i in range(3) for c in (0, 1) for g in ((0.0, 1.0) if i == 0 else (0.0,))}
add(calma_card(), 540, 330, 29.35, A_END - 0.05)
# Parte 2
add(alert_header(), 540, 175, B(0.95), B(8.6))
for k, (s, t) in enumerate([("Dolor en el pecho", 1.42), ("Mareo", 2.72), ("Un ahogo que no se pasa", 3.56)]):
    add(chip(s), 540, 300 + k * 112, B(t), B(8.6))
add(action_bar(), 540, 650, B(5.48), B(8.6))
add(good_header(), 540, 175, B(9.10), B(12.0))
for k, (s, t) in enumerate([("Es gratis", 9.88), ("Siempre lo llevas", 10.56), ("Funciona", 11.34)]):
    add(tick_chip(s), 540, 300 + k * 116, B(t), B(12.0))
add(cta("Guárdalo", "para tu próxima caminata", bookmark(60)), 540, 330, B(12.06), B(14.6))
add(cta("Compártelo", "con quien quieres cuidar", share_icon(60)), 540, 330, B(14.68), FREEZE - 0.3)
END_IMG = end_card()

# subtítulos
KEY = set("""corazón ejercicio hablar aparato reloj test habla caminas cantar perfecto intensidad subir ritmo aire frase
velocidad calma dolor pecho mareo ahogo detente atención médica gratis funciona guarda caminata compártelo cuidar bueno""".split())
FIX = {"tes": "test", "de": None, "la": None, "habla": None, "debe": "debes", "una": "un", "ojo": "ahogo", "buscan": "busca"}
def load(fn, mapf):
    return [dict(w=x["w"], s=mapf(x["s"]), e=mapf(x["e"])) for x in json.load(open(fn))]
wa = load(f"{S}/in/a.wav.words.json", lambda t: t)
wb = load(f"{S}/in/b.wav.words.json", B)
for i, x in enumerate(wa):
    if x["w"] == "tes":
        x["w"] = "test"; wa[i + 1]["w"] = "del"; wa[i + 2]["w"] = None; wa[i + 3]["w"] = "habla"
    if x["w"] == "como" and i == 0: x["w"] = "¿Cómo"
    if x["w"] == "corazón" and i < 12: x["w"] = "corazón?"
    if x["w"] == "debe": x["w"] = "debes"
for i, x in enumerate(wb):
    if x["w"] == "una" and wb[i + 1]["w"] == "ojo": x["w"] = "un"; wb[i + 1]["w"] = "ahogo"
    if x["w"] == "buscan": x["w"] = "busca"
    if x["w"] == "que" and wb[i - 1]["w"] == "bueno": x["w"] = None; wb[i - 1]["w"] = "bueno:"
    if x["w"] == "si" and wb[i - 1]["w"] == "gratis": x["w"] = None; wb[i - 1]["w"] = "gratis,"
words = [x for x in wa + wb if x["w"]]
groups, cur = [], []
for i, x in enumerate(words):
    cur.append(x)
    nxt = words[i + 1] if i + 1 < len(words) else None
    brk = len(cur) >= 3 or x["w"][-1] in ",.?:" or not nxt or nxt["s"] - x["e"] > 0.35 or nxt["s"] >= A_END > x["s"]
    if brk:
        groups.append(cur); cur = []
for gi, g in enumerate(groups):
    g0 = g[0]["s"]
    nxt = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else FREEZE
    end = min(g[-1]["e"] + 0.35, nxt)
    g.append({"start": g0, "end": end})
SUBF = POP_XB(80)
_subcache = {}
def sub_img(gi, n):
    k = (gi, n)
    if k in _subcache: return _subcache[k]
    ws = [x for x in groups[gi][:-1]]
    sp = tw(SUBF, " ")
    total = sum(tw(SUBF, x["w"]) for x in ws) + sp * (len(ws) - 1)
    im = Image.new("RGBA", (int(total) + 60, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = 30
    for j, x in enumerate(ws):
        if j < n:
            bare = x["w"].strip("¿?,.:!¡").lower()
            col = (232, 160, 140) if bare in KEY else WHITE
            d.text((x0 - SUBF.getbbox(x["w"])[0], 20), x["w"], font=SUBF, fill=col, stroke_width=7, stroke_fill=DARK)
        x0 += tw(SUBF, x["w"]) + sp
    if im.width > 1000:
        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    _subcache[k] = im
    return im

# zoom: cortes por frase, alternando plano abierto / cerrado
CUTS = [0, 2.66, 4.42, 6.34, 8.32, 10.64, 12.68, 15.14, 16.4, 19.14, 21.48, 24.08, 26.88, 28.4,
        B(0), B(1.04), B(2.72), B(5.48), B(9.14), B(10.56), B(12.06), B(14.22), FREEZE]
def zoom_at(t):
    k = max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
    base = 1.0 if k % 2 == 0 else 1.14
    return base + 0.018 * (t - CUTS[k])
FOCUS = (540, 860)

def ease_back(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def place(frame, img, cx, cy, t, t0, t1, kind="pop"):
    if t < t0 or t > t1: return
    a_in = min(1, (t - t0) / 0.28)
    a_out = min(1, (t1 - t) / 0.2)
    sc = ease_back(a_in) if a_in < 1 else 1.0
    sc = max(sc, 0.05) * (0.92 + 0.08 * a_out)
    alpha = min(a_in * 2, 1) * a_out
    if kind == "float":
        cy += 6 * math.sin((t - t0) * 2.2)
    if abs(sc - 1) > 1e-3:
        img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
    if alpha < 0.999:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    frame.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))

events = []  # para efectos de sonido
for (_, _, _, t0, _, _) in els: events.append(("pop", t0))
for (t0, t1) in ROW_T: events += [("pop", t0), ("tick", t1)]
events.append(("pop", FREEZE - 0.4))

def render_frame(src, t):
    z = zoom_at(t)
    if t >= FREEZE: z = 1.0 + 0.02 * (t - FREEZE)
    cw, ch = W / z, H / z
    x0 = min(max(FOCUS[0] - cw / 2, 0), W - cw); y0 = min(max(FOCUS[1] - ch * (FOCUS[1] / H), 0), H - ch)
    fr = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
    # viñeta suave arriba para legibilidad
    fr.alpha_composite(VIGNETTE)
    for (img, cx, cy, t0, t1, kind) in els:
        place(fr, img, cx, cy, t, t0, t1, kind)
    # semáforo
    if 12.6 <= t <= 29.2:
        for i in range(3):
            r0, r1 = ROW_T[i]
            if t >= r0:
                g = 0.0
                if i == 0 and 16.4 <= t <= 18.9:
                    g = 1.0
                im = sem_imgs[(i, int(t >= r1), g)]
                if t >= r1 and t - r1 < 0.25:  # pequeño rebote al marcar
                    s = 1 + 0.06 * math.sin(math.pi * (t - r1) / 0.25)
                    im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                    place(fr, im, 540, ROW_Y[i], t, -10, 29.2)
                else:
                    place(fr, im, 540, ROW_Y[i], t, r0, 29.2)
    # subtítulos
    if t < FREEZE:
        for gi, g in enumerate(groups):
            m = g[-1]
            if m["start"] <= t < m["end"]:
                n = sum(1 for x in g[:-1] if x["s"] <= t + 0.03)
                im = sub_img(gi, max(n, 1))
                pop = min(1, (t - m["start"]) / 0.12)
                sc = 0.9 + 0.1 * pop
                im2 = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR) if sc < 1 else im
                fr.alpha_composite(im2, (int(540 - im2.width / 2), int(1400 - im2.height / 2)))
    else:
        place(fr, END_IMG, 540, 520, t, FREEZE - 0.4, END + 1)
    # barra de progreso
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, 9], fill=(62, 22, 64, 140))
    d.rectangle([0, 0, int(W * t / END), 9], fill=ROSE)
    return fr.convert("RGB")

v = np.zeros((H, W, 4), np.uint8)
yy = np.linspace(0, 1, H)[:, None]
v[..., 3] = (np.clip(1 - yy / 0.42, 0, 1) ** 2 * 90).astype(np.uint8).repeat(W, 1)
v[..., :3] = (30, 8, 34)
VIGNETTE = Image.fromarray(v, "RGBA")

def sfx():
    sr = 48000
    out = np.zeros(int((END + 1) * sr), np.float32)
    def pop():
        n = int(.07 * sr); tt = np.arange(n) / sr
        f = 900 - 500 * tt / .07
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 55) * .5
    def tick():
        n = int(.18 * sr); tt = np.arange(n) / sr
        return (np.sin(2 * np.pi * 1320 * tt) * .6 + np.sin(2 * np.pi * 1980 * tt) * .3) * np.exp(-tt * 28) * .45
    lib = {"pop": pop(), "tick": tick()}
    for k, t in events:
        s = lib[k]; i = int(t * sr)
        out[i:i + len(s)] += s[: len(out) - i]
    out = np.clip(out * 0.35, -1, 1)
    w = wave.open(f"{S}/sfx.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()

if __name__ == "__main__":
    if PREVIEW:
        times = [float(x) for x in sys.argv[2:]]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{S}/base.mov", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        fi = 0; want = sorted(int(t * FPS) for t in times); outs = []
        while want:
            raw = dec.stdout.read(W * H * 3)
            if not raw: break
            if fi == want[0]:
                outs.append(render_frame(Image.frombytes("RGB", (W, H), raw), fi / FPS).resize((360, 640))); want.pop(0)
            fi += 1
        dec.kill()
        sheet = Image.new("RGB", (360 * min(6, len(outs)), 640 * math.ceil(len(outs) / 6)))
        for i, o in enumerate(outs): sheet.paste(o, ((i % 6) * 360, (i // 6) * 640))
        sheet.save(f"{S}/preview.jpg", quality=85)
        sys.exit()
    sfx()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{S}/base.mov", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{S}/base.mov", "-i", f"{S}/sfx.wav",
                            "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]",
                            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", f"{S}/out.mp4"], stdin=subprocess.PIPE)
    fi = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        enc.stdin.write(render_frame(Image.frombytes("RGB", (W, H), raw), fi / FPS).tobytes())
        fi += 1
        if fi % 150 == 0: print(fi, flush=True)
    enc.stdin.close(); enc.wait()
    print("frames", fi)
