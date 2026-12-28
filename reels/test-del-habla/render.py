import json, subprocess, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = "/tmp/claude-0/s/694161254832/scratchpad/"
IN = D + "habla/in.mp4"
OUT = D + "habla/silent.mp4"
W, H, FPS = 720, 1280, 30
DUR = 30.70
HOLD = 0.0                      # el cierre continúa en el clip 2
TOTAL = DUR + HOLD
NF = int(round(TOTAL * FPS))
PROG_OFF, PROG_TOTAL = 2.57, 2.57 + 30.70 + 17.27 + 1.2

F = D + "fonts/"
def pop(s): return ImageFont.truetype(F + "Poppins-ExtraBold.ttf", s)
def popm(s): return ImageFont.truetype(F + "Poppins-SemiBold.ttf", s)
def cin(s):
    f = ImageFont.truetype(F + "Cinzel%5Bwght%5D.ttf", s); f.set_variation_by_axes([700]); return f
def corI(s):
    f = ImageFont.truetype(F + "CormorantGaramond-Italic%5Bwght%5D.ttf", s); f.set_variation_by_axes([600]); return f

CIR1, CIR2 = (106, 42, 104), (62, 22, 64)
ORO, ORO2 = (194, 128, 111), (176, 111, 102)
WHITE = (255, 255, 255)
CREAM = (253, 246, 242)
VERDE, AMBAR, ROSA = (76, 160, 110), (214, 160, 60), (205, 92, 92)

# ---------- palabras ----------
words = json.load(open(D + "habla/words.json"))
fix = {"como": "¿Cómo", "corazón": "corazón", "tes": "test", "de": "del", "la": "la", "habla": "habla", "pues": "pues", "debe": "debes"}
txt = [w[2] for w in words]
txt[0] = "¿Cómo"
i_tes = txt.index("tes"); txt[i_tes] = "test"; txt[i_tes + 1] = "del"; txt[i_tes + 2] = None  # "la" fuera
txt[txt.index("debe")] = "debes"
corazon_first = [i for i, t in enumerate(txt) if t == "corazón"][0]; txt[corazon_first] = "corazón?"
txt[-1] = "calma."
items = [(words[i][0], words[i][1], t) for i, t in enumerate(txt) if t]
KEY = {"ejercicio", "corazón?", "corazón", "hablar", "reloj", "test", "habla", "frase", "completa", "cantar", "perfecto",
       "intensidad", "esfuerzo", "subir", "ritmo", "aire", "baja", "velocidad", "calma."}
# cortes de frase (índice de la primera palabra de cada bloque, sobre items)
breaks_words = ["¿Cómo", "es", "solo", "y", "ningún", "se", "mientras", "o", "intenta", "si", "pero", "vas", "esa", "que",
                "si", "pues", "un", "y", "si", "y", "baja", "tu", "te"]
chunks, cur, bi = [], [], 0
for k, it in enumerate(items):
    if bi < len(breaks_words) and it[2] == breaks_words[bi] and cur:
        chunks.append(cur); cur = []; bi += 1
    elif bi < len(breaks_words) and it[2] == breaks_words[bi] and not cur:
        bi += 1
    cur.append(it)
chunks.append(cur)
# frases de más de 4 palabras se parten
final = []
for c in chunks:
    while len(c) > 4: final.append(c[:3]); c = c[3:]
    final.append(c)
chunks = final

# ---------- zooms por frase ----------
seg_starts = [0.0, 4.42, 9.48, 12.68, 16.4, 19.14, 24.08, 28.4]
zooms = [1.0, 1.14, 1.0, 1.12, 1.0, 1.14, 1.06, 1.18]
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def zoom_at(t):
    k = max(i for i, s in enumerate(seg_starts) if t >= s)
    prev = zooms[k - 1] if k else zooms[0]
    return prev + (zooms[k] - prev) * ease((t - seg_starts[k]) / 0.35)

# ---------- utilidades de dibujo ----------
def back(x):  # easeOutBack 0..1
    x = max(0, min(1, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def grad_box(w, h, r, c1=CIR1, c2=CIR2, border=ORO):
    g = Image.new("RGBA", (w, h))
    arr = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        a = y / max(1, h - 1)
        arr[y, :, :3] = [int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3)]
    arr[..., 3] = 255
    g = Image.fromarray(arr, "RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    g.putalpha(m)
    if border:
        ImageDraw.Draw(g).rounded_rectangle([1, 1, w - 2, h - 2], r, outline=border + (255,), width=3)
    return g

def shadowed(img, off=6, blur=10, alpha=110):
    w, h = img.size
    out = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh.paste((30, 10, 30, 255), (20, 20 + off), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sh); out.alpha_composite(img, (20, 20))
    return out

def place(frame, img, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale <= 0.01 or alpha <= 0.01: return
    im = img
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def anim(t, t0, t1, din=0.35, dout=0.25):
    """devuelve (scale, alpha) con entrada elástica y salida suave"""
    if t < t0 or t > t1: return 0, 0
    if t - t0 < din:
        x = (t - t0) / din; return back(x), min(1, x * 2)
    if t1 - t < dout:
        x = (t1 - t) / dout; return 0.85 + 0.15 * x, x
    return 1, 1

# ---------- tarjetas ----------
def text_w(f, s): return f.getbbox(s)[2] - f.getbbox(s)[0]

def hook_card():
    f1, f2 = cin(26), pop(50)
    l1, l2a, l2b = "EL TEST DEL HABLA", "¿Tu ejercicio cuida", "tu corazón?"
    w = max(text_w(f2, l2a), text_w(f2, l2b)) + 80; h = 230
    c = grad_box(w, h, 34); d = ImageDraw.Draw(c)
    d.text((w / 2, 46), l1, font=f1, fill=ORO + (255,), anchor="mm")
    d.line([(w / 2 - 70, 72), (w / 2 + 70, 72)], fill=ORO + (255,), width=2)
    d.text((w / 2, 122), l2a, font=f2, fill=WHITE + (255,), anchor="mm")
    d.text((w / 2, 182), l2b, font=f2, fill=ORO + (255,), anchor="mm")
    return shadowed(c)

def pill(text, fg=CIR2, bg=CREAM, size=30, icon=None):
    f = pop(size); tw = text_w(f, text); w = tw + (110 if icon else 60); h = size + 40
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,), outline=ORO + (255,), width=3)
    x = 30
    if icon == "x":
        cx, cy, r = 40, h / 2, 17
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORO + (255,))
        d.line([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill=WHITE + (255,), width=4)
        d.line([(cx - 7, cy + 7), (cx + 7, cy - 7)], fill=WHITE + (255,), width=4)
        x = 72
    d.text((x, h / 2), text, font=f, fill=fg + (255,), anchor="lm")
    return shadowed(c, off=4, blur=8, alpha=90)

def title_card():
    f1, f2 = corI(40), cin(54)
    w, h = 520, 150
    c = grad_box(w, h, 30); d = ImageDraw.Draw(c)
    d.text((w / 2, 44), "se llama…", font=f1, fill=ORO + (255,), anchor="mm")
    d.text((w / 2, 102), "TEST DEL HABLA", font=f2, fill=WHITE + (255,), anchor="mm")
    return shadowed(c)

ROW_W, ROW_H = 640, 96
def row(num, color, l1, l2, checked=0.0):
    c = Image.new("RGBA", (ROW_W, ROW_H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, ROW_W - 1, ROW_H - 1], 26, fill=CREAM + (245,), outline=color + (255,), width=4)
    d.rounded_rectangle([0, 0, 14, ROW_H - 1], 7, fill=color + (255,))
    cx, cy, r = 62, ROW_H / 2, 28
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,))
    if checked > 0:   # ✓ que se dibuja
        p0, p1, p2 = (cx - 13, cy + 1), (cx - 3, cy + 11), (cx + 15, cy - 11)
        k = min(1, checked * 2)
        q1 = (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k)
        d.line([p0, q1], fill=WHITE + (255,), width=6)
        if checked > 0.5:
            k2 = (checked - 0.5) * 2
            q2 = (p1[0] + (p2[0] - p1[0]) * k2, p1[1] + (p2[1] - p1[1]) * k2)
            d.line([p1, q2], fill=WHITE + (255,), width=6)
    else:
        d.text((cx, cy - 2), str(num), font=pop(32), fill=WHITE + (255,), anchor="mm")
    d.text((110, 32), l1, font=popm(26), fill=CIR2 + (255,), anchor="lm")
    d.text((110, 68), l2, font=pop(31), fill=color + (255,), anchor="lm")
    return c

ROWS = [  # (aparece, se marca, num, color, línea1, línea2)
    (12.68, 15.14, 1, VERDE, "Hablas, pero no puedes cantar", "¡Vas perfecto!"),
    (19.14, 22.06, 2, AMBAR, "Cantas sin esfuerzo", "Sube un poquito el ritmo"),
    (24.08, 26.88, 3, ROSA, "No logras terminar la frase", "Baja la velocidad"),
]

def end_card():
    f1, f2, f3 = corI(48), pop(46), popm(25)
    w, h = 600, 190
    c = grad_box(w, h, 34); d = ImageDraw.Draw(c)
    d.text((w / 2, 58), "Tu corazón te está pidiendo", font=f1, fill=WHITE + (255,), anchor="mm")
    d.text((w / 2, 128), "CALMA", font=cin(64), fill=ORO + (255,), anchor="mm")
    return shadowed(c)

def brand_tag():
    f = cin(19); s = "DRA. JAHZEEL VALERO · CARDIÓLOGA"
    w = text_w(f, s) + 40; h = 40
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, fill=CIR2 + (200,))
    d.text((w / 2, h / 2), s, font=f, fill=ORO + (255,), anchor="mm")
    return c

HOOK, TITLE, ENDC, TAG = hook_card(), title_card(), end_card(), brand_tag()
P_NOAPP = pill("Sin aparatos", icon="x")

def watch_img(slash):
    """reloj inteligente dibujado, con tachado que se traza (slash 0..1)"""
    S = 300; c = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    cx, cy = S / 2, S / 2
    d.rounded_rectangle([cx - 38, 8, cx + 38, 80], 14, fill=CIR2 + (255,))          # correa arriba
    d.rounded_rectangle([cx - 38, S - 80, cx + 38, S - 8], 14, fill=CIR2 + (255,))  # correa abajo
    d.rounded_rectangle([cx - 78, cy - 92, cx + 78, cy + 92], 40, fill=CIR1 + (255,), outline=ORO + (255,), width=6)
    d.rounded_rectangle([cx - 62, cy - 76, cx + 62, cy + 76], 30, fill=(28, 10, 30, 255))
    d.rounded_rectangle([cx + 76, cy - 22, cx + 88, cy + 10], 5, fill=ORO + (255,))  # corona
    d.text((cx, cy - 34), "142", font=pop(46), fill=WHITE + (255,), anchor="mm")
    d.text((cx, cy + 6), "lpm", font=popm(20), fill=ORO + (255,), anchor="mm")
    ecg = [(-50, 40), (-24, 40), (-16, 26), (-8, 54), (2, 14), (12, 40), (50, 40)]
    d.line([(cx + x, cy + y) for x, y in ecg], fill=ORO + (255,), width=4, joint="curve")
    if slash > 0:
        r = 128; d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ROSA + (255,), width=16)
        k = min(1, slash); a = (cx - 90, cy - 90); b = (cx + 90, cy + 90)
        d.line([a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)], fill=ROSA + (255,), width=18)
    return shadowed(c, off=5, blur=10, alpha=90)
WATCH0 = watch_img(0)
P_NOWATCH = pill("¡No lo necesitas!", fg=WHITE, bg=CIR1, size=28)
P_FRASE = pill("Di una frase completa", fg=WHITE, bg=CIR1, size=30)

# ---------- subtítulos ----------
SUBF = pop(50)
def draw_subs(frame, t):
    if t > DUR - 0.05: return
    ch = None
    for k, c in enumerate(chunks):
        end = chunks[k + 1][0][0] if k + 1 < len(chunks) else c[-1][1] + 0.3
        if c[0][0] - 0.05 <= t < end: ch = c; break
    if not ch: return
    d = ImageDraw.Draw(frame)
    parts = [(w[2], w[0]) for w in ch]
    widths = [text_w(SUBF, p[0]) for p in parts]; sp = 22
    total = sum(widths) + sp * (len(parts) - 1)
    x = W / 2 - total / 2; y = 905
    for (word, ts), ww in zip(parts, widths):
        active = t >= ts
        is_key = word.strip("¿?.,").lower() in {k.strip("¿?.").lower() for k in KEY}
        col = (ORO if is_key else WHITE) if active else (255, 255, 255)
        a = 255 if active else 110
        s = 1.0
        if active and t - ts < 0.18: s = 1 + 0.10 * (1 - (t - ts) / 0.18)
        f = SUBF if s == 1.0 else pop(int(50 * s))
        cx = x + ww / 2
        d.text((cx, y), word, font=f, fill=col + (a,), anchor="mm", stroke_width=6, stroke_fill=(40, 12, 40, min(a + 60, 255)))
        x += ww + sp

# ---------- eventos con "pop" (para el audio) ----------
POPS = [0.15, 4.9, 5.3, 5.85, 6.82, 11.18, 12.68, 15.14, 19.14, 22.06, 24.08, 26.88, 29.36]
json.dump(POPS, open(D + "habla/pops.json", "w"))

# ---------- render ----------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
FX, FY = 0.50, 0.42   # centro del rostro
# ---------- tomas de apoyo (B-roll) sobre la voz ----------
BROLL = [(12.68, 16.40, D + "broll/hablar.mp4"), (19.14, 23.60, D + "broll/cantar.mp4"), (24.08, 28.40, D + "broll/ahogo.mp4")]
_bdec = {}
def broll_frame(t):
    for k, (a, b, path) in enumerate(BROLL):
        if a <= t < b:
            if k not in _bdec:
                _bdec[k] = [subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=30,scale=720:1280", "-f", "rawvideo",
                                              "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE), None, -1]
            dproc = _bdec[k]
            want = int(round((t - a) * FPS))
            while dproc[2] < want:
                buf = dproc[0].stdout.read(W * H * 3)
                if len(buf) == W * H * 3: dproc[1] = buf
                dproc[2] += 1
            im = Image.frombytes("RGB", (W, H), dproc[1])
            z = 1.0 + 0.06 * (t - a) / (b - a)
            cw, chh = W / z, H / z
            return im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) / 2, (W + cw) / 2, (H + chh) / 2))
    return None
def ilus_tag():
    f = popm(18); s_ = "Imagen ilustrativa"; w = text_w(f, s_) + 28; h = 34
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 17, fill=(30, 10, 30, 150))
    d.text((w / 2, h / 2), s_, font=f, fill=(255, 255, 255, 230), anchor="mm")
    return c
ILUS = ilus_tag()
last = None
only = [float(a) for a in sys.argv[1:]]
for n in range(NF):
    t = n / FPS
    if t < DUR:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = buf
    tv = min(t, DUR - 0.01)
    if only and not any(abs(t - o) < 0.5 / FPS for o in only): continue
    src = Image.frombytes("RGB", (W, H), last)
    z = zoom_at(tv)
    if z > 1.001:
        cw, chh = W / z, H / z
        x0 = min(max(FX * W - cw / 2, 0), W - cw); y0 = min(max(FY * H - chh / 2, 0), H - chh)
        src = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))
    bimg = broll_frame(t)
    in_broll = bimg is not None
    if in_broll: src = bimg
    fr = src.convert("RGBA")
    if in_broll: place(fr, ILUS, W - 20 - ILUS.width / 2, 120, 1, 1)
    # degradado suave abajo para legibilidad
    # gancho
    s, a = anim(t, 0.1, 4.35); place(fr, HOOK, W / 2, 260, s, a)
    s, a = anim(t, 4.9, 6.75);  place(fr, P_NOAPP, W / 2 - 190, 150, s, a, rot=-4)
    s, a = anim(t, 5.3, 6.75)
    if a:
        sl = (t - 5.85) / 0.3
        wimg = WATCH0 if sl <= 0 else watch_img(sl)
        wob = 4 * math.sin(t * 9) if t < 5.85 else 0          # vibra como notificación
        place(fr, wimg, W / 2 + 80, 250, s * 0.95, a, rot=wob)
    s, a = anim(t, 6.05, 6.75); place(fr, P_NOWATCH, W / 2 + 80, 420, s, a, rot=2)
    s, a = anim(t, 6.82, 10.5); place(fr, TITLE, W / 2, 250, s, a)
    s, a = anim(t, 11.18, 12.6); place(fr, P_FRASE, W / 2, 250, s, a)
    # semáforo que se va armando
    if 12.68 <= t < 29.2:
        for k, (ta, tc, num, col, l1, l2) in enumerate(ROWS):
            if t < ta: continue
            chk = min(1, max(0, (t - tc) / 0.35)) if t >= tc else 0
            img = row(num, col, l1, l2, chk)
            active = (k == 2 or t < ROWS[k + 1][0])
            s = back((t - ta) / 0.35)
            fade = 1.0 if t < 28.9 else max(0, (29.2 - t) / 0.3)
            alpha = (1.0 if active else 0.75) * fade
            y0 = 515 if in_broll else 170          # en las tomas de apoyo, abajo para no tapar caras
            y = y0 + k * (ROW_H + 12) + ROW_H / 2
            place(fr, shadowed(img, off=4, blur=8, alpha=80), W / 2, y, s * (1.0 if active else 0.96), alpha)
    s, a = anim(t, 29.36, TOTAL + 1, din=0.45); place(fr, ENDC, W / 2, 285, s, a)
    draw_subs(fr, t)
    # barra de progreso
    d = ImageDraw.Draw(fr)
    d.rectangle([0, H - 10, W, H], fill=(62, 22, 64, 160))
    d.rectangle([0, H - 10, int(W * min(1, (t + PROG_OFF) / PROG_TOTAL)), H], fill=ORO + (255,))
    place(fr, TAG, W / 2, H - 60, 1, 0.9)
    out = fr.convert("RGB")
    if only:
        out.save(D + f"habla/check_{t:.2f}.jpg", quality=85); continue
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); dec.kill()
print("ok", NF)
